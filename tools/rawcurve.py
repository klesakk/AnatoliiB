import io
p = "services/tokeninfo.py"
s = io.open(p, encoding="utf-8").read()
if "def _raw(" not in s:
    a = 'def _ds_pool(addr: str):\n'
    assert s.count(a) == 1, ("a", s.count(a))
    s = s.replace(a, '''def _raw(addr: str) -> str:
    """Raw workchain:hex form of an EQ/UQ address; "" when unparsable."""
    try:
        import base64
        a0 = (addr or "").strip()
        if ":" in a0:
            return a0.lower()
        b = base64.urlsafe_b64decode(a0 + "=" * (-len(a0) % 4))
        if len(b) < 34:
            return ""
        return "%d:%s" % (b[1], b[2:34].hex())
    except Exception:
        return ""


''' + a, 1)

    a2 = ('    if not (out.get("pair") or {}).get("pairAddress"):\n'
          '        try:\n'
          '            import services.ton_trading as _tt\n'
          '            _cv = _tt.presale_of(addr)\n'
          '            if _cv:\n'
          '                if not out.get("pair"):\n'
          '                    out["pair"] = {"chainId": "ton", "dexId": "curve",\n'
          '                                   "baseToken": {"address": addr,\n'
          '                                                 "name": jm.get("name") or "",\n'
          '                                                 "symbol": jm.get("symbol") or ""},\n'
          '                                   "info": {"imageUrl": jm.get("image"), "socials": []}}\n'
          '                out["pair"]["pairAddress"] = _cv\n'
          '                out["pair"]["dexId"] = "curve"\n'
          '        except Exception:\n'
          '            pass\n')
    assert s.count(a2) == 1, ("a2", s.count(a2))
    b2 = ('    if not (out.get("pair") or {}).get("pairAddress"):\n'
          '        _cv = ""\n'
          '        try:\n'
          '            import services.chart as _ch0\n'
          '            _r0 = _raw(addr)\n'
          '            if _r0 and _ch0._dex_trades(_r0):\n'
          '                _cv = _r0\n'
          '        except Exception:\n'
          '            _cv = ""\n'
          '        if not _cv:\n'
          '            try:\n'
          '                import services.ton_trading as _tt\n'
          '                _cv = _tt.presale_of(addr)\n'
          '            except Exception:\n'
          '                _cv = ""\n'
          '        if _cv:\n'
          '            if not out.get("pair"):\n'
          '                out["pair"] = {"chainId": "ton", "dexId": "curve",\n'
          '                               "baseToken": {"address": addr,\n'
          '                                             "name": jm.get("name") or "",\n'
          '                                             "symbol": jm.get("symbol") or ""},\n'
          '                               "info": {"imageUrl": jm.get("image"), "socials": []}}\n'
          '            out["pair"]["pairAddress"] = _cv\n'
          '            out["pair"]["dexId"] = "curve"\n')
    s = s.replace(a2, b2, 1)

    a3 = ('            if not _tr:\n'
          '                _alt, _altd = "", ""\n'
          '                try:\n'
          '                    _alt, _altd = _find_pool(addr) or "", "pool"\n')
    assert s.count(a3) == 1, ("a3", s.count(a3))
    b3 = ('            if not _tr:\n'
          '                _alt, _altd = "", ""\n'
          '                _r1 = _raw(addr)\n'
          '                if _r1 and _ch._dex_trades(_r1):\n'
          '                    _alt, _altd = _r1, "curve"\n'
          '                if not _alt:\n'
          '                    try:\n'
          '                        _alt, _altd = _find_pool(addr) or "", "pool"\n')
    s = s.replace(a3, b3, 1)
    s = s.replace('                except Exception:\n                    _alt = ""\n                if not _alt:\n                    try:\n                        import services.ton_trading as _tt1',
                  '                    except Exception:\n                        _alt = ""\n                if not _alt:\n                    try:\n                        import services.ton_trading as _tt1', 1)
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
