import os, sys
sys.path.insert(0, "/opt/pumprdr")
import asyncio
from aiogram import Bot
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
import tg

UID = 1102548374
MINT = "EQAvlWFDxGF2lXm67y4yzC17wYKD9A0guwPkMs1gOsM__NOT"
DELTA = 82130205329


async def main():
    c = tg._conn()
    r = c.execute("SELECT p.wallet_id, w.address FROM positions p"
                  " JOIN wallets w ON w.id = p.wallet_id"
                  " WHERE p.id = 47").fetchone()
    c.close()
    print("wallet", r["wallet_id"], r["address"][:10])
    bot = Bot(os.environ["TG_TOKEN"],
              default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    await tg._ton_incoming(bot, UID, r["wallet_id"], r["address"], MINT, DELTA)
    await bot.session.close()


asyncio.run(main())
