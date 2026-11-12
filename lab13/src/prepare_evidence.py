"""Связать тексты ответов, видимые источники и протокол запросов."""

import argparse
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
EVIDENCE = ROOT / "evidence"
BRAVE = "Ask Brave"
GEMMA = "Gemma + веб-поиск"
REPEATS = {"N01", "I01", "C01", "P01", "R01"}


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def csv_write(path, rows, fields=None):
    with path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=fields or list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def gemma_urls(answer, sources):
    ids = {int(number) for bracket in re.findall(r"\[([0-9 ,;–-]+)\]", answer)
           for number in re.findall(r"\d+", bracket)}
    return [source["url"] for source in sources if source["id"] in ids]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--brave", type=Path, default=EVIDENCE / "brave_observed.json")
    args = parser.parse_args()
    queries = load(DATA / "queries.json")
    csv_write(DATA / "queries.csv", queries)
    raw_brave = load(args.brave)
    if args.brave.resolve() != (EVIDENCE / "brave_observed.json").resolve():
        save(EVIDENCE / "brave_observed.json", raw_brave)
    brave = {(row["id"], row["run"]): row for row in raw_brave}
    records = []
    for q in queries:
        ident, question = q["query_id"], q["query"]
        for run in range(1, 3 if ident in REPEATS else 2):
            for system, tag in [(BRAVE, "brave"), (GEMMA, "gemma")]:
                key = f"{ident}_{tag}_{run}"
                row = {"query_id": ident, "intent": q["intent"], "system": system, "run": run,
                       "attempted": 1, "status": "ok", "checked_at": "",
                       "search_mode": "Ask Brave" if system == BRAVE else "Веб-выдача + локальная LLM",
                       "language": "ru", "region": "Россия в вопросах; без ручного геофильтра",
                       "model_version": "Не указана" if system == BRAVE else "Gemma 4 E4B Q4_K_M",
                       "answer_file": "", "source_urls": "", "note": ""}
                if system == BRAVE:
                    item = brave.get((ident, run))
                    if item is None:
                        row.update(attempted=0, status="unavailable",
                                   note="Серия остановлена после проверки CAPTCHA (C02).")
                        records.append(row)
                        continue
                    if item["query"] != question:
                        raise ValueError(f"Не совпал текст вопроса {key}")
                    urls = [url for citation in item.get("citations", []) for url in citation["urls"]]
                    note = ""
                    if item["status"] != "ok":
                        note = "Brave показал проверку CAPTCHA."
                    elif ident == "C02" and run == 1 and (DATA / "brave_attempts.csv").exists():
                        note = "Ответ получен при повторе после проверки. Первая попытка в brave_attempts.csv."
                    row.update(status=item["status"], checked_at=item.get("checked_at", ""), note=note)
                else:
                    item = load(EVIDENCE / f"{key}.json")
                    if item["query"] != question:
                        raise ValueError(f"Не совпал текст вопроса {key}")
                    urls = gemma_urls(item["answer"], item["sources"])
                    row.update(status=item["status"], checked_at=item.get("generated_at", ""),
                               note=item.get("error", ""))
                if row["status"] == "ok":
                    dest = EVIDENCE / f"{key}.txt"
                    dest.write_text(item["answer"], encoding="utf-8")
                    row.update(answer_file=dest.relative_to(ROOT).as_posix(),
                               source_urls=" | ".join(dict.fromkeys(urls)))
                records.append(row)
    csv_write(DATA / "protocol.csv", records)
    print("План:", len(records), "Попыток:", sum(r["attempted"] for r in records),
          "Ответов:", sum(r["status"] == "ok" for r in records))


if __name__ == "__main__":
    main()
