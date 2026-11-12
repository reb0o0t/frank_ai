"""Диаграммы по итоговому CSV."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from label_responses import read
from prepare_evidence import BRAVE, DATA, GEMMA, ROOT

RESULTS = ROOT / "results"
CHARTS = RESULTS / "charts"
SYSTEMS = (BRAVE, GEMMA)
COLORS = ("#315f85", "#a7713a")


def export(fig, name):
    fig.tight_layout()
    fig.savefig(CHARTS / name, dpi=220, facecolor="white")
    plt.close(fig)


def main():
    CHARTS.mkdir(exist_ok=True)
    summary = {(r["system"], r["group"]): r for r in read(RESULTS / "summary.csv")}
    plt.rcParams.update({"font.family": "Times New Roman", "font.size": 12,
                         "axes.spines.top": False, "axes.spines.right": False})
    groups = ("брендовый", "небрендовые")
    fig, ax = plt.subplots(figsize=(7.6, 2.9))
    for i, system in enumerate(SYSTEMS):
        subset = [summary[system, group] for group in groups]
        xs = [x + (i - .5) * .34 for x in range(len(groups))]
        bars = ax.bar(xs, [float(r["mention_pct"]) for r in subset], .32,
                      color=COLORS[i], label=system)
        ax.bar_label(bars, [f"{r['mentions']}/{r['ok']}" for r in subset], padding=3)
    ax.set(xticks=[0, 1], xticklabels=["Брендовые", "Небрендовые"], ylim=(0, 119),
           ylabel="Упоминания, %")
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(.5, 1.16), ncol=2)
    export(fig, "mentions.png")

    totals = [summary[s, "ИТОГО"] for s in SYSTEMS]
    fig, ax = plt.subplots(figsize=(7.6, 2.6))
    left = [0, 0]
    for field, label, color in [("true", "Верно", "#436b59"),
                                ("false", "Ложно", "#a34943"),
                                ("unknown", "Не подтверждено", "#8d8e91")]:
        widths = [int(r[field]) for r in totals]
        bars = ax.barh(SYSTEMS, widths, left=left, label=label, color=color)
        ax.bar_label(bars, [str(w) if w else "" for w in widths], label_type="center", color="white")
        left = [a + b for a, b in zip(left, widths)]
    ax.set(xlabel="Проверенные утверждения")
    ax.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(.5, 1.2))
    export(fig, "claims.png")

    fig, ax = plt.subplots(figsize=(7.6, 2.6))
    left = [0, 0]
    attempt_log = DATA / "brave_attempts.csv"
    failed = sum(r["status"] != "ok" for r in read(attempt_log)) if attempt_log.exists() else None
    for field, label, color in [("ok", "Ответ получен", "#315f85"),
                                ("failed_attempts", "Сбой", "#a34943"),
                                ("not_run", "Не отправлен", "#8d8e91")]:
        widths = [int(r[field]) for r in totals]
        if field == "failed_attempts" and failed is not None:
            widths[0] = failed
        if not any(widths):
            continue
        bars = ax.barh(SYSTEMS, widths, left=left, label=label, color=color)
        ax.bar_label(bars, [str(w) if w else "" for w in widths], label_type="center", color="white")
        left = [a + b for a, b in zip(left, widths)]
    ax.set(xlabel="Отправленные запросы" if not any(int(r["not_run"]) for r in totals) else "Позиции в плане")
    ax.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(.5, 1.2))
    export(fig, "coverage.png")


if __name__ == "__main__":
    main()
