import os
import hashlib
import hmac


def hash_password(password: str, n=2**14, r=8, p=5, dklen=32) -> str:
    # Génération d'un salt aléatoire
    salt = os.urandom(16)

    # Dérivation sécurisée du mot de passe
    derived = hashlib.scrypt(
        password.encode("utf-8"), salt=salt, n=n, r=r, p=p, dklen=dklen
    )

    # Stockage des paramètres, du salt et du hash
    return f"scrypt:{n}:{r}:{p}:{salt.hex()}:{derived.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        parts = stored.split(":")

        # Nouveau format
        if len(parts) == 6 and parts[0] == "scrypt":
            _, n, r, p, salt_hex, hash_hex = parts
            n, r, p = int(n), int(r), int(p)

        # Compatibilité avec les anciens hashes
        elif len(parts) == 2:
            salt_hex, hash_hex = parts
            n, r, p = 2**14, 8, 1

        else:
            return False

        # Limitation des paramètres acceptés
        if (n, r, p) not in [(2**14, 8, 1), (2**14, 8, 5)]:
            return False

        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(hash_hex)

        if len(salt) != 16 or len(expected) != 32:
            return False

        derived = hashlib.scrypt(
            password.encode("utf-8"), salt=salt, n=n, r=r, p=p, dklen=len(expected)
        )

        # Comparaison sécurisée
        return hmac.compare_digest(derived, expected)

    except (ValueError, TypeError, AttributeError, OverflowError):
        return False
