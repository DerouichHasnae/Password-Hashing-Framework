from src.algorithmes import algo_bcrypt, algo_scrypt, algo_argon2

ALGORITHMES = {
    "bcrypt": algo_bcrypt,
    "scrypt": algo_scrypt,
    "argon2id": algo_argon2,
}

def hasher(nom_algo: str, password: str) -> str:
    return ALGORITHMES[nom_algo].hash_password(password)

def verifier(nom_algo: str, password: str, hashed: str) -> bool:
    return ALGORITHMES[nom_algo].verify_password(password, hashed)