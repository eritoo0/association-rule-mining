# Association Rule Mining

A Python project implementing and comparing classical Apriori and Bitset-based Apriori algorithms for frequent itemset mining.

## Project Overview

This project explores performance optimization techniques for association rule mining, focusing on:

- Classical Apriori algorithm.
- Bitset-based Apriori algorithm.
- Performance and memory comparison.
- Validation of frequent itemsets and support values.

## Project Structure

```text
association-rule-mining/
├── apriori.py
├── apriori_classic.py
├── apriori_bitset.py
├── benchmark.py
├── generate_dataset.py
└── datasets/
    ├── data_small.txt
    ├── data_big.txt
    └── dataset_synthetique_200k.spmf.txt
```

## Algorithms

### Classical Apriori

Uses the Apriori principle to generate candidate itemsets and identify frequent itemsets by scanning the transaction database.

### Bitset-based Apriori

Uses bitwise operations on binary transaction representations to accelerate support counting.

## Installation

Requirements: Python 3 and the dependencies listed in `requirements.txt`.

```bash
pip install -r requirements.txt
```

## Run the Benchmark

```bash
python benchmark.py --data datasets/data_small.txt --minsup 0.05
```

The benchmark compares:

- Execution time.
- Number of evaluated candidates.
- Number of database scans.
- Number of frequent itemsets.
- Peak memory consumption.
- Equality of frequent itemsets and support values.

## Example Results

Dataset: 5,000 transactions  
Minimum support: 0.05

| Metric | Classical | Bitset |
|---|---:|---:|
| Execution time | 2.071 s | 0.044 s |
| Candidates evaluated | 5,095 | 5,095 |
| Database scans | 9 | 1 |
| Frequent itemsets | 4,411 | 4,411 |
| Peak memory | 2.13 MB | 2.18 MB |

**Observed speedup: 46.6×**

Both implementations produced identical frequent itemsets and support values in this experiment.

Results depend on the dataset and execution environment.

## Technologies

- Python
- NumPy
- Pandas
- Bitwise operations
- Data Mining

## Project Scope

This repository currently focuses on Apriori implementations and their performance evaluation. Genetic algorithm implementations are being developed separately and are not included in this version.
