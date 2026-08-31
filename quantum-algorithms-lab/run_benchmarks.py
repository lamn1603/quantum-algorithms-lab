"""
Script principal : exécute les quatre algorithmes, mesure leur performance
et génère les graphiques de résultats dans benchmarks/figures/.

Usage :
    python run_benchmarks.py
"""

from __future__ import annotations

import time
from pathlib import Path

from src.algorithms.deutsch_jozsa import (
    make_balanced_oracle,
    make_constant_oracle,
    run_deutsch_jozsa,
)
from src.algorithms.grover import run_grover
from src.algorithms.qaoa_maxcut import brute_force_maxcut, build_example_graph, run_qaoa
from src.algorithms.vqe import build_hamiltonian, run_vqe
from src.utils.visualization import plot_convergence, plot_counts

FIGURES_DIR = Path("benchmarks/figures")


def section(title: str):
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)


def main():
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    report_lines = ["# Résultats des benchmarks\n"]

    # --- Deutsch-Jozsa ---
    section("1. Deutsch-Jozsa")
    n = 4
    t0 = time.perf_counter()
    dj_result = run_deutsch_jozsa(n, make_balanced_oracle(n, seed=42))
    dj_time = time.perf_counter() - t0
    print(f"Verdict : {'constante' if dj_result.is_constant else 'équilibrée'} "
          f"(temps : {dj_time*1000:.1f} ms, profondeur circuit : {dj_result.circuit_depth})")
    plot_counts(dj_result.counts, "Deutsch-Jozsa — distribution des mesures",
                save_path=str(FIGURES_DIR / "deutsch_jozsa_counts.png"))
    report_lines.append(
        f"## Deutsch-Jozsa\n- n = {n} qubits\n- Verdict : "
        f"{'constante' if dj_result.is_constant else 'équilibrée'}\n"
        f"- Profondeur circuit : {dj_result.circuit_depth}\n"
        f"- Temps d'exécution : {dj_time*1000:.1f} ms\n"
    )

    # --- Grover ---
    section("2. Grover")
    target = "1011"
    t0 = time.perf_counter()
    grover_result = run_grover(4, [target])
    grover_time = time.perf_counter() - t0
    print(f"Cible {target} trouvée avec probabilité {grover_result.success_probability:.2%} "
          f"en {grover_result.n_iterations} itérations (temps : {grover_time*1000:.1f} ms)")
    plot_counts(grover_result.counts, f"Grover — recherche de {target}",
                save_path=str(FIGURES_DIR / "grover_counts.png"))
    report_lines.append(
        f"## Grover\n- Cible : {target}\n- Itérations : {grover_result.n_iterations}\n"
        f"- Probabilité de succès : {grover_result.success_probability:.2%}\n"
        f"- Temps d'exécution : {grover_time*1000:.1f} ms\n"
    )

    # --- QAOA ---
    section("3. QAOA (MaxCut)")
    graph = build_example_graph()
    exact_bits, exact_value = brute_force_maxcut(graph)
    t0 = time.perf_counter()
    qaoa_result = run_qaoa(graph, p=2)
    qaoa_time = time.perf_counter() - t0
    ratio = qaoa_result.best_cut_value / exact_value
    print(f"Optimal exact : {exact_value} | QAOA : {qaoa_result.best_cut_value} "
          f"(ratio {ratio:.2%}, temps : {qaoa_time:.2f} s)")
    plot_convergence(qaoa_result.cost_history, "QAOA — convergence de la coupe moyenne",
                      "Valeur de coupe moyenne", save_path=str(FIGURES_DIR / "qaoa_convergence.png"))
    report_lines.append(
        f"## QAOA (MaxCut)\n- Graphe : {graph.number_of_nodes()} sommets, "
        f"{graph.number_of_edges()} arêtes\n- Coupe optimale (exacte) : {exact_value}\n"
        f"- Coupe trouvée par QAOA : {qaoa_result.best_cut_value}\n"
        f"- Ratio d'approximation : {ratio:.2%}\n- Temps d'exécution : {qaoa_time:.2f} s\n"
    )

    # --- VQE ---
    section("4. VQE")
    H = build_hamiltonian()
    t0 = time.perf_counter()
    vqe_result = run_vqe(H)
    vqe_time = time.perf_counter() - t0
    error = abs(vqe_result.ground_state_energy_vqe - vqe_result.ground_state_energy_exact)
    print(f"Énergie exacte : {vqe_result.ground_state_energy_exact:.6f} | "
          f"VQE : {vqe_result.ground_state_energy_vqe:.6f} (erreur {error:.6f}, "
          f"temps : {vqe_time:.2f} s)")
    plot_convergence(vqe_result.energy_history, "VQE — convergence de l'énergie",
                      "Énergie (u.a.)", save_path=str(FIGURES_DIR / "vqe_convergence.png"))
    report_lines.append(
        f"## VQE\n- Énergie exacte : {vqe_result.ground_state_energy_exact:.6f}\n"
        f"- Énergie estimée : {vqe_result.ground_state_energy_vqe:.6f}\n"
        f"- Erreur absolue : {error:.6f}\n- Temps d'exécution : {vqe_time:.2f} s\n"
    )

    (Path("benchmarks") / "RESULTS.md").write_text("\n".join(report_lines), encoding="utf-8")
    section("Terminé")
    print(f"Graphiques sauvegardés dans {FIGURES_DIR}/")
    print("Rapport sauvegardé dans benchmarks/RESULTS.md")


if __name__ == "__main__":
    main()
