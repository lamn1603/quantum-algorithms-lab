"""Fonctions utilitaires de visualisation pour les résultats des algorithmes."""

from __future__ import annotations

import matplotlib.pyplot as plt


def plot_counts(counts: dict, title: str, save_path: str | None = None):
    """Histogramme des résultats de mesure d'un circuit quantique."""
    states = sorted(counts.keys())
    values = [counts[s] for s in states]

    fig, ax = plt.subplots(figsize=(max(6, len(states) * 0.5), 4))
    ax.bar(states, values, color="#5B4FCF")
    ax.set_xlabel("État mesuré")
    ax.set_ylabel("Occurrences")
    ax.set_title(title)
    plt.xticks(rotation=70 if len(states) > 8 else 0)
    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=150)
    return fig


def plot_convergence(history: list[float], title: str, ylabel: str, save_path: str | None = None):
    """Courbe de convergence d'une optimisation variationnelle (QAOA / VQE)."""
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(range(1, len(history) + 1), history, marker="o", markersize=3, color="#5B4FCF")
    ax.set_xlabel("Itération")
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.grid(alpha=0.3)
    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=150)
    return fig
