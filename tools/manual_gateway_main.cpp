/*  manual_gateway_main.cpp — manual order gateway for the dashboard chart (founder 2026-12-09: "we want to place
    live trades normally. have a tradovate style chart").

    One process per account. It holds its own ORDER_PLANT + PNL_PLANT sessions (ORDER_PLANT allows several
    sessions per login — tools/cancel_stops_main.cpp) and takes commands on 127.0.0.1 ONLY, one JSON object per
    line, one JSON line back, then the connection closes:
        {"op":"state"}
        {"op":"arm","on":true|false}
        {"op":"place","side":"buy|sell","type":"market|limit|stop","qty":1,"price":0,"tp":0,"sl":0,"ref":0}
        {"op":"move","tag":"…","price":…}          cancel + re-place at the new price (the bot does the same)
        {"op":"cancel","tag":"…"}   {"op":"cancel_all"}   {"op":"flatten"}
    tp / sl are ticks from the entry's average fill; the gateway places them itself when the entry is filled and
    cancels the other when one completes (they survive a closed browser). A flat position cancels all exit orders.

    SAFETY (all enforced here, not in the browser):
      • starts DISARMED — every opening order is refused until {"op":"arm","on":true}; cancel / flatten always work
      • --max-qty per order, --max-pos net contracts, --max-day-loss (broker day P&L) for opening orders
      • the contract, exchange, account and trade route come from the account's config — a command cannot name them
      • an order queued while the session is down is DROPPED, never sent later
      • --dry: no Rithmic session at all; orders are echoed (market fills at "ref") — for wiring tests
    The flag bot's reconciler halts the bot when it sees a position it did not open; run one or the other.
    NEVER "Rithmic Order Routing" as the route (CLAUDE.md) — the route is the config's.                         */

#include "rithmic.pb.h"
#include "../src/execution/log.hpp"
#include "../src/execution/orb_config.hpp"

#include <boost/asio.hpp>
#include <boost/asio/ssl.hpp>
#include <boost/beast.hpp>
#include <boost/beast/ssl.hpp>
#include <boost/beast/websocket.hpp>
#include <boost/beast/websocket/ssl.hpp>

#include <arpa/inet.h>
#include <netinet/in.h>
#include <sys/socket.h>
#include <unistd.h>

#include <atomic>
#include <chrono>
#include <cmath>
#include <csignal>
#include <deque>
#include <functional>
#include <map>
#include <memory>
#include <mutex>
#include <string>
#include <thread>
#include <vector>

#include "manual_book.hpp"

namespace asio      = boost::asio;
namespace beast     = boost::beast;
namespace websocket = beast::websocket;
namespace ssl       = asio::ssl;
using tcp           = asio::ip::tcp;
using WsStream      = websocket::stream<beast::ssl_stream<beast::tcp_stream>>;

template <class Msg>
static std::string proto_frame(const Msg& msg) {
    std::string payload = msg.SerializeAsString();
    uint32_t be = __builtin_bswap32(static_cast<uint32_t>(payload.size()));
    std::string wire(reinterpret_cast<char*>(&be), 4);
    return wire + payload;
}

// ─── one Rithmic plant session: blocking connect + login, then async read / queued writes on its own thread ───
struct Plant {
    std::string name, url, user, pass, system, app, ver;
    rti::RequestLogin::SysInfraType infra;
    std::function<void()> on_ready;                                   // plant thread, right after login
    std::function<void(int, const std::string&)> on_msg;              // plant thread
    std::atomic<bool> connected{false}, stop{false};
    std::atomic<uint64_t> gen{0};                                      // bumps on every (re)connect
    std::string fcm, ib;                                               // from the login response
    asio::io_context ioc{1};
    ssl::context ctx{ssl::context::tls_client};
    std::unique_ptr<WsStream> ws;
    std::deque<std::string> outq; bool writing = false;
    beast::flat_buffer rbuf;
    std::unique_ptr<asio::steady_timer> hb; int hb_s = 30;

    // Any thread. False = not connected: the message is dropped, never kept for a later session.
    bool send(std::string wire) {
        if (!connected.load()) return false;
        const uint64_t g = gen.load();
        asio::post(ioc, [this, g, w = std::move(wire)]() mutable {
            if (g != gen.load() || !connected.load()) return;
            push(std::move(w));
        });
        return true;
    }
    void push(std::string w) { outq.push_back(std::move(w)); if (!writing) do_write(); }   // plant thread only
    void do_write() {
        writing = true;
        ws->async_write(asio::buffer(outq.front()), [this](beast::error_code ec, std::size_t) {
            if (ec) { fail(ec, "write"); return; }
            outq.pop_front();
            if (!outq.empty()) do_write(); else writing = false;
        });
    }
    void do_read() {
        ws->async_read(rbuf, [this](beast::error_code ec, std::size_t) {
            if (ec) { fail(ec, "read"); return; }
            std::string wire = beast::buffers_to_string(rbuf.data()); rbuf.consume(rbuf.size());
            if (wire.size() >= 4) {
                std::string pl = wire.substr(4); rti::Base b;
                if (b.ParseFromString(pl) && on_msg) on_msg(b.template_id(), pl);
            }
            do_read();
        });
    }
    void beat() {
        hb->expires_after(std::chrono::seconds(hb_s));
        hb->async_wait([this](beast::error_code ec) {
            if (ec) return;
            rti::RequestHeartbeat h; h.set_template_id(18);
            h.set_ssboe(static_cast<int32_t>(std::chrono::duration_cast<std::chrono::seconds>(
                std::chrono::system_clock::now().time_since_epoch()).count()));
            push(proto_frame(h)); beat();
        });
    }
    void fail(beast::error_code ec, const char* what) {
        if (connected.exchange(false)) LOG("[MG %s] %s failed: %s — reconnecting", name.c_str(), what, ec.message().c_str());
        ioc.stop();
    }
    void connect_login() {
        std::string u = url, host, port = "443";
        if (u.rfind("wss://", 0) == 0) u = u.substr(6);
        auto c = u.find(':'); if (c != std::string::npos) { host = u.substr(0, c); port = u.substr(c + 1); } else host = u;
        tcp::resolver resolver(ioc);
        auto results = resolver.resolve(host, port);
        ws = std::make_unique<WsStream>(ioc, ctx);
        beast::get_lowest_layer(*ws).expires_after(std::chrono::seconds(20));
        beast::get_lowest_layer(*ws).connect(results);
        beast::get_lowest_layer(*ws).socket().set_option(tcp::no_delay(true));
        if (!SSL_set_tlsext_host_name(ws->next_layer().native_handle(), host.c_str())) throw std::runtime_error("SSL SNI");
        ws->next_layer().handshake(ssl::stream_base::client);
        ws->set_option(websocket::stream_base::decorator([](websocket::request_type& r) { r.set(beast::http::field::user_agent, "manual_gateway/1.0"); }));
        ws->handshake(host + ":" + port, "/");
        ws->binary(true);
        rti::RequestLogin req;
        req.set_template_id(10); req.set_template_version("3.9"); req.set_user(user); req.set_password(pass);
        req.set_system_name(system); req.set_app_name(app); req.set_app_version(ver); req.set_infra_type(infra);
        ws->write(asio::buffer(proto_frame(req)));
        for (;;) {
            beast::flat_buffer buf; ws->read(buf);
            std::string wire = beast::buffers_to_string(buf.data()); if (wire.size() < 4) continue;
            std::string pl = wire.substr(4); rti::Base b; if (!b.ParseFromString(pl) || b.template_id() != 11) continue;
            rti::ResponseLogin r; r.ParseFromString(pl);
            if (r.rp_code().empty() || r.rp_code(0) != "0")
                throw std::runtime_error("login refused rp_code=" + (r.rp_code().empty() ? std::string("?") : r.rp_code(0)));
            fcm = r.fcm_id(); ib = r.ib_id();
            if (r.heartbeat_interval() > 5) hb_s = std::max(5, static_cast<int>(r.heartbeat_interval()) - 5);
            break;
        }
        beast::get_lowest_layer(*ws).expires_never();
        LOG("[MG %s] login OK (fcm=%s ib=%s heartbeat %ds)", name.c_str(), fcm.c_str(), ib.c_str(), hb_s);
    }
    void run_forever() {
        ctx.load_verify_file("certs/rithmic_ssl_cert_auth_params");
        ctx.set_verify_mode(ssl::verify_peer);
        int delay = 5;
        while (!stop.load()) {
            try {
                ioc.restart(); outq.clear(); writing = false; rbuf.consume(rbuf.size());
                connect_login();
                ++gen; connected = true; delay = 5;
                hb = std::make_unique<asio::steady_timer>(ioc);
                rti::RequestHeartbeat h; h.set_template_id(18); push(proto_frame(h));
                if (on_ready) on_ready();
                do_read(); beat();
                ioc.run();
            } catch (std::exception& e) {
                LOG("[MG %s] session error: %s", name.c_str(), e.what());
                delay = std::min(60, delay * 2);
            }
            connected = false; hb.reset(); ws.reset();
            for (int i = 0; i < delay * 10 && !stop.load(); ++i) std::this_thread::sleep_for(std::chrono::milliseconds(100));
        }
    }
};

static std::atomic<bool> g_stop{false};
static void on_sig(int) { g_stop = true; }

int main(int argc, char* argv[]) {
    std::string cfg_path; int port = 8196; mg::Limits lim; bool dry = false, auto_tag = false;
    for (int i = 1; i < argc; ++i) {
        std::string a = argv[i];
        auto nxt = [&]() -> std::string { return i + 1 < argc ? argv[++i] : ""; };
        if (a == "--config") cfg_path = nxt();
        else if (a == "--port") port = std::atoi(nxt().c_str());
        else if (a == "--max-qty") lim.max_qty = std::atoi(nxt().c_str());
        else if (a == "--max-pos") lim.max_pos = std::atoi(nxt().c_str());
        else if (a == "--max-day-loss") lim.max_day_loss = std::atof(nxt().c_str());
        else if (a == "--tick") lim.tick = std::atof(nxt().c_str());
        else if (a == "--dry") dry = true;
        else if (a == "--auto-tag") auto_tag = true;          // tag orders AUTO instead of MANUAL
        else { std::fprintf(stderr, "usage: manual_gateway --config config/<account>_config.json [--port 8196] [--max-qty 2] [--max-pos 2] [--max-day-loss 500] [--dry]\n"); return 2; }
    }
    if (cfg_path.empty()) { std::fprintf(stderr, "manual_gateway: --config is required\n"); return 2; }
    OrbConfig cfg = OrbConfig::from_file(cfg_path);
    const std::string contract = cfg.trade_contract.empty() ? cfg.symbol : cfg.trade_contract;
    {   // The account named in the config file must be the account the environment resolved to. A gateway started without the
        // account's own .env.<name> picks up the login's DEFAULT account (2026-12-09 dry test: the old Tradeify account).
        std::string text; if (FILE* f = std::fopen(cfg_path.c_str(), "r")) { char b[4096]; size_t n; while ((n = std::fread(b, 1, sizeof b, f)) > 0) text.append(b, n); std::fclose(f); }
        const std::string want = mg::jstr(text, "account_id");
        if (want.empty()) { std::fprintf(stderr, "manual_gateway: %s names no account_id — refusing to guess the account\n", cfg_path.c_str()); return 2; }
        if (want != cfg.account_id) {
            std::fprintf(stderr, "manual_gateway: the config names account %s but the environment resolves to %s — start it with the account's .env.<name> loaded. Refusing.\n",
                         want.c_str(), cfg.account_id.c_str()); return 2; }
    }
    if (cfg.trade_route == "Rithmic Order Routing") { std::fprintf(stderr, "manual_gateway: refusing the route 'Rithmic Order Routing'\n"); return 2; }
    if (!dry && (cfg.rithmic_user.empty() || cfg.rithmic_password.empty() || cfg.account_id.empty())) {
        std::fprintf(stderr, "manual_gateway: %s_USER / _PASSWORD / account id not set\n", cfg.order_env_prefix.c_str()); return 2; }
    std::signal(SIGINT, on_sig); std::signal(SIGTERM, on_sig); std::signal(SIGPIPE, SIG_IGN);

    mg::Book book(lim, cfg.point_value);
    book.dry = dry;
    Plant op, pp;
    std::string fcm = cfg.fcm_id, ib = cfg.ib_id;
    std::mutex mu;                                                     // guards book + fcm/ib

    // ── the book's two outputs: a new order and a cancel ────────────────────────────────────────────────────
    book.send_order = [&](const mg::Ord& o) -> bool {
        if (dry) return true;
        rti::RequestNewOrder r;
        r.set_template_id(312); r.set_fcm_id(fcm); r.set_ib_id(ib); r.set_account_id(cfg.account_id);
        r.set_symbol(contract); r.set_exchange(cfg.exchange); r.set_quantity(o.qty);
        const int ot = o.type == "limit" ? 1 : o.type == "stop" ? 4 : 2;
        r.set_order_type(ot); r.set_transaction_type(o.side > 0 ? 1 : 2);
        if (ot == 1) r.set_price(o.price);
        if (ot == 4) r.set_trigger_price(o.price);
        r.set_user_tag(o.tag); r.set_duration(rti::RequestNewOrder::DAY);
        r.set_manual_or_auto_select(auto_tag ? rti::RequestNewOrder::AUTO : rti::RequestNewOrder::MANUAL);
        r.set_trade_route(cfg.trade_route);
        const bool ok = op.send(proto_frame(r));
        LOG("[MG] %s NEW %s %s qty=%d %s price=%.2f tag=%s role=%s", ok ? "SENT" : "DROPPED (not connected)", o.side > 0 ? "BUY" : "SELL",
            contract.c_str(), o.qty, o.type.c_str(), o.price, o.tag.c_str(), o.role.c_str());
        return ok;
    };
    book.send_cancel = [&](const mg::Ord& o) -> bool {
        if (dry) return true;
        rti::RequestCancelOrder r;
        r.set_template_id(316); r.set_basket_id(o.id); r.set_account_id(cfg.account_id); r.set_fcm_id(fcm); r.set_ib_id(ib);
        r.set_manual_or_auto(auto_tag ? 2 : 1);
        const bool ok = op.send(proto_frame(r));
        LOG("[MG] %s CANCEL basket=%s tag=%s", ok ? "SENT" : "DROPPED (not connected)", o.id.c_str(), o.tag.c_str());
        return ok;
    };

    auto setup = [&](Plant& p, const char* nm, rti::RequestLogin::SysInfraType infra) {
        p.name = nm; p.url = cfg.rithmic_url; p.user = cfg.rithmic_user; p.pass = cfg.rithmic_password; p.system = cfg.rithmic_system_name;
        p.app = cfg.app_name; p.ver = cfg.app_version; p.infra = infra;
    };
    setup(op, "order", rti::RequestLogin::ORDER_PLANT); setup(pp, "pnl", rti::RequestLogin::PNL_PLANT);
    op.on_ready = [&]() {
        { std::lock_guard<std::mutex> lk(mu); if (fcm.empty()) fcm = op.fcm; if (ib.empty()) ib = op.ib; }
        rti::RequestSubscribeForOrderUpdates s; s.set_template_id(308); s.set_fcm_id(fcm); s.set_ib_id(ib); s.set_account_id(cfg.account_id);
        op.push(proto_frame(s));
    };
    op.on_msg = [&](int tid, const std::string& pl) {
        std::lock_guard<std::mutex> lk(mu);
        if (tid == 351) {
            rti::RithmicOrderNotification n; if (!n.ParseFromString(pl)) return;
            if (!n.account_id().empty() && n.account_id() != cfg.account_id) return;
            book.on_rithmic(n.user_tag(), n.basket_id(), static_cast<int>(n.notify_type()), n.status(), n.transaction_type(), n.quantity(),
                            n.price(), n.total_fill_size(), n.is_snapshot());
        } else if (tid == 352) {
            rti::ExchangeOrderNotification n; if (!n.ParseFromString(pl)) return;
            if (!n.account_id().empty() && n.account_id() != cfg.account_id) return;
            LOG("[MG] 352 type=%d basket=%s tag=%s fill=%d@%.2f status=%s", static_cast<int>(n.notify_type()), n.basket_id().c_str(),
                n.user_tag().c_str(), n.fill_size(), n.fill_price(), n.status().c_str());
            book.on_exchange(n.user_tag(), n.basket_id(), static_cast<int>(n.notify_type()), n.fill_price(), n.fill_size(), n.is_snapshot());
        } else if (tid == 313 || tid == 315) {                          // new-order response
            rti::ResponseNewOrder r; if (!r.ParseFromString(pl)) return;
            const std::string rc = r.rp_code().empty() ? "" : r.rp_code(0);
            if (!rc.empty() && rc != "0") { book.note("order refused by the broker: rp_code " + rc + (r.user_msg().empty() ? "" : " " + r.user_msg(0))); LOG("[MG] new-order response rp_code=%s", rc.c_str()); }
        } else if (tid == 317) {
            rti::ResponseCancelOrder r; if (!r.ParseFromString(pl)) return;
            const std::string rc = r.rp_code().empty() ? "" : r.rp_code(0);
            if (!rc.empty() && rc != "0") { book.note("cancel refused by the broker: rp_code " + rc); LOG("[MG] cancel response basket=%s rp_code=%s", r.basket_id().c_str(), rc.c_str()); }
        }
    };
    pp.on_ready = [&]() {
        rti::RequestPnLPositionUpdates s; s.set_template_id(400); s.set_request(rti::RequestPnLPositionUpdates::SUBSCRIBE);
        s.set_fcm_id(fcm); s.set_ib_id(ib); s.set_account_id(cfg.account_id); pp.push(proto_frame(s));
        rti::RequestPnLPositionSnapshot q; q.set_template_id(402); q.set_fcm_id(fcm); q.set_ib_id(ib); q.set_account_id(cfg.account_id); pp.push(proto_frame(q));
    };
    pp.on_msg = [&](int tid, const std::string& pl) {
        if (tid != 451) return;
        rti::AccountPnLPositionUpdate u; if (!u.ParseFromString(pl)) return;
        if (!u.account_id().empty() && u.account_id() != cfg.account_id) return;
        std::lock_guard<std::mutex> lk(mu);
        book.on_account(u.net_quantity(), u.account_balance(), u.day_pnl(), u.open_position_pnl());
    };

    std::thread t_op, t_pp;
    if (!dry) { t_op = std::thread([&] { op.run_forever(); }); t_pp = std::thread([&] { pp.run_forever(); }); }

    // ── command socket (127.0.0.1 only) ───────────────────────────────────────────────────────────────────
    int ls = ::socket(AF_INET, SOCK_STREAM, 0); int one = 1; ::setsockopt(ls, SOL_SOCKET, SO_REUSEADDR, &one, sizeof one);
    sockaddr_in ad{}; ad.sin_family = AF_INET; ad.sin_port = htons(static_cast<uint16_t>(port)); ad.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    if (::bind(ls, reinterpret_cast<sockaddr*>(&ad), sizeof ad) != 0 || ::listen(ls, 16) != 0) { std::perror("manual_gateway: bind 127.0.0.1"); return 1; }
    timeval tv{1, 0}; ::setsockopt(ls, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof tv);
    LOG("[MG] %s account=%s contract=%s route='%s' %s — commands on 127.0.0.1:%d — DISARMED · max qty %d · max position %d · day-loss stop $%.0f",
        cfg.account_label.c_str(), cfg.account_id.c_str(), contract.c_str(), cfg.trade_route.c_str(), dry ? "DRY (no broker session)" : "LIVE", port,
        lim.max_qty, lim.max_pos, lim.max_day_loss);

    while (!g_stop.load()) {
        int c = ::accept(ls, nullptr, nullptr);
        if (c < 0) continue;
        timeval ctv{2, 0}; ::setsockopt(c, SOL_SOCKET, SO_RCVTIMEO, &ctv, sizeof ctv);
        std::string line; char buf[2048];
        while (line.find('\n') == std::string::npos && line.size() < 8192) { ssize_t n = ::recv(c, buf, sizeof buf, 0); if (n <= 0) break; line.append(buf, static_cast<size_t>(n)); }
        std::string out;
        {
            std::lock_guard<std::mutex> lk(mu);
            book.set_link(dry ? true : op.connected.load(), dry ? true : pp.connected.load());
            out = book.command(line);
            const std::string opn = mg::jstr(line, "op");
            if (opn != "state") LOG("[MG] cmd %s → %s", line.substr(0, line.find('\n')).c_str(), out.substr(0, 160).c_str());
            if (opn == "state") out = "{\"ok\":true,\"label\":\"" + mg::esc(cfg.account_label) + "\",\"account\":\"" + mg::esc(cfg.account_id) + "\",\"contract\":\"" +
                                      mg::esc(contract) + "\",\"dry\":" + (dry ? "true" : "false") + "," + book.state_fields() + "}";
        }
        out += "\n"; ::send(c, out.data(), out.size(), MSG_NOSIGNAL); ::close(c);
    }
    LOG("[MG] stopping — working orders are LEFT at the exchange (cancel them from the chart or the broker platform first)");
    op.stop = true; pp.stop = true; op.ioc.stop(); pp.ioc.stop();
    if (t_op.joinable()) t_op.join();
    if (t_pp.joinable()) t_pp.join();
    ::close(ls);
    return 0;
}
