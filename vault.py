import os
from argon2.low_level import hash_secret_raw, Type
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

INFO = b"venice-trade-vault-v1"

def _subkey(master: bytes, salt: bytes, aad: bytes) -> bytes:
    return HKDF(algorithm=hashes.SHA256(), length=32, salt=salt, info=INFO + aad).derive(master)

def seal(master: bytes, plaintext: bytes, aad: bytes) -> dict:
    salt, nonce = os.urandom(16), os.urandom(12)
    ct = AESGCM(_subkey(master, salt, aad)).encrypt(nonce, plaintext, aad)
    return {"salt": salt, "nonce": nonce, "ct": ct}

def unseal(master: bytes, salt: bytes, nonce: bytes, ct: bytes, aad: bytes) -> bytes:
    return AESGCM(_subkey(master, salt, aad)).decrypt(nonce, ct, aad)

def _pass_key(passphrase: str, salt: bytes) -> bytes:
    return hash_secret_raw(passphrase.encode(), salt, time_cost=3, memory_cost=262144,
                           parallelism=2, hash_len=32, type=Type.ID)

def seal_pass(passphrase: str, data: bytes) -> bytes:
    salt, nonce = os.urandom(16), os.urandom(12)
    ct = AESGCM(_pass_key(passphrase, salt)).encrypt(nonce, data, None)
    return b"VB1" + salt + nonce + ct

def unseal_pass(passphrase: str, blob: bytes) -> bytes:
    if blob[:3] != b"VB1":
        raise ValueError("не бэкап-файл")
    salt, nonce, ct = blob[3:19], blob[19:31], blob[31:]
    return AESGCM(_pass_key(passphrase, salt)).decrypt(nonce, ct, None)