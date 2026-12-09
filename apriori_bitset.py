"""
apriori_bitset.py
-----------------
Apriori OPTIMISÉ : représentation VERTICALE avec BITSETS (et cache des TID-sets).

Idée :
  Pour chaque item i, on stocke UN entier dont le bit t vaut 1 si la transaction t
  contient i. C'est le "TID-set" de i codé en bits.

  Exemple (5 transactions) : A est dans T1, T2, T3  ->  A = 0b00111

  Support d'un itemset = nombre de bits à 1 de l'ET logique (AND) de ses items :
      bitset(AC) = bitset(A) AND bitset(C)
      Freq(AC)   = popcount(bitset(AC))
  => PLUS AUCUN balayage de la base après la construction initiale.

Cache : pour un candidat (a1,...,a_{k-1}, x), on réutilise le bitset DÉJÀ calculé
du (k-1)-itemset (a1..a_{k-1}) et on fait UN seul AND avec le bitset de x.
Au lieu de recalculer tout depuis la base.

Exactitude : on garde EXACTEMENT la même génération de candidats (jointure + élagage)
que la version classique => mêmes candidats, mêmes itemsets fréquents. Seul le
calcul des supports change (et il est exact : ce n'est pas une heuristique).
"""
from apriori_classic import generate_candidates   # même fonction => mêmes candidats


def popcount(x):
    """Nombre de bits à 1 (= nombre de transactions)."""
    try:
        return x.bit_count()           # Python >= 3.10, très rapide
    except AttributeError:
        return bin(x).count("1")


def build_vertical(transactions):
    """Construit {item: bitset}. Un seul balayage de la base, une seule fois."""
    bitsets = {}
    for tid, t in enumerate(transactions):
        bit = 1 << tid                  # le bit numéro tid
        for item in t:
            bitsets[item] = bitsets.get(item, 0) | bit
    return bitsets


def apriori_bitset(transactions, minsup):
    n = len(transactions)
    min_count = minsup * n
    stats = {"candidates_per_level": [], "db_scans": 1}   # 1 seul balayage (construction)

    item_bits = build_vertical(transactions)
    frequents = {}

    # --- Niveau 1 ---------------------------------------------------------
    stats["candidates_per_level"].append(len(item_bits))
    # cache : {itemset(tuple): bitset} UNIQUEMENT pour les fréquents du niveau précédent
    cache = {}
    for item, bits in item_bits.items():
        cnt = popcount(bits)
        if cnt >= min_count:
            cache[(item,)] = bits
            frequents[(item,)] = cnt / n

    # --- Niveaux suivants -------------------------------------------------
    k = 2
    while cache:
        candidates = generate_candidates(set(cache), k)
        stats["candidates_per_level"].append(len(candidates))
        if not candidates:
            break
        new_cache = {}
        for c in candidates:
            # bitset du préfixe (k-1 items, déjà en cache) AND bitset du dernier item
            bits = cache[c[:-1]] & item_bits[c[-1]]
            cnt = popcount(bits)
            if cnt >= min_count:
                new_cache[c] = bits
                frequents[c] = cnt / n
        cache = new_cache                # on jette le niveau k-1 (économie mémoire)
        k += 1

    stats["total_candidates"] = sum(stats["candidates_per_level"])
    return frequents, stats
