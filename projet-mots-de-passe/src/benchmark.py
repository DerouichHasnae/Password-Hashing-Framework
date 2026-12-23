import time
import csv
import statistics
from pathlib import Path

from src.securite import ALGORITHMES, hasher, verifier

RESULTATS_DIR = Path("resultats")
RESULTATS_DIR.mkdir(exist_ok=True)

CSV_HASHAGE = RESULTATS_DIR / "benchmark_hashage.csv"
CSV_VERIFICATION = RESULTATS_DIR / "benchmark_verification.csv"
CSV_RESUME = RESULTATS_DIR / "benchmark_resume.csv"


def mesurer_hashage(nom_algo, mot_de_passe, repetitions=30):
    temps = []
    hash_final = None

    # Préchauffage
    for _ in range(3):
        hasher(nom_algo, mot_de_passe)

    # Mesure du temps de hashage
    for _ in range(repetitions):
        debut = time.perf_counter()
        hash_final = hasher(nom_algo, mot_de_passe)
        temps.append(time.perf_counter() - debut)

    return hash_final, temps


def mesurer_verification(nom_algo, mot_de_passe, hash_stocke, repetitions=30):
    temps = []

    # Préchauffage et validation
    for _ in range(3):
        if not verifier(nom_algo, mot_de_passe, hash_stocke):
            raise RuntimeError(f"Échec de vérification : {nom_algo}")

    # Mesure du temps de vérification
    for _ in range(repetitions):
        debut = time.perf_counter()
        valide = verifier(nom_algo, mot_de_passe, hash_stocke)
        duree = time.perf_counter() - debut

        if not valide:
            raise RuntimeError(f"Échec de vérification : {nom_algo}")

        temps.append(duree)

    return temps


def calculer_statistiques(nom_algo, operation, temps, hash_final):
    # Conversion des secondes en millisecondes
    ms = [t * 1000 for t in temps]

    return {
        "algorithme": nom_algo,
        "operation": operation,
        "repetitions": len(ms),
        "moyenne_ms": round(statistics.mean(ms), 3),
        "minimum_ms": round(min(ms), 3),
        "maximum_ms": round(max(ms), 3),
        "mediane_ms": round(statistics.median(ms), 3),
        "ecart_type_ms": round(statistics.stdev(ms), 3),
        "taille_hash_caracteres": len(hash_final),
    }


def ecrire_csv(chemin, lignes):
    if not lignes:
        return

    with open(chemin, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=lignes[0].keys())
        writer.writeheader()
        writer.writerows(lignes)


def lancer_benchmark(mot_de_passe="Test123!", repetitions=30):
    if repetitions < 2:
        raise ValueError("Deux répétitions minimum sont nécessaires.")

    resultats_hashage = []
    resultats_verification = []
    resume = []

    for nom_algo in ALGORITHMES:
        print(f"\nBenchmark de {nom_algo}...")

        hash_final, temps_hashage = mesurer_hashage(nom_algo, mot_de_passe, repetitions)

        temps_verif = mesurer_verification(
            nom_algo, mot_de_passe, hash_final, repetitions
        )

        # Vérification d'un mot de passe incorrect
        if verifier(nom_algo, mot_de_passe + "X", hash_final):
            raise RuntimeError(f"Mot de passe incorrect accepté : {nom_algo}")

        for i, t in enumerate(temps_hashage, start=1):
            resultats_hashage.append(
                {
                    "algorithme": nom_algo,
                    "essai": i,
                    "temps_secondes": round(t, 6),
                }
            )

        for i, t in enumerate(temps_verif, start=1):
            resultats_verification.append(
                {
                    "algorithme": nom_algo,
                    "essai": i,
                    "temps_secondes": round(t, 6),
                }
            )

        # Calcul des statistiques
        for operation, temps in [
            ("Hashage", temps_hashage),
            ("Verification", temps_verif),
        ]:
            stats = calculer_statistiques(nom_algo, operation, temps, hash_final)
            resume.append(stats)

            print(f"  {operation} :")
            print(f"    Moyenne    : {stats['moyenne_ms']} ms")
            print(f"    Minimum    : {stats['minimum_ms']} ms")
            print(f"    Maximum    : {stats['maximum_ms']} ms")
            print(f"    Médiane    : {stats['mediane_ms']} ms")
            print(f"    Écart-type : {stats['ecart_type_ms']} ms")

        print("  Validation : OK")

    # Export des résultats
    ecrire_csv(CSV_HASHAGE, resultats_hashage)
    ecrire_csv(CSV_VERIFICATION, resultats_verification)
    ecrire_csv(CSV_RESUME, resume)

    print("\nRésultats enregistrés dans :")
    print(f"  - {CSV_HASHAGE}")
    print(f"  - {CSV_VERIFICATION}")
    print(f"  - {CSV_RESUME}")


if __name__ == "__main__":
    lancer_benchmark()
