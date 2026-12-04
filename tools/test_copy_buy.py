import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import asyncio
from aiogram import Bot
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
import config
import services.engines as E

MINT = "EQAvlWFDxGF2lXm67y4yzC17wYKD9A0guwPkMs1gOsM__NOT"
AMT = 25_000_000
UID = 1102548374


async def main():
    cfg = config.load()
    bot = Bot(os.environ["TG_TOKEN"],
              default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    await E._buy_ton(bot, cfg, UID, MINT, AMT, "копия")
    await bot.session.close()


asyncio.run(main())
