import base64, os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Config:
    db_path: str
    master_key: bytes
    key_version: int
    rpc_url: str

def load() -> Config:
    raw = os.environ.get("VAULT_MASTER_KEY", "").strip()
    if not raw:
        raise SystemExit("VAULT_MASTER_KEY не задан. Сгенерируй: python manage.py key-new")
    key = base64.b64decode(raw)
    if len(key) != 32:
        raise SystemExit("VAULT_MASTER_KEY должен быть 32 байта в base64")
    db_path = os.environ.get("DB_PATH", "data/bot.db")
    os.makedirs(os.path.dirname(db_path) or ".", exist_ok=True)
    return Config(
        db_path=db_path,
        master_key=key,
        key_version=int(os.environ.get("VAULT_KEY_VERSION", "1")),
        rpc_url=os.environ.get("RPC_URL", "https://api.mainnet-beta.solana.com"),
    )
