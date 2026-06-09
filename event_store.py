"""
event_store.py — JSON file-based event CRUD with time/quadrant filtering.

JSON Schema for each event:
    id          str   — UUID
    title       str   — event name
    description str   — optional details
    deadline    str   — ISO datetime (e.g. "2026-06-15T17:00:00")
    importance  int   — 1–10 (10 = most important)
    quadrant    str   — "Q1"(urgent+important) | "Q2"(important,not urgent)
                        | "Q3"(urgent,not important) | "Q4"(neither)
    status      str   — "todo" | "doing" | "done"
    source      str   — "chat" | "form" | "batch" | "manual"
    created_at  str   — ISO datetime
    updated_at  str   — ISO datetime
"""

import json
import os
import uuid
from datetime import datetime, timezone, timedelta

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
DATA_FILE = os.path.join(DATA_DIR, "events.json")

# ── helpers ──────────────────────────────────────────────────────────────

def _now_iso():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _compute_quadrant(deadline_iso: str, importance: int) -> str:
    """Determine quadrant from deadline proximity + importance."""
    try:
        dt = datetime.fromisoformat(deadline_iso)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        delta = dt - datetime.now(timezone.utc)
    except Exception:
        # fallback: treat as Q4 if we can't parse
        return "Q4"

    urgent = delta.total_seconds() <= 5 * 24 * 3600  # within 5 days = urgent
    important = importance >= 6                       # ≥6 = important

    if urgent and important:
        return "Q1"
    if important and not urgent:
        return "Q2"
    if urgent and not important:
        return "Q3"
    return "Q4"


# ── data IO ──────────────────────────────────────────────────────────────

def _ensure_file():
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump([], f)


def _read() -> list[dict]:
    _ensure_file()
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if not isinstance(data, list):
                return []
            return data
    except (json.JSONDecodeError, FileNotFoundError):
        return []


def _write(events: list[dict]):
    _ensure_file()
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(events, f, ensure_ascii=False, indent=2)


# ── public API ──────────────────────────────────────────────────────────

def get_all() -> list[dict]:
    """Return all events, sorted by deadline ascending."""
    events = _read()
    events.sort(key=lambda e: e.get("deadline", ""))
    return events


def get_by_id(event_id: str) -> dict | None:
    for e in _read():
        if e["id"] == event_id:
            return e
    return None


def create(
    title: str,
    deadline: str,
    importance: int = 5,
    description: str = "",
    source: str = "manual",
    status: str = "todo",
) -> dict:
    now = _now_iso()
    event = {
        "id": uuid.uuid4().hex[:12],
        "title": title,
        "description": description,
        "deadline": deadline,
        "importance": min(max(importance, 1), 10),
        "quadrant": _compute_quadrant(deadline, importance),
        "status": status,
        "source": source,
        "created_at": now,
        "updated_at": now,
    }
    events = _read()
    events.append(event)
    _write(events)
    return event


def update(event_id: str, fields: dict) -> dict | None:
    """Update partial fields of an event. Recompute quadrant if deadline/importance changed."""
    events = _read()
    for e in events:
        if e["id"] == event_id:
            for k, v in fields.items():
                if k in ("id", "created_at"):
                    continue
                e[k] = v
            # recompute quadrant if deadline or importance changed
            if "deadline" in fields or "importance" in fields:
                e["quadrant"] = _compute_quadrant(e["deadline"], e["importance"])
            e["updated_at"] = _now_iso()
            _write(events)
            return e
    return None


def delete(event_id: str) -> bool:
    events = _read()
    new_events = [e for e in events if e["id"] != event_id]
    if len(new_events) == len(events):
        return False
    _write(new_events)
    return True


def batch_create(entries: list[dict]) -> list[dict]:
    """Create multiple events at once. Each dict must have at least 'title' + 'deadline'."""
    results = []
    for entry in entries:
        results.append(
            create(
                title=entry.get("title", "Untitled"),
                deadline=entry.get("deadline", _now_iso()),
                importance=entry.get("importance", 5),
                description=entry.get("description", ""),
                source=entry.get("source", "batch"),
            )
        )
    return results


def query(**filters) -> list[dict]:
    """Filter events by any field (e.g. quadrant='Q2', status='todo')."""
    events = _read()
    for field, value in filters.items():
        if value is not None:
            events = [e for e in events if e.get(field) == value]
    events.sort(key=lambda e: e.get("deadline", ""))
    return events
