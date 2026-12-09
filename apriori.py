
from itertools import combinations
from math import ceil


def generate_candidates(previous_frequents, k):
    """
    Génère les candidats de taille k
    et applique l'élagage Apriori.
    """

    candidates = set()
    previous_set = set(previous_frequents)

    for i in range(len(previous_frequents)):
        for j in range(i + 1, len(previous_frequents)):

            first = previous_frequents[i]
            second = previous_frequents[j]

            # Les deux itemsets doivent avoir
            # les mêmes k-2 premiers éléments.
            if first[:k - 2] != second[:k - 2]:
                continue

            candidate = first + (second[-1],)

            # Vérifier tous les sous-ensembles
            # de taille k-1.
            valid = True

            for subset in combinations(candidate, k - 1):
                if subset not in previous_set:
                    valid = False
                    break

            if valid:
                candidates.add(candidate)

    return sorted(candidates)


def apriori(transactions, min_support):
    """
    Retourne tous les itemsets fréquents
    et leurs nombres d'occurrences.
    """

    transactions = [
        set(transaction) for transaction in transactions
    ]

    if not transactions:
        raise ValueError("La base ne doit pas être vide.")

    if not 0 < min_support <= 1:
        raise ValueError("MinSup doit être dans ]0, 1].")

    n = len(transactions)
    min_count = ceil(min_support * n)

    # Étape 1 : candidats de taille 1.
    all_items = sorted({
        item
        for transaction in transactions
        for item in transaction
    })

    candidates = [(item,) for item in all_items]

    # Stockage des résultats par niveau.
    frequent_levels = {}
    support_counts = {}

    k = 1

    while candidates:
        current_frequents = []

        # Étape 2 : compter le support.
        for candidate in candidates:
            count = sum(
                set(candidate).issubset(transaction)
                for transaction in transactions
            )

            support_counts[candidate] = count

            # Étape 3 : conserver les fréquents.
            if count >= min_count:
                current_frequents.append(candidate)

        frequent_levels[k] = current_frequents

        print(f"\nNiveau L{k}")

        for itemset in current_frequents:
            count = support_counts[itemset]
            support = count / n

            print(
                f"{itemset} : "
                f"{count}/{n} = {support:.2f}"
            )

        # Arrêter si aucun itemset n'est fréquent.
        if not current_frequents:
            break

        # Étape 4 : préparer le niveau suivant.
        previous_frequents = current_frequents
        k += 1

        candidates = generate_candidates(
            previous_frequents, k
        )

    return frequent_levels, support_counts


if __name__ == "__main__":

    transactions = [
        ["A", "C", "E"],
        ["A", "B", "C"],
        ["A", "D", "E"],
        ["B", "C", "E"],
        ["B", "C"],
    ]

    levels, counts = apriori(
        transactions,
        min_support=0.4
    )
