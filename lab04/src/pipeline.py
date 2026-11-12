"""Один запуск собирает результаты, метрики и отчёт по двум промптам."""
import argparse
import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean, median, quantiles

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def prediction(answer):
    try:
        obj = json.loads(answer)
        if (isinstance(obj, dict) and set(obj) == {"label", "confidence", "reason"}
                and obj["label"] in {"normal", "suspicious"}
                and type(obj["confidence"]) in (int, float) and 0 <= obj["confidence"] <= 1
                and isinstance(obj["reason"], str)):
            return obj["label"]
    except (TypeError, ValueError):
        pass
    return "parse_error"


def stats(rows):
    values = [(r["expected"], prediction(r["answer"])) for r in rows]
    times = [r["latency_s"] for r in rows]
    tp = values.count(("suspicious", "suspicious"))
    fp = values.count(("normal", "suspicious"))
    tn = values.count(("normal", "normal"))
    fn = values.count(("suspicious", "normal"))
    bad_pos = values.count(("suspicious", "parse_error"))
    bad_neg = values.count(("normal", "parse_error"))
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn + bad_pos) if tp + fn + bad_pos else 0.0
    return {"n": len(rows), "tp": tp, "fp": fp, "tn": tn, "fn_valid": fn,
            "parse_error_suspicious": bad_pos, "parse_error_normal": bad_neg,
            "format_rate": (len(rows) - bad_pos - bad_neg) / len(rows),
            "accuracy": (tp + tn) / len(rows), "precision": precision, "recall": recall,
            "f1": 2 * precision * recall / (precision + recall) if precision + recall else 0.0,
            "mean_s": mean(times), "median_s": median(times),
            "p95_s": quantiles(times, n=20, method="inclusive")[-1] if len(times) > 1 else times[0]}


def collect():
    from experiments import EVENTS, SYSTEMS, call

    output = []
    for version in (1, 3):
        for rep in range(4):
            for item in EVENTS if rep == 0 else EVENTS[1:10:2]:
                result = call("lab-qwen", item["input"], system=SYSTEMS[version - 1], max_tokens=160)
                output.append({"id": item["id"], "expected": item["expected"],
                               "version": version, "repeat": rep, **result})
    return output


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--output", type=Path, default=ROOT / "results/evaluation")
    args = parser.parse_args(argv)
    rows = collect() if args.live else read(ROOT / "results/lab04.json")
    args.output.mkdir(parents=True, exist_ok=True)
    tests = read(ROOT / "data/events.json")
    write(args.output / "tests.json", tests)
    write(args.output / "raw.json", rows)
    write(args.output / "config.json", {
        "processed_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "mode": "live" if args.live else "saved", "model": "lab-qwen",
        "temperature": 0.2, "max_tokens": 160, "prompt_versions": [1, 3],
        "prompts": read(ROOT / "data/systems.json"),
    })
    metrics = [{"prompt": version, "repeat": repeat,
                **stats([r for r in rows if r["version"] == version and r["repeat"] == repeat])}
               for version in (1, 3) for repeat in range(4)]
    write(args.output / "metrics.json", metrics)
    with (args.output / "metrics.csv").open("w", encoding="utf-8-sig", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(metrics[0]))
        writer.writeheader()
        writer.writerows(metrics)
    primary = [r for r in metrics if r["repeat"] == 0]
    report = ["# Сравнение промптов", "",
              "| Промпт | Примеров | Accuracy | Precision | Recall | F1 | Валидный JSON |",
              "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for row in primary:
        report.append(f'| v{row["prompt"]} | {row["n"]} | {row["accuracy"]:.3f} | '
                      f'{row["precision"]:.3f} | {row["recall"]:.3f} | {row["f1"]:.3f} | '
                      f'{row["format_rate"]:.3f} |')
    report += ["", "Ошибка формата считается ошибкой ответа. В таблице CSV она отмечена "
               "отдельно для каждого класса. Повторы на пяти подозрительных событиях "
               "показывают устойчивость на этой подвыборке."]
    (args.output / "summary.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    print(args.output)


if __name__ == "__main__":
    main()
