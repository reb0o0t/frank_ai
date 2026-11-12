"""Сравнение top_p при фиксированной температуре и проверка JSON."""
import json
from statistics import mean

from experiments import EVENTS, RESULTS, SYSTEMS, series


def valid(text):
    try:
        value = json.loads(text)
        return (isinstance(value, dict) and value.keys() == {"label", "confidence", "reason"}
                and value["label"] in ("normal", "suspicious")
                and type(value["confidence"]) in (float, int) and 0 <= value["confidence"] <= 1
                and isinstance(value["reason"], str) and bool(value["reason"].strip()))
    except (TypeError, ValueError):
        return False


def main():
    choices = (0.2, 0.5, 0.9, 1.0)
    rows = series("lab02_top_p", [
        (dict(top_p=p, repeat=r), dict(model="lab-qwen", temperature=0.7, top_p=p,
         max_tokens=180, prompt="Предложи три названия сервиса анализа журналов ИБ и поясни каждое."))
        for p in choices for r in range(1, 6)
    ])
    classification = series("lab02_json", [
        (dict(id=e["id"], expected=e["expected"]),
         dict(model="lab-qwen", system=SYSTEMS[2], prompt=e["input"], temperature=0.2, max_tokens=220))
        for e in EVENTS[:5]
    ])
    summary = {"top_p": [], "json": {"n": len(classification),
               "valid": sum(valid(r["answer"]) for r in classification)}}
    for p in choices:
        group = [r for r in rows if r["top_p"] == p and not r["error"]]
        summary["top_p"].append({"top_p": p, "n": len(group),
                                "unique": len({r["answer"] for r in group}),
                                "mean_s": mean(r["latency_s"] for r in group) if group else None})
    (RESULTS / "lab02_sampling_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
