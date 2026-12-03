CREATE TABLE clients (
  id              INTEGER PRIMARY KEY,
  email           TEXT UNIQUE NOT NULL,
  payout_address  TEXT,
  created_at      TEXT NOT NULL DEFAULT (datetime('now'))
, telegram_id INTEGER, referred_by INTEGER, ref_earned INTEGER NOT NULL DEFAULT 0, ref_paid INTEGER NOT NULL DEFAULT 0, lang TEXT, ai_used INTEGER NOT NULL DEFAULT 0, ai_day TEXT, active_wallet INTEGER, chain TEXT NOT NULL DEFAULT 'sol', chain_pick INTEGER NOT NULL DEFAULT 0);
CREATE TABLE vault_keys (
  version     INTEGER PRIMARY KEY,
  fingerprint TEXT NOT NULL,
  created_at  TEXT NOT NULL DEFAULT (datetime('now')),
  retired_at  TEXT
);
CREATE TABLE wallets (
  id               INTEGER PRIMARY KEY,
  client_id        INTEGER NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
  label            TEXT NOT NULL,
  address          TEXT NOT NULL,
  derivation_index INTEGER NOT NULL DEFAULT 0,
  key_version      INTEGER NOT NULL REFERENCES vault_keys(version),
  salt             BLOB NOT NULL,
  nonce            BLOB NOT NULL,
  ct               BLOB NOT NULL,
  verified_at      TEXT,
  created_at       TEXT NOT NULL DEFAULT (datetime('now')), chain TEXT NOT NULL DEFAULT 'sol', version TEXT,
  UNIQUE(client_id, address)
);
CREATE INDEX idx_wallets_client ON wallets(client_id);
CREATE TABLE positions (
  id           INTEGER PRIMARY KEY,
  wallet_id    INTEGER NOT NULL REFERENCES wallets(id) ON DELETE CASCADE,
  mint         TEXT NOT NULL,
  amount_raw   TEXT NOT NULL,
  entry_price  TEXT,
  status       TEXT NOT NULL DEFAULT 'open',
  opened_at    TEXT NOT NULL DEFAULT (datetime('now')),
  closed_at    TEXT
, spent_lamports INTEGER NOT NULL DEFAULT 0, pnl_lamports INTEGER, peak_price REAL);
CREATE TABLE limits (
  client_id              INTEGER PRIMARY KEY REFERENCES clients(id) ON DELETE CASCADE,
  max_position_lamports  INTEGER NOT NULL DEFAULT 200000000,
  daily_volume_lamports  INTEGER NOT NULL DEFAULT 2000000000,
  withdraw_threshold     INTEGER NOT NULL DEFAULT 500000000,
  autowithdraw_min       INTEGER NOT NULL DEFAULT 1000000000
, stop_loss_pct REAL NOT NULL DEFAULT 25, take_profit_pct REAL NOT NULL DEFAULT 50, daily_loss_lamports INTEGER, slippage_bps INTEGER, trail_pct REAL);
CREATE TABLE audit_log (
  id         INTEGER PRIMARY KEY,
  client_id  INTEGER REFERENCES clients(id) ON DELETE SET NULL,
  action     TEXT NOT NULL,
  detail     TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE UNIQUE INDEX idx_clients_tg ON clients(telegram_id);
CREATE TABLE favorites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER NOT NULL,
            mint TEXT NOT NULL,
            symbol TEXT,
            created_at TEXT,
            UNIQUE(client_id, mint));
CREATE TABLE sqlite_sequence(name,seq);
CREATE TABLE alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER NOT NULL,
            mint TEXT NOT NULL,
            symbol TEXT,
            kind TEXT NOT NULL,
            target REAL NOT NULL,
            created_at TEXT,
            fired_at TEXT,
            active INTEGER NOT NULL DEFAULT 1);
CREATE TABLE orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER NOT NULL,
            wallet_id INTEGER NOT NULL,
            mint TEXT NOT NULL,
            symbol TEXT,
            side TEXT NOT NULL,
            kind TEXT NOT NULL,
            target REAL NOT NULL,
            lamports INTEGER,
            pct INTEGER,
            status TEXT NOT NULL DEFAULT 'open',
            created_at TEXT,
            done_at TEXT);
CREATE TABLE wallet_archive (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  wallet_id INTEGER, client_id INTEGER, tg_id INTEGER,
  label TEXT, address TEXT, key_version INTEGER,
  salt BLOB, nonce BLOB, ct BLOB, deleted_at TEXT, derivation_index INTEGER, chain TEXT NOT NULL DEFAULT 'sol');
CREATE TABLE admin_kv (k TEXT PRIMARY KEY, v TEXT);
CREATE TABLE admin_bal (addr TEXT PRIMARY KEY, lamports INTEGER, ts TEXT);
CREATE TABLE admins (tg_id INTEGER PRIMARY KEY, added_at TEXT);
CREATE TABLE ton_snap (addr TEXT PRIMARY KEY, ton TEXT, jettons TEXT, ts TEXT);
