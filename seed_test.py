import sqlite3
c = sqlite3.connect("data/bot.db")
c.execute("INSERT INTO clients(email) VALUES(?)", ("test@local",))
c.commit()
print("client ok")