"""Прогон трёх файлов промпта на общем наборе событий."""
import argparse
import csv
import json
from statistics import mean

from experiments import DATA, RESULTS, series


def valid(text):
    try:
        obj = json.loads(text)
        return (isinstance(obj, dict) and set(obj) == {"label", "confidence", "reason"}
                and obj["label"] in {"normal", "suspicious"}
                and type(obj["confidence"]) in (int, float) and 0 <= obj["confidence"] <= 1
                and isinstance(obj["reason"], str))
    except (ValueError, TypeError):
        return False


def run(model=None):
    if model:
        tests = json.loads((DATA / "tests.json").read_text(encoding="utf-8"))
        prompts = sorted((DATA / "prompts").glob("prompt_v*.txt"))
        if len(prompts) != 3:
            raise ValueError("Нужны три файла промптов")
        rows = series("prompt_rerun", [
            (dict(id=test["id"], version=int(path.stem.removeprefix("prompt_v")),
                  expected=test["expected"]),
             dict(model=model, prompt=test["input"],
                  system=path.read_text(encoding="utf-8").strip(), max_tokens=160))
            for path in prompts for test in tests
        ])
    else:
        rows = json.loads((RESULTS / "lab03.json").read_text(encoding="utf-8"))
    result = []
    for version in sorted({r["version"] for r in rows}):
        group = [r for r in rows if r["version"] == version]
        result.append({"version": version, "n": len(group),
                       "valid_json": sum(valid(r["answer"]) for r in group),
                       "mean_s": mean(r["latency_s"] for r in group),
                       "errors": sum(bool(r["error"]) for r in group)})
    filename = "prompt_rerun_summary.csv" if model else "prompt_summary.csv"
    with (RESULTS / filename).open("w", encoding="utf-8-sig", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(result[0]))
        writer.writeheader()
        writer.writerows(result)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--model", default="lab-qwen")
    args = parser.parse_args()
    run(args.model if args.run else None)
