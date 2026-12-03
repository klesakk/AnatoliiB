import db, solana_client
a = db.connect("data/bot.db").execute("SELECT address FROM wallets WHERE id=1").fetchone()[0]
r = solana_client.connect("https://api.mainnet-beta.solana.com")
print(a, len(a))
print(r.call("getAccountInfo", [a, {"encoding": "base64"}]))
print(r.call("getBalance", [a, {"commitment": "confirmed"}]))
