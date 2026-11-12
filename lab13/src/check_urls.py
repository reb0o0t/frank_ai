"""Проверка доступности адресов, указанных в ответах."""

import csv
import ipaddress
import socket
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from prepare_evidence import DATA, ROOT, csv_write


def public_url(url):
    parsed = urlsplit(url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username:
        raise ValueError("Непубличный адрес")
    if parsed.port not in {None, 80, 443}:
        raise ValueError("Нестандартный порт")
    addresses = socket.getaddrinfo(parsed.hostname, parsed.port or 443)
    if not addresses or any(not ipaddress.ip_address(row[4][0]).is_global for row in addresses):
        raise ValueError("Адрес вне публичной сети")


class PublicRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        public_url(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def check(url):
    row = {"url": url, "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "http": "", "final_url": "", "reachable": 0, "error": ""}
    try:
        public_url(url)
        opener = build_opener(PublicRedirects)
        with opener.open(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=6) as response:
            row.update(http=response.status, final_url=response.url,
                       reachable=int(200 <= response.status < 300))
    except HTTPError as error:
        row.update(http=error.code, final_url=error.url, error=str(error.reason))
    except (URLError, OSError, ValueError) as error:
        row["error"] = str(error)
    return row


def main():
    with (DATA / "protocol.csv").open(encoding="utf-8-sig") as file:
        urls = {url for row in csv.DictReader(file) for url in row["source_urls"].split(" | ") if url}
    with ThreadPoolExecutor(max_workers=10) as pool:
        rows = list(pool.map(check, sorted(urls)))
    (ROOT / "results").mkdir(exist_ok=True)
    csv_write(ROOT / "results/url_checks.csv", rows)
    print(f"Доступны {sum(r['reachable'] for r in rows)} из {len(rows)} адресов")


if __name__ == "__main__":
    main()
