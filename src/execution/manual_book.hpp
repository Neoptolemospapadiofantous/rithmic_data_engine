#pragma once
// manual_book.hpp — the order book + rules of the manual order gateway (tools/manual_gateway_main.cpp). Pure logic, no
// network: the gateway feeds it broker notifications and commands, it calls send_order / send_cancel. Tested offline in
// tests/execution/test_manual_book.cpp.
//
// Rules it enforces (2026-12-09):
//   • DISARMED at start: an order that opens or adds exposure is refused until armed; cancel / flatten / reducing orders work
//   • per-order size, net position and broker day-loss limits on opening orders; no opening order before the broker's
//     position is known
//   • tp / sl (ticks) are placed when the entry fills, at its average fill; one filling cancels the other
//   • a flat position cancels every exit order (an orphan stop would open a new position)
//   • "move" = cancel, then re-place at the new price once the cancel is confirmed
//   • fills come ONLY from exchange notifications (352); a fill on an order this book does not know resyncs the position
//     from the broker

#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <deque>
#include <functional>
#include <map>
#include <string>
#include <vector>

namespace mg {

inline std::string esc(const std::string& s) {
    std::string o; o.reserve(s.size());
    for (char c : s) { if (c == '"' || c == '\\') { o += '\\'; o += c; } else if (static_cast<unsigned char>(c) < 0x20) o += ' '; else o += c; }
    return o;
}
// Flat JSON object readers (the commands are one level deep).
inline std::string jraw(const std::string& s, const std::string& key) {
    const std::string k = "\"" + key + "\"";
    auto p = s.find(k); if (p == std::string::npos) return "";
    p = s.find(':', p + k.size()); if (p == std::string::npos) return "";
    ++p; while (p < s.size() && (s[p] == ' ' || s[p] == '\t')) ++p;
    if (p >= s.size()) return "";
    if (s[p] == '"') { auto e = p + 1; std::string v; while (e < s.size() && s[e] != '"') { if (s[e] == '\\' && e + 1 < s.size()) ++e; v += s[e++]; } return v; }
    auto e = p; while (e < s.size() && s[e] != ',' && s[e] != '}' && s[e] != '\n' && s[e] != ' ') ++e;
    return s.substr(p, e - p);
}
inline std::string jstr(const std::string& s, const std::string& key) { return jraw(s, key); }
inline double jnum(const std::string& s, const std::string& key, double def = 0.0) {
    const std::string v = jraw(s, key); if (v.empty()) return def;
    char* end = nullptr; const double d = std::strtod(v.c_str(), &end); return end == v.c_str() || !std::isfinite(d) ? def : d;
}
inline bool jbool(const std::string& s, const std::string& key) { const std::string v = jraw(s, key); return v == "true" || v == "1"; }
inline std::string num(double v, int dp = 2) { char b[48]; std::snprintf(b, sizeof b, "%.*f", dp, v); return b; }

struct Limits { int max_qty = 2; int max_pos = 2; double max_day_loss = 500.0; double tick = 0.25; };

struct Ord {
    std::string tag, id;              // our tag (user_tag) and the broker's basket id (empty until acknowledged)
    int side = 0;                     // +1 buy, −1 sell
    int qty = 0, filled = 0;
    std::string type;                 // market | limit | stop
    double price = 0.0;
    std::string status = "pending";   // pending | working | triggered | cancel_sent | filled | cancelled | rejected
    std::string role = "entry";       // entry | tp | sl | flatten | ext (placed elsewhere)
    std::string oco;                  // the entry tag a tp / sl belongs to
    int tp = 0, sl = 0;               // ticks, for an entry
    double notional = 0.0;            // Σ fill price × size
    int bracketed = 0;                // entry quantity already protected by exit orders
    double replace_price = 0.0;       // > 0: re-place at this price once cancelled
    bool cancel_wanted = false, done = false;
    double ts = 0.0;
};
struct Fill { double ts; int side; int qty; double price; std::string what; };

class Book {
public:
    Book(Limits l, double point_value) : lim_(l), pv_(point_value) {}
    bool dry = false;
    std::function<bool(const Ord&)> send_order, send_cancel;

    void set_link(bool order_ok, bool pnl_ok) { link_order_ = order_ok; link_pnl_ = pnl_ok; }
    void note(const std::string& m) { notes_.push_back({now(), m}); while (notes_.size() > 12) notes_.pop_front(); }
    bool armed() const { return armed_; }
    int net() const { return net_; }
    double avg() const { return avg_; }
    double realised_pts() const { return realised_; }
    const std::map<std::string, Ord>& orders() const { return ords_; }
    std::vector<const Ord*> working() const { std::vector<const Ord*> v; for (auto& [t, o] : ords_) if (!o.done) v.push_back(&o); return v; }

    // ── commands ───────────────────────────────────────────────────────────────────────────────────────────
    std::string command(const std::string& line) {
        const std::string op = jstr(line, "op");
        prune();
        if (op == "state") return "{\"ok\":true}";
        if (op == "arm") { armed_ = jbool(line, "on"); note(armed_ ? "ARMED — opening orders are allowed" : "disarmed"); return ok(); }
        if (op == "cancel") return cancel(jstr(line, "tag"));
        if (op == "cancel_all") { int n = 0; for (auto& [t, o] : ords_) if (!o.done && o.role != "ext") { request_cancel(o); ++n; } return "{\"ok\":true,\"cancelled\":" + std::to_string(n) + "}"; }
        if (op == "flatten") return flatten();
        if (op == "move") return move(jstr(line, "tag"), jnum(line, "price"));
        if (op == "place") {
            const std::string sd = jstr(line, "side"), ty = jstr(line, "type");
            if (sd != "buy" && sd != "sell") return err("side must be buy or sell");
            if (ty != "market" && ty != "limit" && ty != "stop") return err("type must be market, limit or stop");
            std::string tag;
            const std::string e = place(sd == "buy" ? 1 : -1, ty, static_cast<int>(jnum(line, "qty", 0)), jnum(line, "price"), static_cast<int>(jnum(line, "tp", 0)),
                                        static_cast<int>(jnum(line, "sl", 0)), "entry", "", jnum(line, "ref"), false, &tag);
            return e.empty() ? "{\"ok\":true,\"tag\":\"" + tag + "\"}" : err(e);
        }
        return err("unknown op");
    }

    // ── broker events ─────────────────────────────────────────────────────────────────────────────────────
    // RithmicOrderNotification (351): 13 open · 14 modified · 15 complete · 17 cancellation failed · 18 trigger pending
    void on_rithmic(const std::string& tag, const std::string& basket, int nt, const std::string& status, int txn, int qty, double price,
                    int /*total_fill*/, bool snapshot) {
        Ord* o = find(tag, basket);
        if (!o) {
            if (snapshot || basket.empty() || !(nt == 13 || nt == 14 || nt == 18)) return;
            Ord x; x.tag = "ext:" + basket; x.role = "ext"; x.side = txn == 1 ? 1 : txn == 2 ? -1 : 0; x.qty = qty; x.price = price; x.type = "limit"; x.ts = now();
            o = &(ords_[x.tag] = x);
        }
        if (!basket.empty() && o->id.empty()) { o->id = basket; id2tag_[basket] = o->tag; if (o->cancel_wanted) request_cancel(*o); }
        if (o->done) return;
        if (nt == 13 || nt == 14 || nt == 18) { if (o->status != "cancel_sent") o->status = "working"; }
        else if (nt == 17 || status == "Cancellation Failed") { o->replace_price = 0.0; o->cancel_wanted = false; o->status = "working"; note("the broker could not cancel " + o->tag); }
        else if (nt == 15) finish(*o, o->filled >= o->qty && o->qty > 0 ? "filled" : o->status == "rejected" ? "rejected" : "cancelled");
    }
    // ExchangeOrderNotification (352): 1 status · 2 modify · 3 cancel · 4 trigger · 5 fill · 6 reject
    void on_exchange(const std::string& tag, const std::string& basket, int nt, double fill_price, int fill_size, bool snapshot) {
        if (snapshot) return;
        Ord* o = find(tag, basket);
        if (!o) {
            if (nt == 5) { note("a fill arrived on an order placed elsewhere — position re-read from the broker"); seeded_ = false; avg_known_ = false; }
            return;
        }
        if (!basket.empty() && o->id.empty()) { o->id = basket; id2tag_[basket] = o->tag; }
        if (nt == 5 && fill_size > 0) {
            o->filled += fill_size; o->notional += fill_price * fill_size;
            if (o->side != 0) apply_fill(o->side, fill_size, fill_price, o->role == "entry" ? o->type : o->role);
            else { seeded_ = false; avg_known_ = false; }
            if ((o->role == "tp" || o->role == "sl") && !o->oco.empty())
                for (auto& [t, s] : ords_) if (!s.done && &s != o && s.oco == o->oco && (s.role == "tp" || s.role == "sl")) request_cancel(s);
            if (o->filled >= o->qty) finish(*o, "filled"); else bracket(*o, false);
        } else if (nt == 3) finish(*o, o->filled > 0 ? "filled" : "cancelled");
        else if (nt == 6) { note("the exchange rejected " + std::string(o->side > 0 ? "buy " : "sell ") + o->type + " " + num(o->price)); finish(*o, "rejected"); }
        else if (nt == 4) { if (!o->done) o->status = "triggered"; }
        else if (nt == 1 || nt == 2) { if (!o->done && o->status == "pending") o->status = "working"; }
    }
    // AccountPnLPositionUpdate (451)
    void on_account(int net, const std::string& balance, const std::string& day_pnl, const std::string& open_pnl) {
        broker_net_ = net; have_acct_ = true;
        if (!balance.empty()) balance_ = balance;
        if (!day_pnl.empty()) day_pnl_ = day_pnl;
        if (!open_pnl.empty()) open_pnl_ = open_pnl;
        if (!seeded_) { net_ = net; seeded_ = true; if (net == 0) { avg_ = 0.0; avg_known_ = true; } mism_ = 0; if (net_ == 0) cancel_exits(); return; }
        if (net != net_) { if (++mism_ >= 3) { note("position differed from the broker (ours " + std::to_string(net_) + ", broker " + std::to_string(net) + ") — taken from the broker"); net_ = net; avg_known_ = net == 0; if (net == 0) { avg_ = 0.0; cancel_exits(); } mism_ = 0; } }
        else mism_ = 0;
    }

    std::string state_fields() const {
        std::string s = "\"armed\":" + std::string(armed_ ? "true" : "false") + ",\"link\":{\"order\":" + (link_order_ ? "true" : "false") + ",\"pnl\":" + (link_pnl_ ? "true" : "false") + "}";
        s += ",\"pos\":{\"net\":" + std::to_string(net_) + ",\"avg\":" + (net_ != 0 && avg_known_ ? num(avg_) : "null") + ",\"realised_pts\":" + num(realised_) +
             ",\"known\":" + (seeded_ || dry ? "true" : "false") + ",\"broker_net\":" + (have_acct_ ? std::to_string(broker_net_) : "null") +
             ",\"balance\":" + qn(balance_) + ",\"day_pnl\":" + qn(day_pnl_) + ",\"open_pnl\":" + qn(open_pnl_) + "}";
        s += ",\"limits\":{\"max_qty\":" + std::to_string(lim_.max_qty) + ",\"max_pos\":" + std::to_string(lim_.max_pos) + ",\"max_day_loss\":" + num(lim_.max_day_loss, 0) + "}";
        s += ",\"tick\":" + num(lim_.tick, 4) + ",\"pv\":" + num(pv_, 2) + ",\"orders\":[";
        bool first = true;
        for (auto& [t, o] : ords_) {
            if (o.done) continue;
            s += std::string(first ? "" : ",") + "{\"tag\":\"" + esc(o.tag) + "\",\"side\":" + std::to_string(o.side) + ",\"qty\":" + std::to_string(o.qty - o.filled) +
                 ",\"type\":\"" + o.type + "\",\"price\":" + num(o.price) + ",\"status\":\"" + o.status + "\",\"role\":\"" + o.role + "\",\"acked\":" + (o.id.empty() ? "false" : "true") + "}";
            first = false;
        }
        s += "],\"fills\":[";
        for (size_t i = 0; i < fills_.size(); ++i) {
            const Fill& f = fills_[fills_.size() - 1 - i];
            s += std::string(i ? "," : "") + "{\"ts\":" + num(f.ts, 3) + ",\"side\":" + std::to_string(f.side) + ",\"qty\":" + std::to_string(f.qty) + ",\"price\":" + num(f.price) + ",\"what\":\"" + esc(f.what) + "\"}";
        }
        s += "],\"notes\":[";
        for (size_t i = 0; i < notes_.size(); ++i) { const auto& n = notes_[notes_.size() - 1 - i]; s += std::string(i ? "," : "") + "{\"ts\":" + num(n.first, 3) + ",\"msg\":\"" + esc(n.second) + "\"}"; }
        return s + "]";
    }

private:
    Limits lim_; double pv_;
    std::map<std::string, Ord> ords_; std::map<std::string, std::string> id2tag_;
    std::deque<Fill> fills_; std::deque<std::pair<double, std::string>> notes_;
    bool armed_ = false, link_order_ = false, link_pnl_ = false, seeded_ = false, have_acct_ = false, avg_known_ = true;
    int net_ = 0, broker_net_ = 0, mism_ = 0; double avg_ = 0.0, realised_ = 0.0;
    std::string balance_, day_pnl_, open_pnl_;
    unsigned long seq_ = 0;

    static double now() { return std::chrono::duration<double>(std::chrono::system_clock::now().time_since_epoch()).count(); }
    static std::string ok() { return "{\"ok\":true}"; }
    static std::string err(const std::string& m) { return "{\"ok\":false,\"error\":\"" + esc(m) + "\"}"; }
    static std::string qn(const std::string& v) { if (v.empty()) return "null"; char* e = nullptr; std::strtod(v.c_str(), &e); return e != v.c_str() && *e == '\0' ? v : "null"; }
    double tick_round(double p) const { return std::round(p / lim_.tick) * lim_.tick; }
    Ord* find(const std::string& tag, const std::string& basket) {
        if (!tag.empty()) { auto it = ords_.find(tag); if (it != ords_.end()) return &it->second; }
        if (!basket.empty()) { auto it = id2tag_.find(basket); if (it != id2tag_.end()) { auto jt = ords_.find(it->second); if (jt != ords_.end()) return &jt->second; } }
        return nullptr;
    }

    // "" = sent. `internal` orders (exit legs, flatten, re-placed orders) skip the arming and size limits.
    std::string place(int side, const std::string& type, int qty, double price, int tp, int sl, const std::string& role, const std::string& oco, double ref,
                      bool internal, std::string* tag_out = nullptr) {
        if (!dry && !link_order_) return "not connected to the broker";
        if (qty < 1) return "quantity must be at least 1";
        if (type != "market") { if (!(price > 0)) return "a limit or stop order needs a price"; price = tick_round(price); } else price = 0.0;
        if (tp < 0 || sl < 0) return "tp / sl cannot be negative";
        if (!internal) {
            if (!dry && !seeded_) return "waiting for the broker's position — try again in a moment";
            int same = 0; for (auto& [t, o] : ords_) if (!o.done && o.role == "entry" && o.side == side) same += o.qty - o.filled;
            const int after = net_ + side * (qty + same);
            // only an order that cannot take the position through flat (together with the other resting orders on its side) is "reducing"
            const bool reduces_only = net_ != 0 && (net_ > 0) != (side > 0) && qty + same <= std::abs(net_);
            const bool opens = !reduces_only;
            if (opens) {
                if (!armed_) return "DISARMED — arm the gateway before opening a position";
                if (qty > lim_.max_qty) return "order size " + std::to_string(qty) + " is over the limit of " + std::to_string(lim_.max_qty);
                if (std::abs(after) > lim_.max_pos) return "that would allow a position of " + std::to_string(std::abs(after)) + ", over the limit of " + std::to_string(lim_.max_pos);
                if (!day_pnl_.empty() && lim_.max_day_loss > 0 && std::atof(day_pnl_.c_str()) <= -lim_.max_day_loss)
                    return "the day's loss limit ($" + num(lim_.max_day_loss, 0) + ") is reached — no new positions today";
            }
        }
        Ord o; o.side = side; o.qty = qty; o.type = type; o.price = price; o.tp = tp; o.sl = sl; o.role = role; o.oco = oco; o.ts = now();
        o.tag = "MG" + std::to_string(static_cast<long long>(o.ts * 1000.0)) + "_" + std::to_string(++seq_);
        if (send_order && !send_order(o)) return "not connected to the broker — the order was NOT sent";
        Ord& s = (ords_[o.tag] = o);
        if (tag_out) *tag_out = o.tag;
        if (dry) {                                                     // wiring test: echo the order; a market order fills at `ref`
            s.id = "DRY-" + s.tag; id2tag_[s.id] = s.tag; s.status = "working";
            if (type == "market") { if (ref > 0) on_exchange(s.tag, s.id, 5, tick_round(ref), qty, false); else finish(s, "cancelled"); }
        }
        return "";
    }
    void request_cancel(Ord& o) {
        if (o.done || (o.qty > 0 && o.filled >= o.qty)) return;         // a fully filled order has nothing left to cancel
        o.cancel_wanted = true;
        if (o.id.empty()) return;                                      // sent as soon as the broker acknowledges the order
        if (o.status == "cancel_sent") return;
        if (send_cancel && send_cancel(o)) { o.status = "cancel_sent"; if (dry) finish(o, o.filled > 0 ? "filled" : "cancelled"); }
        else note("not connected — the cancel was NOT sent");
    }
    std::string cancel(const std::string& tag) {
        auto it = ords_.find(tag); if (it == ords_.end() || it->second.done) return err("no such working order");
        it->second.replace_price = 0.0; request_cancel(it->second); return ok();
    }
    std::string move(const std::string& tag, double price) {
        auto it = ords_.find(tag); if (it == ords_.end() || it->second.done) return err("no such working order");
        Ord& o = it->second;
        if (o.role == "ext") return err("that order was placed elsewhere — move it there");
        if (o.type == "market" || !(price > 0)) return err("only a limit or stop order can be moved, to a price above zero");
        if (tick_round(price) == o.price) return ok();
        o.replace_price = tick_round(price); request_cancel(o); return ok();
    }
    std::string flatten() {
        for (auto& [t, o] : ords_) if (!o.done && o.role != "ext") { o.replace_price = 0.0; request_cancel(o); }
        if (net_ == 0) return "{\"ok\":true,\"flat\":true}";
        const std::string e = place(net_ > 0 ? -1 : 1, "market", std::abs(net_), 0.0, 0, 0, "flatten", "", flat_ref_, true);
        return e.empty() ? ok() : err(e);
    }
    void cancel_exits() { for (auto& [t, o] : ords_) if (!o.done && (o.role == "tp" || o.role == "sl")) { o.replace_price = 0.0; request_cancel(o); } }
    void apply_fill(int side, int qty, double price, const std::string& what) {
        fills_.push_back({now(), side, qty, price, what}); while (fills_.size() > 40) fills_.pop_front();
        flat_ref_ = price;
        const int before = net_;
        if (before == 0 || (before > 0) == (side > 0)) { avg_ = avg_known_ || before == 0 ? (avg_ * std::abs(before) + price * qty) / (std::abs(before) + qty) : price; avg_known_ = avg_known_ || before == 0; net_ = before + side * qty; }
        else {
            const int closed = std::min(std::abs(before), qty);
            if (avg_known_) realised_ += closed * (price - avg_) * (before > 0 ? 1 : -1);
            net_ = before + side * qty;
            if (net_ == 0) { avg_ = 0.0; avg_known_ = true; }
            else if ((net_ > 0) != (before > 0)) { avg_ = price; avg_known_ = true; }
        }
        if (net_ == 0) cancel_exits();
    }
    // Exit orders for the part of an entry that has filled and is not protected yet.
    void bracket(Ord& o, bool final_) {
        if (o.role != "entry" || (o.tp <= 0 && o.sl <= 0)) return;
        if (!final_ && o.filled < o.qty) return;                        // wait for the whole fill (or the order's end)
        const int n = o.filled - o.bracketed; if (n <= 0 || o.filled <= 0) return;
        if (net_ == 0 || (net_ > 0) != (o.side > 0)) return;            // the position is already gone or the other way
        o.bracketed = o.filled;
        const double base = o.notional / o.filled; const int q = std::min(n, std::abs(net_));
        if (o.tp > 0) { const std::string e = place(-o.side, "limit", q, base + o.side * o.tp * lim_.tick, 0, 0, "tp", o.tag, 0.0, true); if (!e.empty()) note("TAKE PROFIT NOT PLACED: " + e); }
        if (o.sl > 0) { const std::string e = place(-o.side, "stop", q, base - o.side * o.sl * lim_.tick, 0, 0, "sl", o.tag, 0.0, true); if (!e.empty()) note("STOP NOT PLACED — the position is unprotected: " + e); }
    }
    void finish(Ord& o, const std::string& status) {
        if (o.done) { bracket(o, true); return; }
        o.done = true; o.status = status;
        bracket(o, true);
        if (status == "cancelled" && o.replace_price > 0 && o.qty - o.filled > 0) {
            const double p = o.replace_price; o.replace_price = 0.0;
            const std::string e = place(o.side, o.type, o.qty - o.filled, p, o.tp, o.sl, o.role, o.oco, 0.0, true);
            if (!e.empty()) note(std::string(o.role == "sl" ? "STOP NOT RE-PLACED — the position is unprotected: " : "order not re-placed after the move: ") + e);
        }
    }
    void prune() {                                                      // only between commands: nothing holds a reference then
        if (ords_.size() <= 400) return;
        for (auto it = ords_.begin(); it != ords_.end() && ords_.size() > 200;) { if (it->second.done && now() - it->second.ts > 600) { id2tag_.erase(it->second.id); it = ords_.erase(it); } else ++it; }
    }
    double flat_ref_ = 0.0;
};

}  // namespace mg
