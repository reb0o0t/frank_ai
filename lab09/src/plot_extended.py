"""Графики по расширенной серии на 20 вопросах."""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = Path(__file__).resolve().parents[1] / "results"


def read(name, key):
    with (R / name).open(encoding="utf-8-sig") as file:
        return {r[key]: r for r in csv.DictReader(file)}


def main():
    search = read("extended_search_summary.csv", "experiment_id")
    generation = read("extended_generation_summary.csv", "config")
    plt.rcParams.update({"font.family": "Times New Roman", "font.size": 11})
    sizes = [300, 600, 1200]
    fig, ax = plt.subplots(figsize=(7, 3.5))
    for metric, label, marker in [("hit", "Hit@4", "o"), ("mrr", "MRR", "s")]:
        values = [float(search[f"dense_{size}_100_k4"][metric]) for size in sizes]
        ax.plot(sizes, values, marker=marker, label=label)
    ax.set(xlabel="Размер фрагмента, символы", ylabel="Качество поиска", xticks=sizes, ylim=(0.9, 1.025))
    ax.grid(alpha=0.2)
    ax.legend()
    fig.tight_layout()
    fig.savefig(R / "extended_chunks.png", dpi=190)
    plt.close(fig)
    labels = {"dense_600_100_k4": "600, k=4", "dense_300_100_k4": "300, k=4",
              "dense_1200_100_k4": "1200, k=4", "dense_600_100_k2": "600, k=2",
              "dense_600_100_k8": "600, k=8"}
    fig, ax = plt.subplots(figsize=(7, 3.5))
    for name, row in generation.items():
        x, y = float(row["context_chars"]), float(row["average_facts"])
        ax.scatter(x, y)
        offset = (-60, 9) if name.endswith("k8") else (5, 7)
        ax.annotate(labels[name], (x, y), xytext=offset, textcoords="offset points", fontsize=9)
    ax.set(xlabel="Средний контекст, символы", ylabel="Оценка фактов, из 2",
           ylim=(1.58, 2.02), xlim=(450, 2800))
    ax.grid(alpha=0.2)
    fig.tight_layout()
    fig.savefig(R / "extended_quality.png", dpi=190)
    plt.close(fig)


if __name__ == "__main__":
    main()
