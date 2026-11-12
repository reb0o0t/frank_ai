"""Одинаковые вопросы и замеры памяти двух локальных моделей."""

import json
import subprocess
from pathlib import Path
from time import perf_counter

import psutil

from experiments import PROMPTS, RESULTS, call

MODELS = [
    ("lab-gemma", "google/gemma-4-e4b", "0.65"),
    ("lab-qwen", "qwen2.5-vl-3b-instruct", "max"),
]
QUESTIONS = [0, 2, 1, 3, 4]


def memory():
    result = subprocess.run(
        ["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
        check=True, capture_output=True, text=True,
    )
    return {"ram_mib": round(psutil.virtual_memory().used / 1048576),
            "vram_mib": int(result.stdout.splitlines()[0])}


def compare():
    rows = []
    for identifier, model, offload in MODELS:
        for previous, _, _ in MODELS:
            subprocess.run(["lms", "unload", previous], stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL)
        baseline = memory()
        started = perf_counter()
        subprocess.run(
            ["lms", "load", model, "--context-length", "8192", "--gpu", offload,
             "--identifier", identifier, "-y"], check=True, stdout=subprocess.DEVNULL,
        )
        loaded = memory()
        model_result = {"model": identifier, "model_source": model, "gpu_offload": offload,
                        "load_s": perf_counter() - started, "before_load": baseline,
                        "after_load": loaded, "responses": []}
        for index in QUESTIONS:
            response = call(identifier, PROMPTS[index], temperature=0.2, max_tokens=320)
            model_result["responses"].append({"question_id": index + 1, **response, "memory": memory()})
            print(identifier, index + 1, response.get("finish_reason") or response.get("error"), flush=True)
        rows.append(model_result)
        (RESULTS / "lab05_model_comparison.json").write_text(
            json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8",
        )
    assert all(not r["error"] and r["answer"].strip() for m in rows for r in m["responses"])


if __name__ == "__main__":
    compare()
