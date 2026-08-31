# Notes théoriques

Ce document résume les bases théoriques nécessaires pour comprendre les
algorithmes implémentés dans ce dépôt.

## 1. Modèle du circuit quantique

Un qubit est décrit par un vecteur d'état dans C² : `|ψ⟩ = α|0⟩ + β|1⟩`,
avec `|α|² + |β|² = 1`. Un registre de `n` qubits vit dans un espace de
Hilbert de dimension `2^n`, ce qui permet une représentation exponentiellement
compacte de superpositions — la source du potentiel avantage quantique.

Les opérations sont des matrices unitaires (portes quantiques) appliquées au
vecteur d'état, suivies éventuellement d'une mesure qui projette le système
sur un état de base avec une probabilité donnée par la règle de Born.

## 2. Deutsch-Jozsa

Exploite l'interférence quantique : la mise en superposition (Hadamard),
suivie de l'oracle qui encode `f` en déphasage, puis d'une seconde couche de
Hadamard, fait interférer constructivement les amplitudes menant à `|0...0⟩`
si et seulement si `f` est constante. Premier exemple historique de
séparation exponentielle entre complexité classique et quantique (dans le
modèle des requêtes).

## 3. Grover

Repose sur deux réflexions successives (l'oracle, qui inverse la phase de
l'état marqué, et le diffuseur, qui inverse autour de la moyenne) qui,
répétées `O(√N)` fois, font tourner le vecteur d'état dans le plan engendré
par l'état marqué et son complément, jusqu'à ce qu'il soit proche de l'état
cible. Amplitude amplification est le nom général de cette technique.

## 4. QAOA

Alterne deux Hamiltoniens : le Hamiltonien de coût `H_C` (dont les valeurs
propres encodent la fonction objectif, ici la taille de la coupe) et un
Hamiltonien de mélange `H_B` (typiquement une somme de X, qui permet
d'explorer l'espace des solutions). Les angles `(γ, β)` de chaque couche sont
optimisés classiquement pour maximiser `⟨H_C⟩`. Avec `p → ∞`, QAOA converge
vers l'algorithme d'optimisation adiabatique.

## 5. VQE

Utilise le principe variationnel : pour tout état `|ψ(θ)⟩`,
`⟨ψ(θ)|H|ψ(θ)⟩ ≥ E₀` où `E₀` est l'énergie de l'état fondamental. En
minimisant cette valeur moyenne sur les paramètres `θ` d'un circuit
paramétré (ansatz), on approche `E₀` par le bas. C'est l'algorithme phare de
la chimie quantique sur ordinateur quantique bruité (NISQ).

## Références

- Nielsen, M. A. & Chuang, I. L. (2010). *Quantum Computation and Quantum
  Information*. Cambridge University Press.
- Deutsch, D. & Jozsa, R. (1992). *Rapid solution of problems by quantum
  computation*. Proc. R. Soc. Lond. A.
- Grover, L. K. (1996). *A fast quantum mechanical algorithm for database
  search*. Proc. 28th STOC.
- Farhi, E., Goldstone, J., Gutmann, S. (2014). *A Quantum Approximate
  Optimization Algorithm*. arXiv:1411.4028.
- Peruzzo, A. et al. (2014). *A variational eigenvalue solver on a photonic
  quantum processor*. Nature Communications.
