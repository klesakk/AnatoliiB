from pathlib import Path

p = Path("services/engines.py")
s = p.read_text(encoding="utf-8")
a = '''    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    rows = [[InlineKeyboardButton(text="\U0001F4C8 \u0433\u0440\u0430\u0444\u0438\u043a",
                                  url="https://dexscreener.com/ton/%s" % mint),
             InlineKeyboardButton(text="\U0001F0CF \u043a\u0430\u0440\u0442\u043e\u0447\u043a\u0430", callback_data="res:%s" % mint)]]'''
assert s.count(a) == 1, s.count(a)
b = '''    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CopyTextButton
    rows = [[InlineKeyboardButton(text="\U0001F4C8 \u0433\u0440\u0430\u0444\u0438\u043a",
                                  url="https://dexscreener.com/ton/%s" % mint),
             InlineKeyboardButton(text="\U0001F0CF \u043a\u0430\u0440\u0442\u043e\u0447\u043a\u0430", callback_data="res:%s" % mint)],
            [InlineKeyboardButton(text="\U0001F4CB \u0430\u0434\u0440\u0435\u0441",
                                  copy_text=CopyTextButton(text=mint))]]'''
s = s.replace(a, b)
p.write_text(s, encoding="utf-8")
print("ok")
