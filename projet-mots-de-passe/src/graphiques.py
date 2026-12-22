import csv
from pathlib import Path
from collections import defaultdict

import matplotlib.pyplot as plt

RESULTATS_DIR = Path("resultats")
CSV_HASHAGE = RESULTATS_DIR / "benchmark_hashage.csv"
CSV_VERIFICATION = RESULTATS_DIR / "benchmark_verification.csv"


def lire_csv(chemin: Path) -> dict:
    donnees = defaultdict(list)
    with open(chemin, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for ligne in reader:
            donnees[ligne["algorithme"]].append(float(ligne["temps_secondes"]))
    return donnees


def moyenne(valeurs):
    return sum(valeurs) / len(valeurs)


def tracer_barres(donnees: dict, titre: str, fichier_sortie: Path, echelle_log: bool = False):
    algos = list(donnees.keys())
    moyennes = [moyenne(donnees[a]) for a in algos]

    plt.figure(figsize=(8, 5))
    barres = plt.bar(algos, moyennes, color=["#4C72B0", "#DD8452", "#55A868"])
    plt.ylabel("Temps moyen (secondes)")
    plt.title(titre)
    if echelle_log:
        plt.yscale("log")

    for barre, valeur in zip(barres, moyennes):
        plt.text(barre.get_x() + barre.get_width() / 2, barre.get_height(),
                  f"{valeur:.4f}s", ha="center", va="bottom")

    plt.tight_layout()
    plt.savefig(fichier_sortie, dpi=150)
    plt.close()
    print(f"Graphique enregistré : {fichier_sortie}")


def generer_graphiques():
    if not CSV_HASHAGE.exists() or not CSV_VERIFICATION.exists():
        print("Fichiers CSV introuvables. Lancez d'abord : python -m src.benchmark")
        return

    donnees_hashage = lire_csv(CSV_HASHAGE)
    donnees_verification = lire_csv(CSV_VERIFICATION)

    tracer_barres(
        donnees_hashage,
        "Temps moyen de hashage par algorithme",
        RESULTATS_DIR / "graphique_hashage.png",
        echelle_log=True,
    )
    tracer_barres(
        donnees_verification,
        "Temps moyen de vérification par algorithme",
        RESULTATS_DIR / "graphique_verification.png",
        echelle_log=True,
    )


if __name__ == "__main__":
    generer_graphiques()