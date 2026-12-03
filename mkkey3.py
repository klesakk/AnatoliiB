import base64, os, db, wallet
k = os.urandom(32)
c = db.connect("data/bot.db")
c.execute("INSERT INTO vault_keys (version, fingerprint) VALUES (3, ?)", (wallet.fingerprint(k),))
c.commit()
print(base64.b64encode(k).decode())
