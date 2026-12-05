import sys, os, json, importlib
sys.path.insert(0, "/opt/pumprdr")
os.chdir("/opt/pumprdr")

mods = ["tg", "services.engines", "services.exits_loop", "services.ton_trading",
        "services.positions", "services.orders", "services.tokeninfo", "services.ton",
        "services.wallets", "services.limits", "services.omniston", "services.chart",
        "services.i18n", "services.admin", "services.watch"]
for m in mods:
    try:
        importlib.import_module(m)
        print("import OK", m, flush=True)
    except Exception as e:
        print("import FAIL", m, type(e).__name__, str(e)[:120], flush=True)

import tg, config, db
import services.engines as E
import services.exits_loop as EX
import services.ton_trading as TT
import services.orders as O
import services.tokeninfo as TI
import services.wallets as W

print("--- funcs", flush=True)
need = [(tg, "screen_positions"), (tg, "ton_pos_card"), (tg, "do_sell"),
        (tg, "_await_fill"), (tg, "screen_copy"), (tg, "screen_snipe"),
        (tg, "screen_ord"), (tg, "st_wd_amount"), (tg, "screen_wallet"),
        (E, "snipe_loop"), (E, "dep_loop"), (E, "copy_loop"), (E, "_pump_feed"),
        (E, "_new_pools"), (E, "_ton_buys"), (E, "_buy_ton"),
        (EX, "manage_loop"), (EX, "_once"),
        (TT, "buy_curve"), (TT, "sell_curve"), (TT, "sell_pct"), (TT, "withdraw"),
        (TT, "is_curve"), (TT, "quote_sell"), (O, "due"), (O, "add")]
for mod, name in need:
    f = getattr(mod, name, None)
    print(("fn OK " if callable(f) else "fn MISS ") + mod.__name__ + "." + name, flush=True)

print("--- handlers", flush=True)
src = open("tg.py", encoding="utf-8").read()
for key in ['F.data == "m:pos"', 'F.data == "buy:go"', 'F.data.startswith("spq:")',
            'F.data == "m:copy"', 'F.data == "m:snipe"', 'F.data == "m:ord"',
            'F.data == "m:tr"', 'F.data == "copy:set"', 'F.data == "snipe:d:add"',
            'F.data.startswith("adm:sweeprun")', 'F.data == "m:hist"',
            'F.data.startswith("sl:")', 'F.data.startswith("ad:")']:
    print("handler x%d %s" % (src.count(key), key), flush=True)
print("cb handlers total", len(tg.dp.callback_query.handlers), flush=True)
print("msg handlers total", len(tg.dp.message.handlers), flush=True)
print("markers: same>=2", "same >= 2" in src, flush=True)
print("markers: age", "AS age" in open("services/exits_loop.py", encoding="utf-8").read(), flush=True)

print("--- data files", flush=True)
for f in ["data/snipe.json", "data/copy.json", "data/snipe_dep.json", "data/copy_cursor.json"]:
    try:
        d = json.load(open(f, encoding="utf-8"))
        print("file OK", f, type(d).__name__, len(d), flush=True)
    except Exception as e:
        print("file", f, "->", type(e).__name__, flush=True)

cfg = config.load()
c = db.connect(cfg.db_path)
print("--- db", flush=True)
print("open pos", c.execute("select count(*) from positions where status='open'").fetchone()[0], flush=True)
print("open orders", c.execute("select count(*) from orders where status='open'").fetchone()[0], flush=True)
print("limits sl/tp", c.execute("select count(*) from limits where coalesce(stop_loss_pct,0)>0 or coalesce(take_profit_pct,0)>0").fetchone()[0], flush=True)

print("--- keys", flush=True)
for w in c.execute("select id, address from wallets where coalesce(chain,'sol')='ton' limit 5"):
    try:
        W.reveal_mnemonic(c, cfg, w["id"])
        print("key OK", w["id"], flush=True)
    except Exception as e:
        print("key FAIL", w["id"], str(e)[:60], flush=True)

print("--- feeds", flush=True)
try:
    print("pump feed rows", len(E._pump_feed()), flush=True)
except Exception as e:
    print("pump feed FAIL", str(e)[:80], flush=True)
try:
    print("new pools rows", len(E._new_pools()), flush=True)
except Exception as e:
    print("new pools FAIL", str(e)[:80], flush=True)

print("--- is_curve sanity", flush=True)
NOT = "EQAvlWFDxGF2lXm67y4yzC17wYKD9A0guwPkMs1gOsM__NOT"
print("NOT is_curve", TT.is_curve(NOT), flush=True)

print("--- exits dry", flush=True)
for r in EX._open(c):
    try:
        d = TT.bonding_data(r["mint"])
        x, y, tax = d[1], d[3], int(d[5]) * 10
        amt = int(r["amount_raw"] or 0)
        gross = x * amt // (y + amt)
        net = gross * (10000 - tax) // 10000
        spent = int(r["spent_lamports"] or 0)
        pnl = (net - spent) / spent * 100 if spent else 0
        print("pos %d pnl %.1f%% sl %s tp %s tr %s age %s" % (
            r["id"], pnl, r["sl"], r["tp"], r["tr"], round(r["age"] or 0)), flush=True)
    except Exception as e:
        print("pos", r["id"], "err", str(e)[:50], flush=True)

print("--- orders dry", flush=True)
for o in O.due(c):
    try:
        px = (TI.snapshot(o["mint"]) or {}).get("price") or 0
        print("order %d %s %s target %s px %s" % (o["id"], o["side"], o["kind"], o["target"], px), flush=True)
    except Exception as e:
        print("order", o["id"], "err", str(e)[:50], flush=True)

print("--- bot errors", flush=True)
try:
    t = open("/tmp/bot_err.log", encoding="utf-8").read()[-1500:]
    print(t if t.strip() else "(empty)", flush=True)
except Exception:
    print("(no log)", flush=True)
