"""Проверка идентификаторов, процитированных в ответе."""
import json
import re
from pathlib import Path

RESULTS = Path(__file__).resolve().parents[1] / "results"


def check(answer, hits):
    ids = set(re.findall(r"\[(D\d{2})\]", answer or ""))
    allowed = {item["doc_id"] for item in hits}
    return {"cited": sorted(ids), "unknown": sorted(ids - allowed)}


def main():
    rows = []
    for k in (2, 4, 8):
        source = json.loads((RESULTS / f"rag_dense_600_100_k{k}.json").read_text(encoding="utf-8"))
        for row in source:
            rows.append({"k": k, "question": row["query"]["id"],
                         **check(row["answer"], row["results"])})
    (RESULTS / "citation_check.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    assert check("Факт [D99]", [{"doc_id": "D01"}])["unknown"] == ["D99"]
    print(len(rows), "ответов;", sum(bool(r["cited"]) for r in rows), "с ID;",
          sum(bool(r["unknown"]) for r in rows), "с ID вне контекста")


if __name__ == "__main__":
    main()
