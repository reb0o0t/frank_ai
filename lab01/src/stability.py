"""Повторы и сравнение длины ответов двух моделей."""
import argparse
import json
from statistics import mean

from experiments import PROMPTS, RESULTS, series


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="lab-qwen")
    args = parser.parse_args()
    name = f"lab01_stability_{args.model}"
    rows = series(name, [(dict(id=i, repeat=r), dict(model=args.model, prompt=PROMPTS[i - 1],
                   max_tokens=320, temperature=0.2)) for i in (2, 4, 7) for r in range(1, 6)])
    result = {}
    for i in (2, 4, 7):
        group = [r for r in rows if r["id"] == i and not r["error"] and r["answer"]]
        result[str(i)] = {"n": len(group), "unique": len({r["answer"] for r in group}),
                          "mean_s": mean(r["latency_s"] for r in group) if group else None}
    for model, file in [("lab-qwen", "lab01_lab-qwen.json"),
                        ("lab-gemma", "lab01_gemma_no_thinking.json")]:
        records = json.loads((RESULTS / file).read_text(encoding="utf-8"))
        result[model] = {"mean_chars": mean(len(r["answer"]) for r in records)}
    (RESULTS / f"{name}_summary.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
