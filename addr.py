import db
from solders.pubkey import Pubkey
a = db.connect("data/bot.db").execute("SELECT address FROM wallets WHERE id=1").fetchone()[0]
print(repr(a), len(a))
print(Pubkey.from_string(a))
open("addr.txt","w",encoding="utf-8").write(a)
