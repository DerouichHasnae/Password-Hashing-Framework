import time
import csv
import statistics
from pathlib import Path

from src.securite import ALGORITHMES, hasher, verifier

RESULTATS_DIR = Path("resultats")
RESULTATS_DIR.mkdir(exist_ok=True)
CSV_HASHAGE = RESULTATS_DIR / "benchmark_hashage.csv"
CSV_VERIFICATION = RESULTATS_DIR / "benchmark_verification.csv"


def mesurer_hashage(nom_algo: str, mot_de_passe: str, repetitions: int = 10):
    """Hash le mot de passe plusieurs fois et renvoie les temps + le dernier hash obtenu."""
    temps = []
    hash_final = None
    for _ in range(repetitions):
        debut = time.perf_counter()
        hash_final = hasher(nom_algo, mot_de_passe)
        fin = time.perf_counter()
        temps.append(fin - debut)
    return hash_final, temps


def mesurer_verification(nom_algo: str, mot_de_passe: str, hash_stocke: str, repetitions: int = 10):
    """Vérifie le mot de passe plusieurs fois et renvoie les temps mesurés."""
    temps = []
    for _ in range(repetitions):
        debut = time.perf_counter()
        verifier(nom_algo, mot_de_passe, hash_stocke)
        fin = time.perf_counter()
        temps.append(fin - debut)
    return temps


def ecrire_csv(chemin: Path, lignes: list):
    if not lignes:
        return
    with open(chemin, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=lignes[0].keys())
        writer.writeheader()
        writer.writerows(lignes)


def lancer_benchmark(mot_de_passe: str = "Test123!", repetitions: int = 10):
    resultats_hashage = []
    resultats_verification = []

    for nom_algo in ALGORITHMES:
        print(f"Benchmark de {nom_algo}...")

        hash_final, temps_hashage = mesurer_hashage(nom_algo, mot_de_passe, repetitions)
        for i, t in enumerate(temps_hashage, start=1):
            resultats_hashage.append({
                "algorithme": nom_algo,
                "essai": i,
                "temps_secondes": round(t, 6),
            })

        temps_verif = mesurer_verification(nom_algo, mot_de_passe, hash_final, repetitions)
        for i, t in enumerate(temps_verif, start=1):
            resultats_verification.append({
                "algorithme": nom_algo,
                "essai": i,
                "temps_secondes": round(t, 6),
            })

        print(f"  Hashage      : {statistics.mean(temps_hashage):.4f} s (moyenne / {repetitions} essais)")
        print(f"  Vérification : {statistics.mean(temps_verif):.4f} s (moyenne / {repetitions} essais)")

    ecrire_csv(CSV_HASHAGE, resultats_hashage)
    ecrire_csv(CSV_VERIFICATION, resultats_verification)

    print("\nRésultats enregistrés dans :")
    print(f"  - {CSV_HASHAGE}")
    print(f"  - {CSV_VERIFICATION}")


if __name__ == "__main__":
    lancer_benchmark()