from pathlib import Path

p = Path("services/engines.py")
s = p.read_text(encoding="utf-8")


def sub(a, b, name):
    global s
    assert s.count(a) == 1, (name, s.count(a))
    s = s.replace(a, b)


sub('''                        liq = float((pair.get("liquidity") or {}).get("usd") or 0) or p["liq"]
                        bought.add(mint)''',
    '''                        liq = float((pair.get("liquidity") or {}).get("usd") or 0) or p["liq"]''',
    "no early bought")

sub('''                        if jobs:
                            await asyncio.gather(*jobs, return_exceptions=True)''',
    '''                        if jobs:
                            bought.add(mint)
                            await asyncio.gather(*jobs, return_exceptions=True)''',
    "bought on jobs")

p.write_text(s, encoding="utf-8")
print("ok")
