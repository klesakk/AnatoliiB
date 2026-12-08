import io
p = "services/tokeninfo.py"
s = io.open(p, encoding="utf-8").read()
if "_seg(" not in s:
    a1 = '    out["decimals"] = int(jm.get("decimals") or 9)\n'
    assert s.count(a1) == 1, ("a1", s.count(a1))
    b1 = (a1 +
          '    if not jm.get("symbol"):\n'
          '        try:\n'
          '            _jr = requests.get("https://toncenter.com/api/v3/jetton/masters",\n'
          '                               params={"address": addr, "limit": 1}, timeout=5)\n'
          '            if _jr.status_code == 200:\n'
          '                _m0 = ((_jr.json() or {}).get("jetton_masters") or [{}])[0]\n'
          '                _jc = _m0.get("jetton_content") or {}\n'
          '                if isinstance(_jc.get("data"), dict):\n'
          '                    _jc = _jc["data"]\n'
          '                jm = {"symbol": _jc.get("symbol") or "", "name": _jc.get("name") or "",\n'
          '                      "decimals": _jc.get("decimals") or 9}\n'
          '                out["symbol"] = jm["symbol"]\n'
          '                out["name"] = jm["name"]\n'
          '                out["decimals"] = int(jm["decimals"] or 9)\n'
          '                if _m0.get("total_supply"):\n'
          '                    meta["total_supply"] = _m0["total_supply"]\n'
          '        except Exception:\n'
          '            pass\n')
    s = s.replace(a1, b1, 1)

    a2 = ('    if not out.get("pair"):\n'
          '        try:\n'
          '            _r2 = requests.get(DS.format(addr), timeout=8, headers=ton._hdr())\n')
    assert s.count(a2) == 1, ("a2", s.count(a2))
    b2 = ('    if not (out.get("pair") or {}).get("pairAddress"):\n'
          '        try:\n'
          '            import services.ton_trading as _tt0\n'
          '            _cv0 = _tt0.presale_of(addr)\n'
          '            if _cv0:\n'
          '                out["pair"] = {"chainId": "ton", "dexId": "curve",\n'
          '                               "baseToken": {"address": addr, "name": jm.get("name") or "",\n'
          '                                             "symbol": jm.get("symbol") or ""},\n'
          '                               "info": {"imageUrl": jm.get("image"), "socials": []},\n'
          '                               "pairAddress": _cv0}\n'
          '        except Exception:\n'
          '            pass\n' + a2)
    s = s.replace(a2, b2, 1)

    a3 = '''    try:
        _pr = _f((out.get("pair") or {}).get("priceUsd"))
        if not _pr and (out.get("pair") or {}).get("pairAddress"):
            import services.chart as _ch
            _tr = _ch._dex_trades(out["pair"]["pairAddress"])
            if _tr:
                _pn = float(_tr[-1][1])
                out["pair"]["priceNative"] = repr(_pn)
                _pr = _pn * float(_ch._tonusd() or 0)
                if _pr:
                    out["pair"]["priceUsd"] = repr(_pr)
        _sup = _f(meta.get("total_supply")) / 1e9
        if _pr and _sup and out.get("pair") and not out["pair"].get("fdv"):
            out["pair"]["fdv"] = "%.2f" % (_pr * _sup)
    except Exception:
        pass
    return out
'''
    assert s.count(a3) == 1, ("a3", s.count(a3))
    b3 = '''    try:
        _pr = _f((out.get("pair") or {}).get("priceUsd"))
        if not _pr and (out.get("pair") or {}).get("pairAddress"):
            import services.chart as _ch
            _tr = _ch._dex_trades(out["pair"]["pairAddress"])
            if _tr:
                _pn = float(_tr[-1][1])
                out["pair"]["priceNative"] = repr(_pn)
                _usd = float(_ch._tonusd() or 0)
                _pr = _pn * _usd
                if _pr:
                    out["pair"]["priceUsd"] = repr(_pr)
                _now = time.time()

                def _seg(sec):
                    _lo = _now - sec
                    return [t for t in _tr if t[0] >= _lo]

                def _pct(sec):
                    _s = _seg(sec)
                    if not _s:
                        return "0"
                    _p0 = float(_s[0][1])
                    return ("%.2f" % ((_pn - _p0) / _p0 * 100.0)) if _p0 > 0 else "0"

                out["pair"]["priceChange"] = {"m5": _pct(300), "h1": _pct(3600),
                                              "h6": _pct(21600), "h24": _pct(86400)}
                out["pair"]["volume"] = {"h24": "%.2f" % (sum(t[2] for t in _seg(86400)) * _usd)}
                out["pair"]["pairCreatedAt"] = int(_tr[0][0] * 1000)
                try:
                    _bl = 0.0
                    for _u in ("https://toncenter.com/api/v2/getAddressBalance",
                               "https://toncenter.com/api/v3/addressInformation"):
                        _br = requests.get(_u, params={"address": out["pair"]["pairAddress"]},
                                           timeout=5)
                        if _br.status_code == 200:
                            _bd = _br.json() or {}
                            _bl = _f(_bd.get("result") or _bd.get("balance")) / 1e9
                            if _bl:
                                break
                    if _bl:
                        out["pair"]["liquidity"] = {"usd": "%.2f" % (_bl * 2 * _usd)}
                except Exception:
                    pass
        _dec = int(out.get("decimals") or 9)
        _sup = _f(meta.get("total_supply")) / (10 ** _dec)
        if _pr and _sup and out.get("pair") and not out["pair"].get("fdv"):
            out["pair"]["fdv"] = "%.2f" % (_pr * _sup)
            out["pair"]["marketCap"] = out["pair"]["fdv"]
    except Exception:
        pass
    return out
'''
    s = s.replace(a3, b3, 1)
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
