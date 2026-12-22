import bcrypt


def hash_password(password: str, rounds: int = 12) -> str:
    # Conversion du mot de passe en octets
    password_bytes = password.encode("utf-8")

    # Vérification de la taille du mot de passe
    if len(password_bytes) > 72:
        raise ValueError("Le mot de passe dépasse 72 octets.")

    # Génération du salt avec un cost factor
    salt = bcrypt.gensalt(rounds=rounds)

    # Hashage du mot de passe
    hashed = bcrypt.hashpw(password_bytes, salt)

    # Conversion du résultat en texte
    return hashed.decode("utf-8")


def verify_password(password: str, stored: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), stored.encode("utf-8"))
    except ValueError:
        return False
