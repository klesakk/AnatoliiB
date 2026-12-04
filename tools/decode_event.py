from pytoniq_core import Cell

for name, hx in (
    ("event", "b5ee9c7201010101003900006ecc1a97b3000001a240e7ee79288a049937d1876ad44006e60c55e7b5460462af977082ccd65eacf169bf3d0ce5d291c0f20983fed71f50"),
    ("bounce", "b5ee9c72010101010026000048ffffffffcc1a97b0000001a240e70e89511409326fa800dcc18abcf6a8c08c55f2ee1059"),
):
    s = Cell.one_from_boc(bytes.fromhex(hx)).begin_parse()
    print("==", name, "op", hex(s.load_uint(32)), "qid", s.load_uint(64))
    for i in range(4):
        try:
            print("  coins", i, s.load_coins())
        except Exception as e:
            print("  coins", i, "нет:", type(e).__name__)
            break
    try:
        print("  addr", s.load_address())
    except Exception:
        pass
