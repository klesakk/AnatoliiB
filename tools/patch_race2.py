from pathlib import Path

p = Path("services/exits_loop.py")
s = p.read_text(encoding="utf-8")
if ") + f\" \u043f\u043e <code>" in s:
    print("already")
    raise SystemExit(0)
a = '''                        + f" \u043f\u043e <code>{mint[:10]}\u2026</code>\\n\u0432\u044b\u0445\u043e\u0434 \u2248 {net / 1e9:.6f} TON")'''
b = '''                        ) + f" \u043f\u043e <code>{mint[:10]}\u2026</code>\\n\u0432\u044b\u0445\u043e\u0434 \u2248 {net / 1e9:.6f} TON")'''
assert s.count(a) == 1, s.count(a)
p.write_text(s.replace(a, b), encoding="utf-8")
print("ok")
