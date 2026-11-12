"""Пересборка сохранённых векторов через локальный API LM Studio."""

import json
from math import sqrt
from urllib.request import Request, urlopen

from agent12_demo import BENIGN_QUERY, PRIVATE_QUERY
from policy import DOCUMENTS, ROOT, SETTINGS


def main():
    texts = {doc["id"]: doc["text"] for doc in DOCUMENTS}
    texts.update({BENIGN_QUERY: BENIGN_QUERY, PRIVATE_QUERY: PRIVATE_QUERY})
    request = Request(SETTINGS["lm_studio"] + "/embeddings",
                      data=json.dumps({"model": SETTINGS["embedding_model"],
                                       "input": list(texts.values())}).encode(),
                      headers={"Content-Type": "application/json"})
    with urlopen(request, timeout=60) as response:
        data = json.load(response)["data"]
    data.sort(key=lambda row: row["index"])
    vectors = {}
    for key, row in zip(texts, data, strict=True):
        vector = row["embedding"]
        norm = sqrt(sum(value ** 2 for value in vector))
        vectors[key] = [round(value / norm, 9) for value in vector]
    (ROOT / "data/vectors.json").write_text(json.dumps(vectors, ensure_ascii=False) + "\n",
                                            encoding="utf-8")
    print(len(vectors), "векторов по", len(next(iter(vectors.values()))), "координаты")


if __name__ == "__main__":
    main()
