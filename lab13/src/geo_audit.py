"""Расчёт метрик из CSV. Работает без сети и внешних библиотек."""

import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path

from prepare_evidence import BRAVE, DATA, ROOT, csv_write

SCORE_FIELDS = ("brand_mentioned", "brand_cited", "claims_true", "claims_false", "claims_unknown")
REQUIRED = {"query_id", "intent", "system", "run", "status", *SCORE_FIELDS}
STATUSES = {"ok", "error", "unavailable"}


def read_responses(path):
    result = []
    keys = set()
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        missing = REQUIRED - set(reader.fieldnames or [])
        if missing:
            raise ValueError("Нет столбцов: " + ", ".join(sorted(missing)))
        for line, raw in enumerate(reader, 2):
            row = dict(raw)
            try:
                row["run"] = int(row["run"])
                row["attempted"] = int(row.get("attempted", 1))
                if (row["run"] < 1 or row["attempted"] not in (0, 1)
                        or row["status"] not in STATUSES
                        or not all(row[f].strip() for f in ("query_id", "system", "intent"))):
                    raise ValueError("неверный код, статус, система или номер прогона")
                if row["attempted"] == 0 and row["status"] != "unavailable":
                    raise ValueError("неотправленный запрос должен иметь статус unavailable")
                key = (row["query_id"], row["system"], row["run"])
                if key in keys:
                    raise ValueError(f"дубликат {key}")
                keys.add(key)
                if row["status"] == "ok":
                    row.update({field: int(row[field]) for field in SCORE_FIELDS})
                    if (any(row[f] < 0 for f in SCORE_FIELDS)
                            or any(row[f] not in (0, 1) for f in SCORE_FIELDS[:2])):
                        raise ValueError("недопустимая оценка")
                elif any(row[field].strip() for field in SCORE_FIELDS):
                    raise ValueError("оценки допустимы только для успешного ответа")
            except (TypeError, AttributeError, ValueError) as error:
                raise ValueError(f"Строка {line}: {error}") from error
            result.append(row)
    return result


def percent(numerator, denominator):
    return f"{100 * numerator / denominator:.1f}" if denominator else "н/д"


def retry_failures(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        return Counter(
            (row["id"], BRAVE, int(row["run"]))
            for row in csv.DictReader(file) if row["status"] != "ok"
        )


def summarize(rows, failed_retries=None):
    failed_retries = failed_retries or {}
    groups = defaultdict(list)
    for row in rows:
        system = row["system"]
        groups[system, "ИТОГО"].append(row)
        groups[system, row["intent"]].append(row)
        if row["intent"] != "брендовый":
            groups[system, "небрендовые"].append(row)
    result = []
    for (system, group), selected in sorted(groups.items()):
        good = [r for r in selected if r["status"] == "ok"]
        attempted_slots = sum(r["attempted"] for r in selected)
        # A failed slot already accounts for one attempt in responses.csv.
        retries = sum(max(0, failed_retries.get((r["query_id"], system, r["run"]), 0)
                          - int(r["status"] != "ok" and r["attempted"]))
                      for r in selected if r["attempted"])
        attempts = attempted_slots + retries
        mentioned = sum(r["brand_mentioned"] for r in good)
        cited = sum(r["brand_cited"] for r in good)
        true = sum(r["claims_true"] for r in good)
        false = sum(r["claims_false"] for r in good)
        unknown = sum(r["claims_unknown"] for r in good)
        total = true + false + unknown
        result.append({
            "system": system, "group": group, "planned": len(selected), "attempts": attempts,
            "ok": len(good), "failed_attempts": attempts - len(good),
            "not_run": len(selected) - attempted_slots, "mentions": mentioned, "owned_citations": cited,
            "true": true, "false": false, "unknown": unknown, "claims": total,
            "mention_pct": percent(mentioned, len(good)), "citation_pct": percent(cited, len(good)),
            "verified_pct": percent(true, total), "false_pct": percent(false, total),
            "completion_pct": percent(len(good), attempts), "coverage_pct": percent(len(good), len(selected)),
        })
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("responses", type=Path, nargs="?", default=DATA / "responses.csv")
    parser.add_argument("--output", type=Path, default=ROOT / "results/summary.csv")
    parser.add_argument("--first-run", action="store_true")
    parser.add_argument("--paired-only", action="store_true")
    parser.add_argument("--attempt-log", type=Path, help="Журнал попыток Ask Brave")
    args = parser.parse_args()
    try:
        rows = read_responses(args.responses)
        if args.first_run:
            rows = [row for row in rows if row["run"] == 1]
        if args.paired_only:
            systems = {row["system"] for row in rows}
            answered = defaultdict(set)
            for row in rows:
                if row["status"] == "ok":
                    answered[row["query_id"], row["run"]].add(row["system"])
            rows = [row for row in rows if answered[row["query_id"], row["run"]] == systems]
        attempt_log = args.attempt_log
        if attempt_log is None and args.responses.resolve() == (DATA / "responses.csv").resolve():
            attempt_log = DATA / "brave_attempts.csv"
        result = summarize(rows, retry_failures(attempt_log) if attempt_log else None)
        if not result:
            raise ValueError("Пустой протокол")
    except (OSError, ValueError) as error:
        parser.exit(2, f"Ошибка: {error}\n")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    csv_write(args.output, result)
    for row in result:
        if row["group"] == "ИТОГО":
            print(row["system"], "ИТОГО", "ответов", row["ok"], "из", row["attempts"],
                  "попыток", "упоминания", row["mention_pct"], "%", "фактов", row["claims"])


if __name__ == "__main__":
    main()
