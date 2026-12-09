"""
benchmark.py
------------
Compare Apriori classique et Apriori bitsets sur le MÊME dataset, avec le MÊME minsup.

Mesures : temps, nb de candidats, nb d'itemsets fréquents, concordance exacte, mémoire de pointe.

Utilisation :
    python benchmark.py --data data_small.txt --minsup 0.05
"""
import argparse
import time
import tracemalloc

from apriori_classic import read_transactions, apriori_classic
from apriori_bitset import apriori_bitset


def run(func, transactions, minsup):
    """Exécute func 2 fois : une pour le TEMPS (sans tracemalloc, qui ralentit), une pour la MÉMOIRE."""
    t0 = time.perf_counter()
    result, stats = func(transactions, minsup)
    elapsed = time.perf_counter() - t0

    tracemalloc.start()
    func(transactions, minsup)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return result, stats, elapsed, peak / 1024 / 1024   # Mo


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", default="data_small.txt")
    p.add_argument("--minsup", type=float, default=0.05)
    a = p.parse_args()

    trans = read_transactions(a.data)
    print(f"Dataset : {len(trans)} transactions | minsup = {a.minsup}\n")

    res_c, st_c, t_c, m_c = run(apriori_classic, trans, a.minsup)
    res_b, st_b, t_b, m_b = run(apriori_bitset, trans, a.minsup)

    # Concordance EXACTE : mêmes itemsets ET mêmes supports
    same_sets = set(res_c) == set(res_b)
    same_supp = same_sets and all(abs(res_c[k] - res_b[k]) < 1e-12 for k in res_c)

    print(f"{'':28}{'Classique':>14}{'Bitsets':>14}")
    print(f"{'Temps (s)':28}{t_c:>14.3f}{t_b:>14.3f}")
    print(f"{'Candidats évalués':28}{st_c['total_candidates']:>14}{st_b['total_candidates']:>14}")
    print(f"{'Balayages de la base':28}{st_c['db_scans']:>14}{st_b['db_scans']:>14}")
    print(f"{'Itemsets fréquents':28}{len(res_c):>14}{len(res_b):>14}")
    print(f"{'Mémoire de pointe (Mo)':28}{m_c:>14.2f}{m_b:>14.2f}")
    print(f"\nAccélération : x{t_c / t_b:.1f}")
    print(f"Mêmes itemsets : {same_sets} | mêmes supports : {same_supp}")
    print(f"Candidats par niveau (classique) : {st_c['candidates_per_level']}")

    by_size = {}
    for k in res_c:
        by_size[len(k)] = by_size.get(len(k), 0) + 1
    print(f"Fréquents par taille : {dict(sorted(by_size.items()))}")


if __name__ == "__main__":
    main()
