import time
from src.securite import ALGORITHMES, hasher, verifier


def charger_dictionnaire(chemin: str = "data/dictionnaire.txt"):
    with open(chemin, "r", encoding="utf-8") as f:
        return [ligne.strip() for ligne in f if ligne.strip()]


def attaque_dictionnaire(nom_algo: str, mot_de_passe_cible: str, dictionnaire=None):
    """
    Génère un hash du mot de passe cible avec l'algorithme choisi,
    puis essaie chaque mot du dictionnaire jusqu'à trouver une
    correspondance.
    """
    if dictionnaire is None:
        dictionnaire = charger_dictionnaire()

    hash_cible = hasher(nom_algo, mot_de_passe_cible)

    tentatives = 0
    trouve = False
    mot_trouve = None

    debut = time.perf_counter()
    for candidat in dictionnaire:
        tentatives += 1
        if verifier(nom_algo, candidat, hash_cible):
            trouve = True
            mot_trouve = candidat
            break
    fin = time.perf_counter()

    return {
        "algorithme": nom_algo,
        "tentatives": tentatives,
        "taille_dictionnaire": len(dictionnaire),
        "trouve": trouve,
        "mot_trouve": mot_trouve,
        "temps_secondes": round(fin - debut, 4),
    }


def attaque_tous_les_algos(mot_de_passe_cible: str, dictionnaire=None):
    """Lance l'attaque pour bcrypt, scrypt et argon2id, pour comparer."""
    if dictionnaire is None:
        dictionnaire = charger_dictionnaire()
    return {
        nom: attaque_dictionnaire(nom, mot_de_passe_cible, dictionnaire)
        for nom in ALGORITHMES
    }


if __name__ == "__main__":
    # Test rapide : python -m src.attaque (depuis la racine du projet)
    resultats = attaque_tous_les_algos("azerty")
    for nom, r in resultats.items():
        statut = "TROUVÉ" if r["trouve"] else "NON TROUVÉ"
        print(f"{nom:10s} : {statut} ({r['tentatives']} tentatives, {r['temps_secondes']} s)")