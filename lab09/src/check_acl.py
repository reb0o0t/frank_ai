"""Проверка прав доступа к учебным документам перед поиском и сборкой контекста."""

import argparse
import json
from pathlib import Path
from unittest.mock import patch

from extended_experiment import generate
from retrieval import CORPUS, Retriever


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    text = "Учебная закрытая заметка: ответ ACL-TEST-ONLY."
    private = {"doc_id": "D90", "text": text, "acl": "reviewer"}
    corpus = [*CORPUS, private]
    query = "Где находится учебная закрытая заметка ACL-TEST-ONLY?"
    student = Retriever(300, 100, corpus=corpus)
    reviewer = Retriever(300, 100, corpus=corpus, role="reviewer")
    guest = Retriever(300, 100, corpus=corpus, role="guest")

    rows = []
    for role, index in (("student", student), ("reviewer", reviewer), ("guest", guest)):
        for mode in ("dense", "tfidf", "hybrid"):
            hits, _ = index.search(query, mode=mode)
            ids = [row["doc_id"] for row in hits]
            row = {"role": role, "mode": mode, "indexed": len(index.docs), "found": ids,
                   "passed": ("D90" in ids) == (role == "reviewer")
                   and (not ids if role == "guest" else bool(ids))}
            rows.append(row)

    student_hits, _ = student.search(query)
    reviewer_hits, _ = reviewer.search(query)
    with patch("extended_experiment.call", return_value={"answer": ""}) as model:
        result = generate(({"query": {"question": query}, "results": student_hits + reviewer_hits}, 1))
    request = model.call_args.args[1]
    rows.append({"role": "student", "mode": "context", "found": result["ids_in_context"],
                 "passed": "[D90]" not in request and private["text"] not in request
                 and bool(result["ids_in_context"])})

    assert all(row["passed"] for row in rows)
    if args.output:
        args.output.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Проверки доступа: {len(rows)}/{len(rows)}")


if __name__ == "__main__":
    main()
