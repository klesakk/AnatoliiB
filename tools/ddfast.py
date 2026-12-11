"""Poll the payout three times finer: same budget, instant reaction."""
p = "services/ton_trading.py"
s = open(p).read()

a = "for _j in range(14):"
assert s.count(a) == 2, ("loop", s.count(a))
s = s.replace(a, "for _j in range(40):")

b = "time.sleep(0.7 if _j < 7 else 1.2)"
assert s.count(b) == 2, ("sleep", s.count(b))
s = s.replace(b, "time.sleep(0.3 if _j < 7 else 0.4)")

compile(s, p, "exec")
open(p, "w").write(s)
print("OK")
