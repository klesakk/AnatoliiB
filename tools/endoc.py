import io
pairs = [
 ("services/tokeninfo.py", '    """Добивает ликвидность/FDV/объём по dexscreener, если строки пустые."""\n',
  '    """Fills liquidity/FDV/volume from dexscreener when rows are empty."""\n'),
 ("services/positions.py", '    """Цена в TON за жетон с коротким кэшем по минту."""\n',
  '    """Price in TON per jetton with a short per-mint cache."""\n'),
 ("services/ton_trading.py", '    """Где торгуется токен: pool (реальный пул), presale (кривая) или dex."""\n',
  '    """Where the token trades: pool, presale curve or external dex."""\n'),
]
for p, a, b in pairs:
    s = io.open(p, encoding="utf-8").read()
    if a in s:
        s = s.replace(a, b, 1)
        io.open(p, "w", encoding="utf-8").write(s)
print("ok")
