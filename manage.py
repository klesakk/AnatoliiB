import argparse, base64, getpass, json, os, sys
from pathlib import Path
import config, db, vault, wallet

def key_new(a) -> int:
    key = os.urandom(32)
    with db.connect(a.db_path) as conn:
        conn.execute("INSERT INTO vault_keys (version, fingerprint) VALUES (?,?)",
                     (a.version, wallet.fingerprint(key)))
        conn.commit()
    print(f"VAULT_KEY_VERSION={a.version}")
    print(f"VAULT_MASTER_KEY={base64.b64encode(key).decode()}")
    return 0

def verify(a) -> int:
    cfg = config.load()
    bad = 0
    with db.connect(cfg.db_path) as conn:
        for row in conn.execute("SELECT * FROM wallets"):
            aad = wallet.aad_for(row["client_id"], row["address"], row["derivation_index"], row["key_version"])
            try:
                phrase = vault.unseal(cfg.master_key, row["salt"], row["nonce"], row["ct"], aad).decode()
                if str(wallet.keypair_from(phrase, row["derivation_index"]).pubkey()) != row["address"]:
                    print(f"РАСХОЖДЕНИЕ wallet {row['id']}")
                    bad += 1
            except Exception as e:
                print(f"ОШИБКА wallet {row['id']}: {type(e).__name__}")
                bad += 1
    print(f"проверено, проблем: {bad}")
    return 1 if bad else 0

def backup(a) -> int:
    cfg = config.load()
    pw = getpass.getpass("Пароль для бэкапа: ")
    if len(pw) < 8:
        print("пароль короче 8 символов")
        return 1
    with db.connect(cfg.db_path) as conn:
        rows = conn.execute(
            """SELECT w.*, c.telegram_id FROM wallets w
               JOIN clients c ON c.id = w.client_id ORDER BY w.id""").fetchall()
        data = []
        for r in rows:
            aad = wallet.aad_for(r["client_id"], r["address"], r["derivation_index"], r["key_version"])
            phrase = vault.unseal(cfg.master_key, r["salt"], r["nonce"], r["ct"], aad).decode()
            data.append({"id": r["id"], "tg": r["telegram_id"],
                         "address": r["address"], "index": r["derivation_index"],
                         "phrase": phrase})
    Path(a.out).write_bytes(vault.seal_pass(pw, json.dumps(data).encode()))
    print(f"бэкап {a.out}, кошельков: {len(data)}")
    return 0

def restore(a) -> int:
    cfg = config.load()
    pw = getpass.getpass("Пароль от бэкапа: ")
    items = json.loads(vault.unseal_pass(pw, Path(a.src).read_bytes()))
    with db.connect(cfg.db_path) as conn:
        n = 0
        for it in items:
            cl = conn.execute("SELECT id FROM clients WHERE telegram_id = ?", (it["tg"],)).fetchone()
            if cl is None:
                conn.execute("INSERT INTO clients (email, telegram_id) VALUES (?,?)",
                             (f"tg{it['tg']}@local", it["tg"]))
                conn.commit()
                cl = conn.execute("SELECT id FROM clients WHERE telegram_id = ?", (it["tg"],)).fetchone()
            aad = wallet.aad_for(cl["id"], it["address"], it["index"], cfg.key_version)
            s = vault.seal(cfg.master_key, it["phrase"].encode(), aad)
            conn.execute("DELETE FROM wallets WHERE client_id = ? AND address = ?",
                         (cl["id"], it["address"]))
            conn.execute(
                """INSERT INTO wallets (client_id, label, address, derivation_index,
                                        key_version, salt, nonce, ct)
                   VALUES (?,?,?,?,?,?,?,?)""",
                (cl["id"], f"restore{it['address'][:4]}", it["address"], it["index"],
                 cfg.key_version, s["salt"], s["nonce"], s["ct"]))
            n += 1
        conn.commit()
    print(f"восстановлено: {n}")
    return 0

def rotate(a) -> int:
    old = base64.b64decode(os.environ["OLD_MASTER_KEY"])
    cfg = config.load()
    with db.connect(cfg.db_path) as conn:
        rows = conn.execute("SELECT * FROM wallets WHERE key_version = ?", (a.frm,)).fetchall()
        for row in rows:
            aad_old = wallet.aad_for(row["client_id"], row["address"], row["derivation_index"], a.frm)
            phrase = vault.unseal(old, row["salt"], row["nonce"], row["ct"], aad_old)
            aad_new = wallet.aad_for(row["client_id"], row["address"], row["derivation_index"], cfg.key_version)
            s = vault.seal(cfg.master_key, phrase, aad_new)
            conn.execute("UPDATE wallets SET salt=?, nonce=?, ct=?, key_version=? WHERE id=?",
                         (s["salt"], s["nonce"], s["ct"], cfg.key_version, row["id"]))
        conn.execute("UPDATE vault_keys SET retired_at=datetime('now') WHERE version=?", (a.frm,))
        conn.commit()
    print(f"перешифровано: {len(rows)}")
    return 0

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("init-db"); s.add_argument("--db-path", default="data/bot.db")
    s = sub.add_parser("key-new"); s.add_argument("--db-path", default="data/bot.db"); s.add_argument("--version", type=int, required=True)
    sub.add_parser("verify")
    s = sub.add_parser("backup"); s.add_argument("--out", default="backup.vb")
    s = sub.add_parser("restore"); s.add_argument("--src", required=True)
    s = sub.add_parser("rotate"); s.add_argument("--from", dest="frm", type=int, required=True)
    a = p.parse_args()
    fn = {"init-db": lambda x: (db.init(x.db_path), 0)[1], "key-new": key_new,
          "verify": verify, "backup": backup, "restore": restore, "rotate": rotate}[a.cmd]
    sys.exit(fn(a))