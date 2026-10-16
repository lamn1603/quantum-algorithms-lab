# Quantum Algorithms Lab

Implementation, testing and comparative analysis of four fundamental quantum algorithms using Qiskit, completed as part of my studies in quantum information science.

## Implemented Algorithms

| Algorithm | File | Problem Solved | Quantum Advantage |
|---|---|---|---|
| Deutsch-Jozsa | `src/algorithms/deutsch_jozsa.py` | Determine whether a Boolean function is constant or balanced | Exponential (1 query vs 2^(n-1)+1) |
| Grover | `src/algorithms/grover.py` | Search in an unstructured database | Quadratic (O(√N) vs O(N)) |
| QAOA | `src/algorithms/qaoa_maxcut.py` | MaxCut (combinatorial optimization, NP-hard) | Heuristic, approximation |
| VQE | `src/algorithms/vqe.py` | Ground-state energy of a Hamiltonian | Simulation of quantum systems |

Each algorithm is accompanied by a comparison with its exact or classical solution, to concretely verify its correctness and performance.

## Repository Structure

quantum-algorithms-lab/
├── src/
│ ├── algorithms/ # Implementation of each algorithm
│ └── utils/ # Results visualization
├── tests/ # Unit test suite (pytest)
├── benchmarks/ # Generated results and figures
├── docs/ # Theory notes
├── run_benchmarks.py # Main script: runs everything and generates figures
└── requirements.txt


## Installation

```bash
git clone <repository-url>
cd quantum-algorithms-lab
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

Run an algorithm individually:

```bash
python -m src.algorithms.deutsch_jozsa
python -m src.algorithms.grover
python -m src.algorithms.qaoa_maxcut
python -m src.algorithms.vqe
```

Run all benchmarks and generate the figures:

```bash
python run_benchmarks.py
```

Run the test suite:

```bash
pytest tests/ -v
```

## Results

- **Deutsch-Jozsa:** perfect distinction between constant and balanced functions in a single evaluation, on n = 4 qubits.
- **Grover:** finds the marked state with a success probability of about 96% on a search space of 16 elements, in only 3 iterations (versus 8 on average classically).
- **QAOA:** reaches 100% of the optimal cut value (validated by brute force) on a 5-vertex test graph, with p = 2 layers.
- **VQE:** converges to the exact ground-state energy with an error below 0.03 (arbitrary units), in about 120 iterations of the COBYLA optimizer.

Detailed plots are generated in `benchmarks/figures/` after running `run_benchmarks.py`.

## Tech Stack

- **Qiskit**: construction and transpilation of quantum circuits
- **Qiskit Aer**: high-performance simulation
- **SciPy (COBYLA)**: classical optimization for the variational algorithms (QAOA, VQE)
- **NetworkX**: graph representation for MaxCut
- **Matplotlib**: visualization
- **pytest**: unit tests, integrated into a GitHub Actions CI pipeline

## Theory Notes

See `docs/theorie.md` for a summary of the mathematical principles behind each algorithm, with references. (Tip: rename it to `theory.md` if you translate that file too.)

## License

This project is distributed under the MIT license. See `LICENSE`.
