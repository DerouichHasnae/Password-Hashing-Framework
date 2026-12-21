import os, hashlib, hmac

def hash_password(password: str, n=2**14, r=8, p=1, dklen=32) -> str:
    salt = os.urandom(16)
    derived = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=n, r=r, p=p, dklen=dklen)
    return salt.hex() + ":" + derived.hex()

def verify_password(password: str, stored: str, n=2**14, r=8, p=1) -> bool:
    try:
        salt_hex, hash_hex = stored.split(":")
        salt, expected = bytes.fromhex(salt_hex), bytes.fromhex(hash_hex)
        derived = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=n, r=r, p=p, dklen=len(expected))
        return hmac.compare_digest(derived, expected)
    except Exception:
        return False