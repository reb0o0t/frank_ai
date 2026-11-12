"""Выбор способа запуска по меткам задачи, заданным приложением."""
import json
from pathlib import Path


def choose_backend(*, classification, complex_task, cloud_available=True):
    if classification not in {"public", "synthetic"}:
        return "local"
    return "cloud" if complex_task and cloud_available else "local"


def main():
    cases = [
        ("Внутренний журнал", "internal", True, True, "local"),
        ("Персональные сведения", "personal", False, True, "local"),
        ("Метка не установлена", "unknown", True, True, "local"),
        ("Простая учебная задача", "synthetic", False, True, "local"),
        ("Сложная учебная задача", "synthetic", True, True, "cloud"),
        ("Открытый текст", "public", True, True, "cloud"),
        ("Облако недоступно", "public", True, False, "local"),
    ]
    rows = []
    for name, classification, complex_task, cloud_available, expected in cases:
        actual = choose_backend(classification=classification, complex_task=complex_task,
                                cloud_available=cloud_available)
        rows.append({"case": name, "classification": classification, "complex_task": complex_task,
                     "cloud_available": cloud_available, "expected": expected, "actual": actual})
    dest = Path(__file__).resolve().parents[1] / "results/route_checks.json"
    dest.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    assert all(r["expected"] == r["actual"] for r in rows)
    print(f"Проверки маршрутизации: {len(rows)}/{len(rows)}")


if __name__ == "__main__":
    main()
