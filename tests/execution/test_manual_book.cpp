// test_manual_book.cpp — the manual order gateway's rules (src/execution/manual_book.hpp), offline.
#include "manual_book.hpp"
#include <cstdio>
#include <string>
#include <vector>

static int n_ = 0, bad_ = 0;
#define OK(c, name) do { ++n_; if (!(c)) { ++bad_; std::printf("FAIL %s (line %d)\n", name, __LINE__); } } while (0)
static bool has(const std::string& s, const char* x) { return s.find(x) != std::string::npos; }

struct Rig {
    mg::Book b{mg::Limits{2, 2, 500.0, 0.25}, 20.0};
    std::vector<mg::Ord> sent, cancels; bool link = true;
    Rig() {
        b.send_order = [this](const mg::Ord& o) { if (!link) return false; sent.push_back(o); return true; };
        b.send_cancel = [this](const mg::Ord& o) { if (!link) return false; cancels.push_back(o); return true; };
        b.set_link(true, true);
    }
    void seed(int net = 0, const char* day = "0") { b.on_account(net, "50000", day, "0"); }
    std::string cmd(const std::string& j) { return b.command(j); }
    // acknowledge the last sent order as open with basket id `id`, optionally fill it
    void ack(const std::string& id) { b.on_rithmic(sent.back().tag, id, 13, "open", 0, sent.back().qty, sent.back().price, 0, false); }
    void fill(const std::string& tag, const std::string& id, double px, int q) { b.on_exchange(tag, id, 5, px, q, false); }
};

int main() {
    {   // disarmed, unknown position, limits
        Rig r;
        OK(has(r.cmd(R"({"op":"place","side":"buy","type":"market","qty":1})"), "waiting for the broker"), "no order before the position is known");
        r.seed();
        OK(has(r.cmd(R"({"op":"place","side":"buy","type":"market","qty":1})"), "DISARMED"), "disarmed refuses an opening order");
        OK(r.sent.empty(), "nothing was sent while disarmed");
        r.cmd(R"({"op":"arm","on":true})");
        OK(has(r.cmd(R"({"op":"place","side":"buy","type":"market","qty":3})"), "over the limit"), "per-order size limit");
        OK(has(r.cmd(R"({"op":"place","side":"buy","type":"limit","qty":1})"), "needs a price"), "limit needs a price");
        OK(has(r.cmd(R"({"op":"place","side":"up","type":"market","qty":1})"), "side must"), "bad side");
        OK(has(r.cmd(R"({"op":"place","side":"buy","type":"limit","qty":1,"price":26500.10})"), "\"ok\":true"), "limit accepted");
        OK(r.sent.size() == 1 && r.sent[0].price == 26500.0 && r.sent[0].type == "limit" && r.sent[0].side == 1, "price rounded to the tick");
        OK(has(r.cmd(R"({"op":"place","side":"buy","type":"limit","qty":2,"price":26400})"), "over the limit of 2"), "resting orders count toward the position limit");
    }
    {   // fills, average, realised, bracket + one-cancels-other
        Rig r; r.seed(); r.cmd(R"({"op":"arm","on":true})");
        r.cmd(R"({"op":"place","side":"buy","type":"market","qty":2,"tp":40,"sl":80})");
        const std::string e = r.sent.back().tag; r.ack("B1");
        r.fill(e, "B1", 26500.0, 1); OK(r.b.net() == 1 && r.sent.size() == 1, "partial fill: no exit orders yet");
        r.fill(e, "B1", 26501.0, 1);
        OK(r.b.net() == 2 && r.b.avg() == 26500.5, "average of two fills");
        OK(r.sent.size() == 3, "take-profit and stop placed after the whole fill");
        const mg::Ord tp = r.sent[1], sl = r.sent[2];
        OK(tp.role == "tp" && tp.side == -1 && tp.type == "limit" && tp.qty == 2 && tp.price == 26510.5, "take-profit 40 ticks above the average");
        OK(sl.role == "sl" && sl.side == -1 && sl.type == "stop" && sl.price == 26480.5, "stop 80 ticks below the average");
        r.b.on_rithmic(tp.tag, "T1", 13, "open", 0, 2, tp.price, 0, false); r.b.on_rithmic(sl.tag, "S1", 13, "open", 0, 2, sl.price, 0, false);
        r.fill(tp.tag, "T1", 26510.5, 2);
        OK(r.b.net() == 0 && r.b.realised_pts() == 20.0, "target filled: flat, +10 points × 2");
        OK(r.cancels.size() == 1 && r.cancels[0].tag == sl.tag, "the stop is cancelled when the target fills");
        r.b.on_exchange(sl.tag, "S1", 3, 0, 0, false);
        OK(r.b.working().empty(), "nothing left working");
    }
    {   // reducing orders work while disarmed; reversal does not
        Rig r; r.seed(2);
        OK(has(r.cmd(R"({"op":"place","side":"sell","type":"limit","qty":2,"price":26600})"), "\"ok\":true"), "a reducing order needs no arming");
        OK(has(r.cmd(R"({"op":"place","side":"sell","type":"market","qty":1})"), "DISARMED"), "an order that could go through flat is an opening order");
    }
    {   // flatten: cancels, then a market order for the whole position, even disarmed
        Rig r; r.seed(); r.cmd(R"({"op":"arm","on":true})");
        r.cmd(R"({"op":"place","side":"sell","type":"market","qty":1})"); const std::string e = r.sent.back().tag; r.ack("B1"); r.fill(e, "B1", 26500, 1);
        r.cmd(R"({"op":"place","side":"sell","type":"limit","qty":1,"price":26550})"); r.ack("B2");
        r.cmd(R"({"op":"arm","on":false})");
        OK(has(r.cmd(R"({"op":"flatten"})"), "\"ok\":true"), "flatten works while disarmed");
        OK(r.cancels.size() == 1 && r.cancels[0].id == "B2", "flatten cancels the resting order");
        OK(r.sent.back().role == "flatten" && r.sent.back().side == 1 && r.sent.back().qty == 1 && r.sent.back().type == "market", "flatten buys back the short");
    }
    {   // move = cancel, then the same order at the new price once the cancel is confirmed
        Rig r; r.seed(); r.cmd(R"({"op":"arm","on":true})");
        r.cmd(R"({"op":"place","side":"buy","type":"limit","qty":1,"price":26400,"tp":20,"sl":40})"); const std::string t = r.sent.back().tag; r.ack("B1");
        OK(has(r.cmd("{\"op\":\"move\",\"tag\":\"" + t + "\",\"price\":26410.13}"), "\"ok\":true"), "move accepted");
        OK(r.cancels.size() == 1 && r.sent.size() == 1, "the cancel goes first, nothing new yet");
        r.b.on_exchange(t, "B1", 3, 0, 0, false);
        OK(r.sent.size() == 2 && r.sent[1].price == 26410.25 && r.sent[1].tp == 20 && r.sent[1].sl == 40 && r.sent[1].role == "entry", "re-placed at the new price with its bracket");
    }
    {   // cancel before the broker has acknowledged: sent on acknowledgement
        Rig r; r.seed(); r.cmd(R"({"op":"arm","on":true})");
        r.cmd(R"({"op":"place","side":"buy","type":"limit","qty":1,"price":26400})"); const std::string t = r.sent.back().tag;
        r.cmd("{\"op\":\"cancel\",\"tag\":\"" + t + "\"}"); OK(r.cancels.empty(), "no basket id yet: the cancel waits");
        r.ack("B9"); OK(r.cancels.size() == 1 && r.cancels[0].id == "B9", "cancel sent as soon as the order is acknowledged");
    }
    {   // not connected: refused and never kept; day-loss stop; flat cancels orphan exits
        Rig r; r.seed(); r.cmd(R"({"op":"arm","on":true})"); r.link = false;
        OK(has(r.cmd(R"({"op":"place","side":"buy","type":"market","qty":1})"), "NOT sent"), "a dropped order is reported");
        OK(r.b.working().empty(), "a dropped order is not kept");
        r.link = true; r.b.on_account(0, "49400", "-600", "0");
        OK(has(r.cmd(R"({"op":"place","side":"buy","type":"market","qty":1})"), "loss limit"), "day-loss stop refuses new positions");
        Rig q; q.seed(); q.cmd(R"({"op":"arm","on":true})");
        q.cmd(R"({"op":"place","side":"buy","type":"market","qty":1,"sl":40})"); const std::string e = q.sent.back().tag; q.ack("B1"); q.fill(e, "B1", 26500, 1);
        const mg::Ord sl = q.sent.back(); q.b.on_rithmic(sl.tag, "S1", 13, "open", 0, 1, sl.price, 0, false);
        q.cmd(R"({"op":"place","side":"sell","type":"market","qty":1})"); const std::string x = q.sent.back().tag; q.ack("B2"); q.fill(x, "B2", 26505, 1);
        OK(q.b.net() == 0 && q.cancels.size() == 1 && q.cancels[0].id == "S1", "closing by hand cancels the leftover stop");
    }
    {   // a fill on an order placed elsewhere: position re-read from the broker; an order placed elsewhere is shown, not moved
        Rig r; r.seed();
        r.b.on_exchange("", "ZZ", 5, 26500, 1, false);
        OK(has(r.cmd(R"({"op":"place","side":"buy","type":"market","qty":1})"), "waiting for the broker"), "unknown fill: no order until the broker's position is read again");
        r.b.on_account(1, "50000", "0", "0"); OK(r.b.net() == 1, "position taken from the broker");
        r.b.on_rithmic("BOT1", "X7", 13, "open", 2, 1, 26480, 0, false);
        OK(r.b.working().size() == 1 && r.b.working()[0]->role == "ext" && r.b.working()[0]->side == -1, "an order placed elsewhere is shown");
        OK(has(r.cmd(R"({"op":"move","tag":"ext:X7","price":26470})"), "placed elsewhere"), "an order placed elsewhere cannot be moved from here");
        OK(has(r.b.state_fields(), "\"armed\":false") && has(r.b.state_fields(), "\"role\":\"ext\""), "state lists it");
    }
    {   // dry mode: echo, market fills at ref
        Rig r; r.b.dry = true; r.cmd(R"({"op":"arm","on":true})");
        OK(has(r.cmd(R"({"op":"place","side":"buy","type":"market","qty":1,"ref":26500.25,"sl":20})"), "\"ok\":true"), "dry market order");
        OK(r.b.net() == 1 && r.b.avg() == 26500.25 && r.b.working().size() == 1 && r.b.working()[0]->role == "sl", "dry: filled at ref, stop working");
        r.cmd(R"({"op":"flatten","ref":26490})");
    }
    std::printf("%d/%d passed\n", n_ - bad_, n_);
    return bad_ ? 1 : 0;
}
