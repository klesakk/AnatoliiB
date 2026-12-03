import hashlib, hmac, struct
from mnemonic import Mnemonic
from solders.keypair import Keypair

_MN = Mnemonic("english")

def normalize(phrase: str) -> str:
    return " ".join(phrase.strip().lower().split())

def validate(phrase: str) -> None:
    if not _MN.check(phrase):
        raise ValueError("невалидная BIP39 фраза: слова или контрольная сумма")

def path_for(index: int) -> str:
    return f"m/44'/501'/{index}'/0'"

def _slip10(seed: bytes, path: str) -> bytes:
    i = hmac.new(b"ed25519 seed", seed, hashlib.sha512).digest()
    key, chain = i[:32], i[32:]
    for part in path.split("/")[1:]:
        n = int(part.rstrip("'")) | 0x80000000
        i = hmac.new(chain, b"\x00" + key + struct.pack(">I", n), hashlib.sha512).digest()
        key, chain = i[:32], i[32:]
    return key

def keypair_from(phrase: str, index: int = 0, bip39_pass: str = "") -> Keypair:
    phrase = normalize(phrase)
    validate(phrase)
    seed = Mnemonic.to_seed(phrase, bip39_pass)
    return Keypair.from_seed(_slip10(seed, path_for(index)))

def aad_for(client_id: int, address: str, index: int, key_version: int) -> bytes:
    return f"{client_id}|{address}|{index}|{key_version}".encode()

def fingerprint(key: bytes) -> str:
    return hashlib.sha256(key).hexdigest()[:16]

TON_PATH = "m/44'/607'/0'"

def ton_normalize(phrase: str) -> str:
    return " ".join(phrase.strip().lower().split())

def ton_validate(phrase: str) -> list:
    from tonsdk.crypto._utils import is_basic_seed
    from tonsdk.crypto._mnemonic import mnemonic_to_entropy
    from tonsdk.crypto.bip39 import english as _wl
    w = ton_normalize(phrase).split()
    if len(w) not in (12, 24):
        raise ValueError("невалидная TON фраза: нужно 12 или 24 слова из словаря TON")
    words_ok = all(x in _wl for x in w)
    if not words_ok:
        raise ValueError("невалидная TON фраза: есть слова не из словаря")
    if len(w) == 24:
        try:
            ok = is_basic_seed(mnemonic_to_entropy(w))
        except Exception:
            ok = False
        if not ok:
            raise ValueError("невалидная TON фраза: сбита контрольная сумма")
    return w

def ton_wallet(phrase: str, index: int = 0):
    from tonsdk.contract.wallet import WalletV4ContractR2, mnemonic_to_wallet_key
    w = ton_validate(phrase)
    pub, sec = mnemonic_to_wallet_key(w)
    return WalletV4ContractR2(public_key=pub, private_key=sec, wc=0)

def ton_v5_address(phrase: str) -> str:
    from pytoniq_core import begin_cell
    from pytoniq import Address as PAddress
    from pytoniq.contract.wallets.wallet_v5 import (
        WalletV5R1, WalletV5WalletID, WALLET_V5_R1_CODE)
    from tonsdk.contract.wallet import mnemonic_to_wallet_key
    pub, _ = mnemonic_to_wallet_key(ton_validate(phrase))
    wid = WalletV5WalletID(workchain=0, subwallet_number=0,
                           network_global_id=-239).pack()
    data = WalletV5R1.create_data_cell(public_key=pub, wc=0, wallet_id=wid)
    si = (begin_cell().store_uint(0, 2).store_uint(1, 1).store_ref(WALLET_V5_R1_CODE)
          .store_uint(1, 1).store_ref(data).store_uint(0, 1).end_cell())
    return PAddress((0, si.hash)).to_str(True, True, True)


TK_CODE_HEX = ("b5ee9c7241021401000281000114ff00f4a413f4bcf2c80b01020120020d020148030402dcd020d749c120915b8f6320d70b1f2082106578746ebd21821073696e74bdb0925f03e082106578746eba8eb48020d72101d074d721fa4030fa44f828fa443058bd915be0ed44d0810141d721f4058307f40e6fa1319130e18040d721707fdb3ce03120d749810280b99130e070e2100f020120050c020120060902016e07080019adce76a2684020eb90eb85ffc00019af1df6a2684010eb90eb858fc00201480a0b0017b325fb51341c75c875c2c7e00011b262fb513435c280200019be5f0f6a2684080a0eb90fa02c0102f20e011e20d70b1f82107369676ebaf2e08a7f0f01e68ef0eda2edfb218308d722028308d723208020d721d31fd31fd31fed44d0d200d31f20d31fd3ffd70a000af90140ccf9109a28945f0adb31e1f2c087df02b35007b0f2d0845125baf2e0855036baf2e086f823bbf2d0882292f800de01a47fc8ca00cb1f01cf16c9ed542092f80fde70db3cd81003f6eda2edfb02f404216e926c218e4c0221d73930709421c700b38e2d01d72820761e436c20d749c008f2e09320d74ac002f2e09320d71d06c712c2005230b0f2d089d74cd7393001a4e86c128407bbf2e093d74ac000f2e093ed55e2d20001c000915be0ebd72c08142091709601d72c081c12e25210b1e30f20d74a111213009601fa4001fa44f828fa443058baf2e091ed44d0810141d718f405049d7fc8ca0040048307f453f2e08b8e14038307f45bf2e08c22d70a00216e01b3b0f2d090e2c85003cf1612f400c9ed54007230d72c08248e2d21f2e092d200ed44d0d2005113baf2d08f54503091319c01810140d721d70a00f2e08ee2c8ca0058cf16c9ed5493f2c08de20010935bdb31e1d74cd0b4d6c35e")
TK_WID = 0x7FFFFF11
TK_PATH = (44, 607, 0)


def _tk_seed(phrase: str) -> bytes:
    return hashlib.pbkdf2_hmac("sha512", ton_normalize(phrase).encode(), b"mnemonic", 2048)


def _tk_key(phrase: str) -> bytes:
    I = hmac.new(b"ed25519 seed", _tk_seed(phrase), hashlib.sha512).digest()
    k, c = I[:32], I[32:]
    for idx in TK_PATH:
        d = hmac.new(c, b"\x00" + k + struct.pack(">I", idx | 0x80000000), hashlib.sha512).digest()
        k, c = d[:32], d[32:]
    return k


def ton_tk_keypair(phrase: str):
    from nacl.signing import SigningKey
    seed = _tk_key(phrase)
    pub = bytes(SigningKey(seed).verify_key)
    return pub, seed + pub


def ton_tk_cells(phrase: str):
    from pytoniq_core import begin_cell, Cell as PCell
    from pytoniq_core.tlb.custom.wallet import WalletV5R1Data
    pub, _ = ton_tk_keypair(phrase)
    code = PCell.one_from_boc(bytes.fromhex(TK_CODE_HEX))
    data = WalletV5R1Data(is_signature_allowed=True, seqno=0, wallet_id=TK_WID,
                          public_key=pub).serialize()
    si = (begin_cell().store_uint(0, 2).store_uint(1, 1).store_ref(code)
          .store_uint(1, 1).store_ref(data).store_uint(0, 1).end_cell())
    return code, data, si


def ton_tk_v5_address(phrase: str) -> str:
    from pytoniq import Address as PAddress
    _, _, si = ton_tk_cells(phrase)
    return PAddress((0, si.hash)).to_str(True, True, True)


def ton_address(phrase: str, index: int = 0, version: str = "v4r2") -> str:
    if version == "v5tk":
        return ton_tk_v5_address(phrase)
    if version == "v5":
        return ton_v5_address(phrase)
    return ton_wallet(phrase, index).address.to_string(True, True, True)


def ton_best_version(phrase: str, index: int = 0) -> str:
    import services.ton as ton
    fallback = ""
    for v in ("v5tk", "v5", "v4r2"):
        try:
            a = ton_address(phrase, index, v)
            d = ton._get("/v2/accounts/%s" % ton.raw(a)) or {}
            st = d.get("status")
            bal = int(d.get("balance") or 0)
        except Exception:
            continue
        if st == "active" or bal > 0:
            return v
        if not fallback:
            fallback = v
    return fallback or "v5tk"
