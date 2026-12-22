from argon2 import PasswordHasher
from argon2.low_level import Type
from argon2.exceptions import VerificationError, InvalidHashError


def hash_password(password: str, m=19456, t=2, p=1) -> str:
    # Configuration des paramètres
    ph = PasswordHasher(
        memory_cost=m,
        time_cost=t,
        parallelism=p,
        type=Type.ID
    )

    # Hashage avec génération automatique du salt
    return ph.hash(password)

def verify_password(password: str, stored: str) -> bool:
    ph = PasswordHasher()

    try:
        # Vérification du mot de passe
        return ph.verify(stored, password)

    except (VerificationError, InvalidHashError):
        # Mot de passe incorrect ou hash invalide
        return False
    
    