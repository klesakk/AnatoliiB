import sqlite3
from datetime import datetime, timezone
import wallet, vault

def preview(conn: sqlite3.Connection, phrase: str, index: int = 0, chain: str = "sol",
            version: str = "", client_id: int = 0) -> dict:
    if chain == "ton":
        version = version or wallet.ton_best_version(phrase, index)
        address = wallet.ton_address(phrase, index, version)
        path = wallet.TON_PATH
    else:
        address = str(wallet.keypair_from(phrase, index).pubkey())
        path = wallet.path_for(index)
    if client_id:
        dupe = conn.execute(
            "SELECT id FROM wallets WHERE address = ? AND chain = ? AND client_id = ?",
            (address, chain, client_id)).fetchone()
    else:
        dupe = conn.execute("SELECT id FROM wallets WHERE address = ? AND chain = ?",
                            (address, chain)).fetchone()
    return {
        "address": address,
        "index": index,
        "path": path,
        "already_imported": dupe is not None,
        "version": version or "v4r2",
    }

def confirm(conn: sqlite3.Connection, cfg, client_id: int, phrase: str,
            expected_address: str, label: str, index: int = 0, chain: str = "sol",
            version: str = "") -> int:
    if chain == "ton":
        version = version or wallet.ton_best_version(phrase, index)
        address = wallet.ton_address(phrase, index, version)
        phrase_norm = wallet.ton_normalize(phrase)
    else:
        address = str(wallet.keypair_from(phrase, index).pubkey())
        phrase_norm = wallet.normalize(phrase)
    if address != expected_address:
        raise ValueError(f"адрес не совпал: ожидался {expected_address}, получен {address}")

    aad = wallet.aad_for(client_id, address, index, cfg.key_version)
    sealed = vault.seal(cfg.master_key, phrase_norm.encode(), aad)

    cur = conn.execute(
        """INSERT INTO wallets
           (client_id, label, address, derivation_index, key_version, salt, nonce, ct,
            verified_at, chain, version)
           VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
        (client_id, label, address, index, cfg.key_version,
         sealed["salt"], sealed["nonce"], sealed["ct"],
         datetime.now(timezone.utc).isoformat(), chain, version),
    )
    conn.execute("INSERT INTO audit_log (client_id, action, detail) VALUES (?,?,?)",
                 (client_id, "wallet.import", address))
    conn.commit()
    return cur.lastrowid

def reveal_mnemonic(conn: sqlite3.Connection, cfg, wallet_id: int) -> str:
    row = conn.execute("SELECT * FROM wallets WHERE id = ?", (wallet_id,)).fetchone()
    if row is None:
        raise LookupError("кошелёк не найден")
    aad = wallet.aad_for(row["client_id"], row["address"], row["derivation_index"], row["key_version"])
    return vault.unseal(cfg.master_key, row["salt"], row["nonce"], row["ct"], aad).decode()

def list_for(conn: sqlite3.Connection, client_id: int) -> list:
    rows = conn.execute(
        "SELECT id, label, address, verified_at, chain FROM wallets WHERE client_id = ? ORDER BY id",
        (client_id,)).fetchall()
    return [dict(r) for r in rows]
