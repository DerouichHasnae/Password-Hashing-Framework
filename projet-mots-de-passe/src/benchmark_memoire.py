import csv
import multiprocessing as mp
import statistics
import time
import psutil
from pathlib import Path

from src.securite import ALGORITHMES, hasher

CSV_MEMOIRE = Path("resultats/benchmark_memoire.csv")


def executer_hashage(algo, mot_de_passe, connexion):
    try:
        processus = psutil.Process()

        # Mémoire initiale avant le hashage
        memoire_initiale = processus.memory_info().rss
        connexion.send(memoire_initiale)

        # Attendre le démarrage de la surveillance
        connexion.recv()

        hasher(algo, mot_de_passe)

        connexion.send("OK")

        # Garder le processus actif jusqu'à la fin de la mesure
        connexion.recv()

    finally:
        connexion.close()


def mesurer_memoire(algo, mot_de_passe):
    contexte = mp.get_context("spawn")
    parent, enfant = contexte.Pipe()

    # Nouveau processus pour chaque essai
    processus = contexte.Process(
        target=executer_hashage, args=(algo, mot_de_passe, enfant)
    )

    processus.start()
    enfant.close()

    try:
        if not parent.poll(30):
            raise RuntimeError("Échec du démarrage du processus")

        memoire_initiale = parent.recv()
        pic = memoire_initiale

        surveillance = psutil.Process(processus.pid)

        # Autoriser le hashage
        parent.send("START")

        debut = time.monotonic()

        # Surveillance de la RAM
        while True:
            pic = max(pic, surveillance.memory_info().rss)

            if parent.poll():
                resultat = parent.recv()

                if resultat != "OK":
                    raise RuntimeError("Échec du hashage")

                break

            if not processus.is_alive():
                raise RuntimeError("Processus interrompu")

            if time.monotonic() - debut > 30:
                raise TimeoutError("Temps de mesure dépassé")

            time.sleep(0.001)

        parent.send("STOP")

        # Mémoire supplémentaire en MiB
        return max(0, pic - memoire_initiale) / (1024**2)

    finally:
        parent.close()
        processus.join(timeout=2)

        if processus.is_alive():
            processus.terminate()
            processus.join()


def lancer_benchmark_memoire(repetitions=10):
    resultats = []

    for algo in ALGORITHMES:
        print(f"\nBenchmark mémoire de {algo}...")

        mesures = [mesurer_memoire(algo, "Test123!") for _ in range(repetitions)]

        stats = {
            "algorithme": algo,
            "repetitions": repetitions,
            "pic_moyen_MiB": round(statistics.mean(mesures), 3),
            "pic_minimum_MiB": round(min(mesures), 3),
            "pic_maximum_MiB": round(max(mesures), 3),
            "pic_median_MiB": round(statistics.median(mesures), 3),
            "ecart_type_MiB": round(statistics.stdev(mesures), 3),
        }

        resultats.append(stats)

        print(f"  Pic moyen   : {stats['pic_moyen_MiB']} MiB")
        print(f"  Pic minimum : {stats['pic_minimum_MiB']} MiB")
        print(f"  Pic maximum : {stats['pic_maximum_MiB']} MiB")
        print(f"  Pic médian  : {stats['pic_median_MiB']} MiB")
        print(f"  Écart-type  : {stats['ecart_type_MiB']} MiB")

    CSV_MEMOIRE.parent.mkdir(exist_ok=True)

    with open(CSV_MEMOIRE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=resultats[0].keys())
        writer.writeheader()
        writer.writerows(resultats)

    print(f"\nRésultats enregistrés : {CSV_MEMOIRE}")


if __name__ == "__main__":
    lancer_benchmark_memoire()
