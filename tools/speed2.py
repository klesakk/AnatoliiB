import io
p = "services/tokeninfo.py"
s = io.open(p, encoding="utf-8").read()
a = '''    try:
        out["verification"] = (meta.get("verification") or "").lower()
        if int(meta.get("holders_count") or 0) > 20:
            hd = requests.get(f"{TONA}/v2/jettons/{addr}/holders",
                              params={"limit": 10, "offset": 0}, timeout=4, headers=ton._hdr())
            if hd.status_code == 200:
                items = (hd.json() or {}).get("addresses") or []
                tot = float(meta.get("total_supply") or 0)
                top = sum(float(i.get("balance") or 0) for i in items[:10])
                if tot > 0 and top > 0:
                    out["top10"] = min(100.0, top / tot * 100.0)
    except Exception:
        pass
'''
assert s.count(a) == 1, ("a", s.count(a))
b = '''    out["verification"] = (meta.get("verification") or "").lower()

    def _top10():
        try:
            if int(meta.get("holders_count") or 0) <= 20:
                return None
            hd = requests.get(f"{TONA}/v2/jettons/{addr}/holders",
                              params={"limit": 10, "offset": 0}, timeout=4, headers=ton._hdr())
            if hd.status_code != 200:
                return None
            items = (hd.json() or {}).get("addresses") or []
            tot = float(meta.get("total_supply") or 0)
            top = sum(float(i.get("balance") or 0) for i in items[:10])
            if tot > 0 and top > 0:
                return min(100.0, top / tot * 100.0)
        except Exception:
            return None
        return None

    import concurrent.futures as _cf
    _tpool = _cf.ThreadPoolExecutor(max_workers=1)
    _tf = _tpool.submit(_top10)
'''
s = s.replace(a, b, 1)
c = '''            out["pair"]["marketCap"] = out["pair"]["fdv"]
    except Exception:
        pass
    return out
'''
assert s.count(c) == 1, ("c", s.count(c))
d = '''            out["pair"]["marketCap"] = out["pair"]["fdv"]
    except Exception:
        pass
    try:
        _t10 = _tf.result(timeout=5)
        if _t10:
            out["top10"] = _t10
    except Exception:
        pass
    _tpool.shutdown(wait=False)
    return out
'''
s = s.replace(c, d, 1)
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
