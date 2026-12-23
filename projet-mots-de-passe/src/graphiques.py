import csv
import statistics
from pathlib import Path
from collections import defaultdict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

RESULTATS_DIR = Path("resultats")

CSV_HASHAGE = RESULTATS_DIR / "benchmark_hashage.csv"
CSV_VERIFICATION = RESULTATS_DIR / "benchmark_verification.csv"
CSV_MEMOIRE = RESULTATS_DIR / "benchmark_memoire.csv"

# Palette rose
COULEURS = ["#F472B6", "#995574", "#9D174D"]

plt.rcParams.update(
    {
        "figure.facecolor": "#FFF5F8",
        "axes.facecolor": "#FFF5F8",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "font.size": 11,
    }
)


def lire_csv(chemin):
    donnees = defaultdict(list)

    with open(chemin, "r", encoding="utf-8") as f:
        for ligne in csv.DictReader(f):
            # Conversion en millisecondes
            donnees[ligne["algorithme"]].append(float(ligne["temps_secondes"]) * 1000)

    return donnees


def sauvegarder(fig, fichier):
    fig.tight_layout()
    fig.savefig(RESULTATS_DIR / fichier, dpi=200)
    plt.close(fig)
    print(f"Graphique enregistré : {fichier}")


def tracer_barres(algos, moyennes, erreurs, titre, unite, fichier):

    fig, ax = plt.subplots(figsize=(8, 5))

    barres = ax.bar(
        algos, moyennes, yerr=erreurs, capsize=5, color=COULEURS, width=0.55
    )

    ax.set_title(titre, fontweight="bold")
    ax.set_ylabel(unite)
    ax.set_ylim(0, max(m + e for m, e in zip(moyennes, erreurs)) * 1.25)
    ax.grid(axis="y", alpha=0.2)
    ax.set_axisbelow(True)

    for barre, valeur, erreur in zip(barres, moyennes, erreurs):
        ax.annotate(
            f"{valeur:.2f}",
            (barre.get_x() + barre.get_width() / 2, valeur + erreur),
            xytext=(0, 5),
            textcoords="offset points",
            ha="center",
            fontweight="bold",
        )

    sauvegarder(fig, fichier)


def tracer_temps(donnees, titre, fichier):
    algos = list(donnees.keys())

    moyennes = [statistics.mean(donnees[a]) for a in algos]

    erreurs = [statistics.stdev(donnees[a]) for a in algos]

    tracer_barres(algos, moyennes, erreurs, titre, "Temps (ms)", fichier)


def tracer_memoire():
    with open(CSV_MEMOIRE, "r", encoding="utf-8") as f:
        lignes = list(csv.DictReader(f))

    algos = [l["algorithme"] for l in lignes]

    moyennes = [float(l["pic_moyen_MiB"]) for l in lignes]

    erreurs = [float(l["ecart_type_MiB"]) for l in lignes]

    tracer_barres(
        algos,
        moyennes,
        erreurs,
        "Consommation mémoire supplémentaire",
        "Mémoire (MiB)",
        "graphique_memoire.png",
    )


def tracer_boxplot(hashage, verification):
    algos = list(hashage.keys())

    fig, axes = plt.subplots(1, 2, figsize=(11, 5))

    for ax, donnees, titre in [
        (axes[0], hashage, "Hashage"),
        (axes[1], verification, "Vérification"),
    ]:
        box = ax.boxplot(
            [donnees[a] for a in algos], tick_labels=algos, patch_artist=True
        )

        for boite, couleur in zip(box["boxes"], COULEURS):
            boite.set_facecolor(couleur)

        ax.set_title(titre)
        ax.set_ylabel("Temps (ms)")
        ax.grid(axis="y", alpha=0.2)

    fig.suptitle("Distribution des temps d'exécution", fontweight="bold")

    sauvegarder(fig, "graphique_boxplot.png")


def generer_graphiques():
    for fichier in [CSV_HASHAGE, CSV_VERIFICATION, CSV_MEMOIRE]:
        if not fichier.exists():
            raise FileNotFoundError(f"Fichier manquant : {fichier}")

    hashage = lire_csv(CSV_HASHAGE)
    verification = lire_csv(CSV_VERIFICATION)

    tracer_temps(hashage, "Temps moyen de hashage", "graphique_hashage.png")

    tracer_temps(
        verification, "Temps moyen de vérification", "graphique_verification.png"
    )

    tracer_memoire()
    tracer_boxplot(hashage, verification)

    print("\nTous les graphiques ont été générés.")


if __name__ == "__main__":
    generer_graphiques()
