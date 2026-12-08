import io
p = "services/tokeninfo.py"
s = io.open(p, encoding="utf-8").read()
a2 = ('    if not (out.get("pair") or {}).get("pairAddress"):\n'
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
      '            pass\n')
assert s.count(a2) == 1, ("a2", s.count(a2))
s = s.replace(a2, "", 1)

a4 = '            _tr = _ch._dex_trades(out["pair"]["pairAddress"])\n            if _tr:\n'
assert s.count(a4) == 1, ("a4", s.count(a4))
b4 = ('            _tr = _ch._dex_trades(out["pair"]["pairAddress"])\n'
      '            if not _tr:\n'
      '                _alt, _altd = "", ""\n'
      '                try:\n'
      '                    _alt, _altd = _find_pool(addr) or "", "pool"\n'
      '                except Exception:\n'
      '                    _alt = ""\n'
      '                if not _alt:\n'
      '                    try:\n'
      '                        import services.ton_trading as _tt1\n'
      '                        _alt, _altd = _tt1.presale_of(addr) or "", "curve"\n'
      '                    except Exception:\n'
      '                        _alt = ""\n'
      '                if _alt and _alt != out["pair"]["pairAddress"]:\n'
      '                    out["pair"]["pairAddress"] = _alt\n'
      '                    out["pair"]["dexId"] = _altd\n'
      '                    _tr = _ch._dex_trades(_alt)\n'
      '            if _tr:\n')
s = s.replace(a4, b4, 1)

a5 = ('                    _bl = 0.0\n'
      '                    for _u in ("https://toncenter.com/api/v2/getAddressBalance",\n'
      '                               "https://toncenter.com/api/v3/addressInformation"):\n'
      '                        _br = requests.get(_u, params={"address": out["pair"]["pairAddress"]},\n'
      '                                           timeout=5)\n'
      '                        if _br.status_code == 200:\n'
      '                            _bd = _br.json() or {}\n'
      '                            _bl = _f(_bd.get("result") or _bd.get("balance")) / 1e9\n'
      '                            if _bl:\n'
      '                                break\n')
assert s.count(a5) == 1, ("a5", s.count(a5))
b5 = ('                    _bl = 0.0\n'
      '                    try:\n'
      '                        _ar = requests.get(f"{TONA}/v2/accounts/{out[\'pair\'][\'pairAddress\']}",\n'
      '                                           timeout=5, headers=ton._hdr())\n'
      '                        if _ar.status_code == 200:\n'
      '                            _bl = float((_ar.json() or {}).get("balance") or 0) / 1e9\n'
      '                    except Exception:\n'
      '                        _bl = 0.0\n'
      '                    if not _bl:\n'
      '                        for _u in ("https://toncenter.com/api/v2/getAddressBalance",\n'
      '                                   "https://toncenter.com/api/v3/addressInformation"):\n'
      '                            _br = requests.get(_u, params={"address": out["pair"]["pairAddress"]},\n'
      '                                               timeout=5)\n'
      '                            if _br.status_code == 200:\n'
      '                                _bd = _br.json() or {}\n'
      '                                _bl = _f(_bd.get("result") or _bd.get("balance")) / 1e9\n'
      '                                if _bl:\n'
      '                                    break\n')
s = s.replace(a5, b5, 1)
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
