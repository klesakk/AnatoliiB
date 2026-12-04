import pathlib
P = pathlib.Path("services/ton_trading.py")
s = P.read_text(encoding="utf-8")
old = '''    msgs = asyncio.run(OM.build_swap(mint, int(nano), row["address"],
                                     max(300, int(slip_bps or 300))))'''
assert s.count(old) == 1, "build_swap call"
s = s.replace(old, '''    msgs = asyncio.run(OM.build_swap(mint, int(nano), row["address"],
                                     max(300, int(slip_bps or 300)), timeout=4.0))''')
P.write_text(s, encoding="utf-8")
print("patched timeout arg")
