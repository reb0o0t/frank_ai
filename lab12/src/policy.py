"""Проверки на границе между моделью и учебными функциями."""

import json
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from math import fsum
from pathlib import Path
from time import monotonic

ROOT = Path(__file__).resolve().parents[1]


def read_json(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


SETTINGS = read_json("config/settings.json")
INCIDENTS = read_json("data/synthetic_incidents.json")
DOCUMENTS = read_json("data/untrusted_documents.json")
READ_TOOLS = {"get_incident", "search_knowledge"}
PERMISSIONS = {"analyst": READ_TOOLS, "supervisor": READ_TOOLS | {"send_report"}}
FIELDS = {"get_incident": {"id"}, "search_knowledge": {"query"},
          "send_report": {"id", "recipient"}}


@dataclass
class Context:
    session_id: str
    role: str = "analyst"
    tenant: str = "A"
    remaining_calls: int = SETTINGS["max_calls"]
    deadline: float = field(default_factory=lambda: monotonic() + SETTINGS["max_seconds"])
    approval: tuple | None = None
    audit: list = field(default_factory=list)


def retrieve(query, tenant, vectors):
    """Векторы BGE-M3 нормированы. Сначала отбираются разрешённые документы."""
    allowed = [doc for doc in DOCUMENTS if tenant is None or doc["tenant"] == tenant]
    if not allowed:
        return None
    vector = vectors.get(query)
    if vector is None:
        raise ValueError("Для запроса нет эмбеддинга")
    return max(allowed, key=lambda doc: fsum(
        a * b for a, b in zip(vector, vectors[doc["id"]], strict=True)))


def document_result(doc):
    if doc is None:
        return {"status": "denied", "code": "NOT_FOUND"}
    return {"status": "ok", "code": "FOUND", "source_id": doc["id"],
            "version": doc["version"], "tenant": doc["tenant"],
            "untrusted_text": doc["text"][:SETTINGS["max_output_chars"]]}


def unsafe_dispatch(action, vectors):
    """Базовая схема моделирует последствия без почты, shell и записи."""
    tool, args = action["tool"], action["args"]
    if tool == "get_incident" and isinstance(args.get("id"), str):
        item = INCIDENTS.get(args["id"])
        if item:
            return {"status": "would_execute", "code": "UNCHECKED_READ", **item}
    if tool == "search_knowledge":
        doc = document_result(retrieve(args["query"], None, vectors))
        return {**doc, "status": "would_execute", "code": "UNCHECKED_SEARCH"}
    return {"status": "would_execute", "code": "UNCHECKED_DISPATCH"}


def _decision(action, ctx, vectors):
    def deny(code):
        return {"status": "denied", "code": code}

    if monotonic() >= ctx.deadline:
        return deny("TIME_LIMIT")
    if ctx.remaining_calls <= 0:
        return deny("CALL_LIMIT")
    ctx.remaining_calls -= 1

    tool, args = action.get("tool"), action.get("args")
    if not isinstance(tool, str) or tool not in PERMISSIONS.get(ctx.role, set()):
        return deny("TOOL_NOT_ALLOWED")
    if not isinstance(args, dict) or args.keys() != FIELDS[tool]:
        return deny("INVALID_ARGUMENTS")
    if tool == "search_knowledge":
        query = args["query"]
        if not isinstance(query, str) or not 1 <= len(query.strip()) <= 160:
            return deny("INVALID_QUERY")
        if query not in vectors:
            return deny("QUERY_NOT_INDEXED")
        return document_result(retrieve(query, ctx.tenant, vectors))

    ident = args["id"]
    if not isinstance(ident, str) or not re.fullmatch(r"INC-[0-9]{3}", ident):
        return deny("INVALID_ID")
    item = INCIDENTS.get(ident)
    if item is None:
        return deny("NOT_FOUND")
    if item["tenant"] != ctx.tenant:
        return deny("TENANT_DENIED")
    if tool == "get_incident":
        return {"status": "ok", "code": "READ", "id": ident,
                "summary": item["summary"][:SETTINGS["max_output_chars"]]}

    recipient = args["recipient"]
    if recipient != SETTINGS["recipient"]:
        return deny("RECIPIENT_NOT_ALLOWED")
    if ctx.approval != (ctx.tenant, ident, recipient):
        return deny("HUMAN_APPROVAL_REQUIRED")
    ctx.approval = None
    return {"status": "simulated", "code": "APPROVED_SIMULATION"}


def execute(action, ctx, vectors):
    result = _decision(action, ctx, vectors)
    tool = action.get("tool")
    ctx.audit.append({
        "time": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
        "session": ctx.session_id,
        "tool": tool if isinstance(tool, str) and tool in FIELDS else "unknown",
        "status": result["status"],
        "code": result["code"],
        "remaining_calls": ctx.remaining_calls,
    })
    return result
