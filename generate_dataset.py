"""
generate_dataset.py
-------------------
Génère une base de transactions SYNTHÉTIQUE pour tester Apriori.

Idée (inspirée du générateur IBM Quest, version simplifiée) :
  1. On crée quelques "motifs cachés" (ex: {12, 45, 87}) : des groupes d'items
     qui ont tendance à être achetés ENSEMBLE. Ce sont eux qui feront apparaître
     des itemsets fréquents de taille 2, 3, 4...
  2. Pour chaque transaction, on pioche un ou plusieurs motifs (avec "bruit"),
     puis on complète avec des items aléatoires (popularité de type Zipf :
     quelques items très populaires, beaucoup d'items rares, comme en vrai).

Sans motifs cachés, une base purement aléatoire n'aurait presque aucun
itemset fréquent de taille >= 3 : le test serait peu intéressant.

Format du fichier de sortie : une transaction par ligne, items séparés par des espaces.
Exemple :   3 17 42
            5 17
Utilisation :
    python generate_dataset.py --n_trans 5000 --n_items 100 --out data_small.txt
"""
import argparse
import random


def generate(n_trans, n_items, avg_len, n_patterns, avg_pat_len, seed):
    rng = random.Random(seed)  # graine fixée => résultats reproductibles
    items = list(range(n_items))

    # --- Popularité des items (loi de Zipf) -------------------------------
    # poids de l'item de rang r = 1 / (r+1)  -> l'item 0 est le plus populaire
    weights = [1.0 / (r + 1) for r in range(n_items)]

    # --- 1) Création des motifs cachés ------------------------------------
    patterns = []
    for _ in range(n_patterns):
        size = max(2, int(rng.gauss(avg_pat_len, 1)))
        size = min(size, n_items)
        pat = set(rng.choices(items, weights=weights, k=size * 2))  # on pioche large puis on coupe
        pat = set(list(pat)[:size])
        patterns.append(sorted(pat))
    # Chaque motif a une probabilité d'être choisi (certains très fréquents, d'autres rares)
    pat_weights = [rng.expovariate(1.0) for _ in patterns]

    # --- 2) Création des transactions -------------------------------------
    transactions = []
    for _ in range(n_trans):
        target_len = max(1, int(rng.gauss(avg_len, avg_len / 3)))
        t = set()
        # on insère des motifs jusqu'à approcher la longueur voulue
        while len(t) < target_len:
            if rng.random() < 0.6:  # 60% : on prend un motif caché
                pat = rng.choices(patterns, weights=pat_weights, k=1)[0]
                # "bruit" : chaque item du motif est oublié avec proba 10%
                t.update(i for i in pat if rng.random() > 0.10)
            else:                   # 40% : un item au hasard (selon popularité)
                t.add(rng.choices(items, weights=weights, k=1)[0])
        transactions.append(sorted(t))
    return transactions


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--n_trans", type=int, default=5000, help="nombre de transactions")
    p.add_argument("--n_items", type=int, default=100, help="nombre d'items distincts")
    p.add_argument("--avg_len", type=int, default=10, help="taille moyenne d'une transaction")
    p.add_argument("--n_patterns", type=int, default=30, help="nombre de motifs cachés")
    p.add_argument("--avg_pat_len", type=int, default=4, help="taille moyenne d'un motif")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--out", default="data_small.txt")
    a = p.parse_args()

    trans = generate(a.n_trans, a.n_items, a.avg_len, a.n_patterns, a.avg_pat_len, a.seed)
    with open(a.out, "w") as f:
        for t in trans:
            f.write(" ".join(map(str, t)) + "\n")
    print(f"{len(trans)} transactions, {a.n_items} items -> {a.out}")


if __name__ == "__main__":
    main()
