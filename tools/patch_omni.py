import pathlib
P = pathlib.Path("services/omniston.py")
s = P.read_text(encoding="utf-8")

old = '''    await ws.send_json({"jsonrpc": "2.0", "id": mid, "method": method, "params": params})
    while True:
        msg = await ws.receive_json(timeout=8)
        if msg.get("id") == mid:
            if msg.get("error"):
                raise RuntimeError(str(msg["error"])[:120])
            return msg.get("result")'''
assert s.count(old) == 1, "rpc"
s = s.replace(old, '''    await ws.send_json({"jsonrpc": "2.0", "id": mid, "method": method, "params": params})
    while True:
        msg = await ws.receive_json(timeout=8)
        if str(msg.get("id")) != str(mid):
            continue
        if msg.get("error"):
            raise RuntimeError("omniston: " + str(msg["error"])[:120])
        return msg.get("result")''')

old = '''            quote = None
            while loop.time() < end:
                msg = await ws.receive_json(timeout=timeout)
                p = msg.get("params") or {}
                if p.get("subscription") != sub:
                    continue
                r = p.get("result") or {}
                if "quote_updated" in r:
                    q = (r.get("quote_updated") or {}).get("quote") or {}
                    if q.get("swap"):
                        quote = q
                        break
            if not quote:
                raise RuntimeError("omniston: нет котировки")'''
assert s.count(old) == 1, "loop"
s = s.replace(old, '''            quote = None
            bare = None
            while loop.time() < end:
                msg = await ws.receive_json(timeout=max(0.5, end - loop.time()))
                if msg.get("error"):
                    raise RuntimeError("omniston: " + str(msg["error"])[:120])
                p = msg.get("params") or {}
                if p.get("subscription") is not None and str(p.get("subscription")) != str(sub):
                    continue
                r = p.get("result") or msg.get("result") or {}
                q = ((r.get("quote_updated") or {}).get("quote")
                     or r.get("quote") or {})
                if not q:
                    continue
                if q.get("swap"):
                    quote = q
                    break
                bare = q
            if not quote:
                raise RuntimeError("omniston: нет котировки" if not bare
                                   else "omniston: маршрута нет (%s)" % str(bare)[:90])''')
P.write_text(s, encoding="utf-8")
print("patched omniston")
