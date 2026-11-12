"""Собирает итоговый CSV из протокола и разметки утверждений."""

import csv
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlsplit

from prepare_evidence import DATA, ROOT, csv_write


def read(path, delimiter=","):
    with path.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file, delimiter=delimiter))


def owned(url):
    host = urlsplit(url).hostname or ""
    return host == "ptsecurity.com" or host.endswith(".ptsecurity.com")


def main():
    claims = defaultdict(Counter)
    known = {r["fact_id"] for r in read(DATA / "facts.csv")}
    known.update(r["source_id"] for r in read(DATA / "check_sources.csv"))
    for claim in read(DATA / "claims.tsv", "\t"):
        if (None in claim or claim["verdict"] not in {"true", "false", "unknown"}
                or not claim["claim"] or not set(claim["evidence"].split()) <= known):
            raise ValueError(f"Некорректная разметка: {claim}")
        claims[claim["answer"]][claim["verdict"]] += 1
    reachable = {r["url"] for r in read(ROOT / "results/url_checks.csv") if r["reachable"] == "1"}
    protocol = read(DATA / "protocol.csv")
    output = []
    mentions = {r["answer"]: r for r in read(DATA / "mentions.csv")}
    successes = {Path(r["answer_file"]).stem for r in protocol if r["status"] == "ok"}
    if set(mentions) != successes or not set(claims) <= successes:
        raise ValueError("Разметка должна ссылаться на сохранённые успешные ответы")
    for row in protocol:
        result = {**row, "brand_mentioned": "", "brand_cited": "",
                  "owned_url_present": "", "claims_true": "", "claims_false": "", "claims_unknown": ""}
        if row["status"] == "ok":
            key = Path(row["answer_file"]).stem
            official = [url for url in row["source_urls"].split(" | ") if owned(url)]
            mark = mentions[key]
            if mark["owned_confirmed"] == "1" and not any(url in reachable for url in official):
                raise ValueError(f"У {key} нет открывшейся официальной ссылки")
            result.update(brand_mentioned=mark["brand_mentioned"], brand_cited=mark["owned_confirmed"],
                          owned_url_present=int(bool(official)),
                          **{f"claims_{tag}": claims[key][tag] for tag in ("true", "false", "unknown")})
        output.append(result)
    csv_write(DATA / "responses.csv", output)


if __name__ == "__main__":
    main()
