"""
apriori_classic.py
------------------
Apriori CLASSIQUE (celui du cours) : représentation HORIZONTALE.

La base est une liste de transactions ; pour compter le support d'un candidat,
on PARCOURT TOUTE LA BASE. => 1 balayage complet de la base par niveau k.

Formules du cours :
    Sup(X) = Freq(X) / |D|          (proportion de transactions contenant X)
    X est fréquent  <=>  Sup(X) >= MinSup

Propriété clé (anti-monotonie) : si un itemset est infréquent, tous ses
sur-ensembles sont infréquents  => on peut les éliminer SANS les compter.
"""
from itertools import combinations


def read_transactions(path):
    """Lit le fichier : une transaction par ligne -> liste de frozenset."""
    with open(path) as f:
        return [frozenset(map(int, line.split())) for line in f if line.strip()]


def generate_candidates(prev_frequent, k):
    """
    Étape de CONSTRUCTION : à partir des (k-1)-itemsets fréquents, fabrique les k-itemsets candidats.
      a) JOINTURE : on fusionne deux (k-1)-itemsets qui partagent leurs (k-2) premiers items.
      b) ÉLAGAGE : on supprime le candidat si un de ses sous-ensembles de taille k-1
         n'est pas fréquent (anti-monotonie).
    prev_frequent : ensemble de tuples triés.
    """
    prev_sorted = sorted(prev_frequent)
    prev_set = set(prev_frequent)
    candidates = []
    for i in range(len(prev_sorted)):
        for j in range(i + 1, len(prev_sorted)):
            a, b = prev_sorted[i], prev_sorted[j]
            if a[:k - 2] != b[:k - 2]:   # préfixes différents -> inutile de continuer (liste triée)
                break
            cand = a + (b[-1],)           # a + dernier item de b (déjà trié car b[-1] > a[-1])
            # élagage : tous les sous-ensembles de taille k-1 doivent être fréquents
            if all(sub in prev_set for sub in combinations(cand, k - 1)):
                candidates.append(cand)
    return candidates


def apriori_classic(transactions, minsup):
    """
    Retourne (frequents, stats)
      frequents : dict {tuple_itemset: support (proportion)}
      stats     : dict avec nb de candidats évalués, nb de balayages de la base...
    """
    n = len(transactions)
    min_count = minsup * n                 # seuil en nombre absolu de transactions
    frequents = {}
    stats = {"candidates_per_level": [], "db_scans": 0}

    # --- Niveau 1 : on compte chaque item (1 balayage) --------------------
    counts = {}
    for t in transactions:
        for item in t:
            counts[(item,)] = counts.get((item,), 0) + 1
    stats["db_scans"] += 1
    stats["candidates_per_level"].append(len(counts))
    current = {c: cnt for c, cnt in counts.items() if cnt >= min_count}
    frequents.update({c: cnt / n for c, cnt in current.items()})

    # --- Niveaux suivants -------------------------------------------------
    k = 2
    while current:
        candidates = generate_candidates(set(current), k)
        stats["candidates_per_level"].append(len(candidates))
        if not candidates:
            break
        # Calcul des supports : on repasse sur TOUTES les transactions
        counts = dict.fromkeys(candidates, 0)
        cand_sets = [(c, frozenset(c)) for c in candidates]
        for t in transactions:
            for c, cs in cand_sets:
                if cs <= t:                # le candidat est-il inclus dans la transaction ?
                    counts[c] += 1
        stats["db_scans"] += 1
        current = {c: cnt for c, cnt in counts.items() if cnt >= min_count}
        frequents.update({c: cnt / n for c, cnt in current.items()})
        k += 1

    stats["total_candidates"] = sum(stats["candidates_per_level"])
    return frequents, stats
