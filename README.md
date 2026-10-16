# Quantum Algorithms Lab

Implémentation, tests et analyse comparative de quatre algorithmes quantiques
fondamentaux avec [Qiskit](https://www.ibm.com/quantum/qiskit), réalisés dans
le cadre de mes études en sciences de l'information quantique.

## Algorithmes implémentés

| Algorithme | Fichier | Problème résolu | Avantage quantique |
|---|---|---|---|
| **Deutsch-Jozsa** | `src/algorithms/deutsch_jozsa.py` | Déterminer si une fonction booléenne est constante ou équilibrée | Exponentiel (1 requête vs `2^(n-1)+1`) |
| **Grover** | `src/algorithms/grover.py` | Recherche dans une base non structurée | Quadratique (`O(√N)` vs `O(N)`) |
| **QAOA** | `src/algorithms/qaoa_maxcut.py` | MaxCut (optimisation combinatoire, NP-difficile) | Heuristique, approximation |
| **VQE** | `src/algorithms/vqe.py` | Énergie de l'état fondamental d'un Hamiltonien | Simulation de systèmes quantiques |

Chaque algorithme est accompagné d'une comparaison avec sa solution exacte ou
classique afin de vérifier concrètement sa correction et sa performance.

## Structure du dépôt

```
quantum-algorithms-lab/
├── src/
│   ├── algorithms/       # Implémentation de chaque algorithme
│   └── utils/            # Visualisation des résultats
├── tests/                 # Suite de tests unitaires (pytest)
├── benchmarks/             # Résultats et figures générés
├── docs/                  # Notes théoriques
├── run_benchmarks.py       # Script principal : exécute tout et génère les figures
└── requirements.txt
```

## Installation

```bash
git clone <url-du-depot>
cd quantum-algorithms-lab
python -m venv venv
source venv/bin/activate  # Windows : venv\Scripts\activate
pip install -r requirements.txt
```

## Utilisation

Exécuter un algorithme individuellement :

```bash
python -m src.algorithms.deutsch_jozsa
python -m src.algorithms.grover
python -m src.algorithms.qaoa_maxcut
python -m src.algorithms.vqe
```

Exécuter l'ensemble des benchmarks et générer les figures :

```bash
python run_benchmarks.py
```

Lancer la suite de tests :

```bash
pytest tests/ -v
```

## Résultats obtenus

- **Deutsch-Jozsa** : distinction parfaite entre fonctions constantes et
  équilibrées en une seule évaluation, sur `n = 4` qubits.
- **Grover** : retrouve l'état marqué avec une probabilité de succès
  d'environ 96 % sur un espace de recherche de 16 éléments, en seulement 3
  itérations (contre 8 en moyenne classiquement).
- **QAOA** : atteint 100 % de la valeur de coupe optimale (validée par force
  brute) sur un graphe test à 5 sommets, avec `p = 2` couches.
- **VQE** : converge vers l'énergie exacte de l'état fondamental avec une
  erreur inférieure à 0.03 (unités arbitraires), en ~120 itérations de
  l'optimiseur COBYLA.

Les graphiques détaillés sont générés dans `benchmarks/figures/` après
exécution de `run_benchmarks.py`.

## Stack technique

- **[Qiskit](https://www.ibm.com/quantum/qiskit)** — construction et
  transpilation des circuits quantiques
- **Qiskit Aer** — simulation haute performance
- **SciPy** (`COBYLA`) — optimisation classique pour les algorithmes
  variationnels (QAOA, VQE)
- **NetworkX** — représentation de graphes pour MaxCut
- **Matplotlib** — visualisation
- **pytest** — tests unitaires, intégrés à une pipeline CI GitHub Actions

## Notes théoriques

Voir [`docs/theorie.md`](docs/theorie.md) pour un résumé des principes
mathématiques derrière chaque algorithme, avec références.

## Licence

Ce projet est distribué sous licence MIT — voir [`LICENSE`](LICENSE).
