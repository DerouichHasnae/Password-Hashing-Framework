import time
from src.securite import ALGORITHMES, hasher, verifier


def charger_dictionnaire(chemin="data/dictionnaire.txt"):
    with open(chemin, "r", encoding="utf-8") as f:
        return [ligne.strip() for ligne in f if ligne.strip()]


def attaque_dictionnaire(nom_algo, mot_de_passe_cible, dictionnaire=None):

    if dictionnaire is None:
        dictionnaire = charger_dictionnaire()

    # Génération du hash cible de démonstration
    hash_cible = hasher(nom_algo, mot_de_passe_cible)

    # Validation avant la simulation
    if not verifier(nom_algo, mot_de_passe_cible, hash_cible):
        raise RuntimeError("Hash cible invalide")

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

    duree = time.perf_counter() - debut

    # Temps moyen par tentative
    temps_moyen = duree / tentatives if tentatives else 0

    return {
        "algorithme": nom_algo,
        "tentatives": tentatives,
        "taille_dictionnaire": len(dictionnaire),
        "trouve": trouve,
        "mot_trouve": mot_trouve,
        "temps_secondes": round(duree, 4),
        "temps_moyen_ms": round(temps_moyen * 1000, 3),
    }


def attaque_tous_les_algos(mot_de_passe_cible, dictionnaire=None):

    if dictionnaire is None:
        dictionnaire = charger_dictionnaire()

    return {
        nom: attaque_dictionnaire(nom, mot_de_passe_cible, dictionnaire)
        for nom in ALGORITHMES
    }


if __name__ == "__main__":
    resultats = attaque_tous_les_algos("azerty")

    for nom, r in resultats.items():
        statut = "TROUVÉ" if r["trouve"] else "NON TROUVÉ"

        print(f"\n{nom} : {statut}")
        print(f"  Tentatives : {r['tentatives']}")
        print(f"  Temps total : {r['temps_secondes']} s")
        print(f"  Temps par essai : {r['temps_moyen_ms']} ms")
