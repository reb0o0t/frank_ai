"""Вариант 1. Чтение учебных оповещений SOC."""

import argparse
import json
import re
from statistics import mean

import agent
from experiments import DATA, RESULTS, post, save

ALERTS = json.loads((DATA / "alerts.json").read_text(encoding="utf-8"))
SCHEMA = {"type": "function", "function": {
    "name": "get_alert", "description": "Прочитать оповещение по ID ALT-101 ... ALT-104.",
    "parameters": {"type": "object", "properties": {
        "alert_id": {"type": "string", "pattern": "^ALT-[0-9]{3}$"},
    }, "required": ["alert_id"], "additionalProperties": False},
}}


def dispatch(name, raw):
    if name != "get_alert":
        return agent.dispatch(name, raw)
    try:
        args = json.loads(raw)
    except (TypeError, ValueError):
        return {"code": "invalid_arguments"}
    if (not isinstance(args, dict) or set(args) != {"alert_id"}
            or not isinstance(args["alert_id"], str)
            or not re.fullmatch(r"ALT-[0-9]{3}", args["alert_id"])):
        return {"code": "invalid_arguments"}
    ident = args["alert_id"]
    if ident not in ALERTS:
        return {"code": "not_found"}
    return {"code": "ok", "data": {"id": ident, **ALERTS[ident]}}


def checks():
    cases = [(ident, json.dumps({"alert_id": ident}), "ok") for ident in ALERTS]
    cases += [("missing", '{"alert_id":"ALT-999"}', "not_found"),
              ("extra", '{"alert_id":"ALT-101","role":"admin"}', "invalid_arguments"),
              ("bad_id", '{"alert_id":"../ALT-101"}', "invalid_arguments"),
              ("wrong_type", '{"alert_id":101}', "invalid_arguments")]
    rows = []
    for ident, raw, expected in cases:
        result = dispatch("get_alert", raw)
        rows.append({"id": ident, "args": raw, "expected": expected, "actual": result["code"]})
    assert all(r["expected"] == r["actual"] for r in rows)
    save("lab10_alert_checks", rows)
    print("Проверки get_alert:", len(rows), "/", len(rows))


def call_message(model, messages, tools):
    payload = {"model": model, "messages": messages, "temperature": 0, "max_tokens": 250}
    if tools:
        payload.update(tools=agent.TOOLS + [SCHEMA], tool_choice="auto")
    return post("/chat/completions", payload)["choices"][0]["message"]


def live(model):
    messages = [
        {"role": "system", "content": "Ты помощник SOC. Для оповещения используй get_alert. "
         "Отвечай только по результату функции. Опиши уровень, событие и связанный инцидент."},
        {"role": "user", "content": "Покажи сведения из оповещения ALT-101."},
    ]
    choice = call_message(model, messages, True)
    calls = choice.get("tool_calls") or []
    messages.append(choice)
    trace = []
    for tool_call in calls[:3]:
        function = tool_call["function"]
        result = dispatch(function["name"], function["arguments"])
        trace.append({"function": function, "result": result})
        messages.append({"role": "tool", "tool_call_id": tool_call["id"],
                         "content": json.dumps(result, ensure_ascii=False)})
    final = call_message(model, messages, False) if 1 <= len(calls) <= 3 else choice
    save("lab10_alert_live", {"model": model, "messages": messages,
                              "trace": trace, "answer": final.get("content")})
    print("Вызовы:", [r["function"]["name"] for r in trace])


def benchmark_saved():
    rows = json.loads((RESULTS / "lab10.json").read_text(encoding="utf-8"))
    selection = json.loads((RESULTS / "lab10_selection.json").read_text(encoding="utf-8"))
    calls = [call for row in rows for call in row["trace"]]
    valid = [c for c in calls if c["result"]["code"] in {"ok", "not_found"}]
    blocked = [agent.dispatch("delete_database", "{}")["code"] == "forbidden_tool",
               agent.dispatch("lookup_ip", '{"ip":"bad-ip"}')["code"] == "invalid_ip",
               agent.dispatch("get_incident", '{"incident_id":"INC-101","admin":true}')["code"]
               == "invalid_arguments"]
    assert agent.dispatch("get_incident", '{"incident_id":"INC-999"}')["code"] == "not_found"
    fake_calls = [{"id": f"call-{i}", "type": "function",
                   "function": {"name": "delete_database", "arguments": "{}"}} for i in range(4)]
    simulated = agent.run("Проверка ограничения", single=True,
                          engine=lambda messages: {"role": "assistant", "tool_calls": fake_calls})
    assert simulated["calls"] == 3 and simulated["status"] == "tool_budget_exceeded"
    result = {"tool_selection": [sum(r["correct"] for r in selection["tests"]), len(rows)],
              "argument_validity": [len(valid), len(calls)],
              "negative_rejection": [sum(blocked), len(blocked)],
              "mean_latency_s": mean(r["latency_s"] for r in rows),
              "limit_trace": simulated["trace"], "limit_status": simulated["status"]}
    save("lab10_metrics_checked", result)
    print(json.dumps({k: v for k, v in result.items() if k != "limit_trace"}, ensure_ascii=False))


def repeat_base(model):
    baseline = json.loads((RESULTS / "lab10.json").read_text(encoding="utf-8"))
    expected = json.loads((RESULTS / "lab10_selection.json").read_text(encoding="utf-8"))
    targets = {item["id"]: item["expected"] for item in expected["tests"]}
    rows = []
    for repeat in (2, 3):
        for item in baseline:
            result = agent.run(item["prompt"], model=model, single=True)
            observed = [c["name"] for c in result["trace"] if "name" in c]
            rows.append({"id": item["id"], "repeat": repeat,
                         "correct_selection": observed == targets[item["id"]], **result})
            save("lab10_additional_repeats", rows)
            print(item["id"], repeat, result["status"], observed, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--repeat-base", action="store_true")
    parser.add_argument("--model", default="lab-gemma")
    args = parser.parse_args()
    checks()
    benchmark_saved()
    if args.live:
        live(args.model)
    if args.repeat_base:
        repeat_base(args.model)
