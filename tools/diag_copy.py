import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import asyncio, json
import services.engines as E
import services.ton as ton

TGT = "EQAkfmazEysfnKWhX8_hg8AV7TedVNeZl0-C4BESzk-kHUE9"


async def main():
    d = await asyncio.to_thread(
        ton._get, f"/v2/accounts/{ton.raw(TGT)}/events", {"limit": 20})
    evs = (d or {}).get("events") or []
    print("events:", len(evs))
    for e in evs[:6]:
        kinds = [a.get("type") for a in (e.get("actions") or [])]
        print("  lt", e.get("lt"), kinds)
    mints = await E._ton_buys(TGT, set(), {})
    print("mints:", mints)
    for c in ("0:998843f9463c665e5473703a7348e34624818895ed3ac50454b9037794320287",):
        print("presale", c[:12], "->", await asyncio.to_thread(E._mint_by_presale, c, TGT))


asyncio.run(main())
