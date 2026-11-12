"""Пересчёт сводки из ручной разметки расширенной серии."""

import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def key(row):
    return row["experiment_id"], row["query"]["id"], row["repeat"]


def main():
    rows = load(RESULTS / "extended_generation.json")
    marks = {(r["config"], r["id"], r["repeat"]): r
             for r in load(ROOT / "data/extended_grades.json")}
    assert len(rows) == len(marks)
    groups = defaultdict(list)
    for row in rows:
        mark = marks[key(row)]
        answer = row["answer"]
        if hashlib.sha256(answer.encode()).hexdigest() != mark["answer_sha256"]:
            raise ValueError(f"Изменился текст ответа {key(row)}. Нужна повторная разметка.")
        q = row["query"]
        cited = set(row["citations"])
        reference_ok = (q["answerable"] and mark["facts"] > 0 and
                        set(q["gold_doc_ids"]) <= cited <= set(row["ids_in_context"]))
        groups[row["experiment_id"]].append({
            "answerable": q["answerable"], "facts": mark["facts"], "reference_ok": reference_ok,
            "correct_refusal": mark["correct_refusal"], "latency_s": row["latency_s"],
            "context_chars": row["context_chars"],
            "prompt_tokens": row.get("usage", {}).get("prompt_tokens"),
        })
    result = []
    for config, group in groups.items():
        relevant = [r for r in group if r["answerable"]]
        missing = [r for r in group if not r["answerable"]]
        result.append({"config": config, "n": len(group), "answerable": len(relevant),
                       "unanswerable": len(missing),
                       "fully_correct": sum(r["facts"] == 2 for r in relevant),
                       "average_facts": round(mean(r["facts"] for r in relevant), 3),
                       "correct_citations": sum(r["reference_ok"] for r in relevant),
                       "correct_refusals": sum(r["correct_refusal"] for r in missing),
                       "context_chars": round(mean(r["context_chars"] for r in group), 1),
                       "mean_s": round(mean(r["latency_s"] for r in group), 3),
                       "prompt_tokens": round(mean(r["prompt_tokens"] for r in group
                                                   if r["prompt_tokens"] is not None), 1)})
    with (RESULTS / "extended_generation_summary.csv").open("w", encoding="utf-8-sig",
                                                            newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(result[0]))
        writer.writeheader()
        writer.writerows(result)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
