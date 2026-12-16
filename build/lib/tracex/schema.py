"""Validation and normalization of TRACE-X evidence events."""
import ipaddress
from datetime import datetime, timezone


def _text(value: object, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"'{field}' must be a non-empty string")
    return value.strip()


def _entity(entity: object) -> dict:
    if not isinstance(entity, dict) or not {"type", "value"} <= entity.keys():
        raise ValueError("Each entity must contain 'type' and 'value'")
    kind = _text(entity["type"], "type").lower()
    value = _text(entity["value"], "value")
    if ":" in kind:
        raise ValueError("Entity 'type' must not contain ':'")
    if kind == "ip":
        value = str(ipaddress.ip_address(value))
    elif kind == "domain":
        value = value.lower().rstrip(".")
    return {"type": kind, "value": value}


def validate_event(event: dict) -> dict:
    """Return a normalized copy of the event, or raise ValueError."""
    if not isinstance(event, dict):
        raise ValueError("Each event must be a JSON object")
    required = {"event_id", "timestamp", "event_type", "entities", "source_id"}
    missing = required - event.keys()
    if missing:
        raise ValueError(f"Missing required fields: {', '.join(sorted(missing))}")
    if not isinstance(event["entities"], list):
        raise ValueError("'entities' must be a list")

    raw = _text(event["timestamp"], "timestamp")
    if raw.endswith(("Z", "z")):
        raw = raw[:-1] + "+00:00"
    parsed = datetime.fromisoformat(raw)
    # Timestamps without an offset are read as UTC, and marked as such.
    assumed = parsed.tzinfo is None
    if assumed:
        parsed = parsed.replace(tzinfo=timezone.utc)

    return {
        **event,
        "event_id": _text(event["event_id"], "event_id"),
        "event_type": _text(event["event_type"], "event_type"),
        "source_id": _text(event["source_id"], "source_id"),
        "timestamp": parsed.astimezone(timezone.utc).isoformat(),
        "timezone_assumed": assumed,
        "entities": [_entity(e) for e in event["entities"]],
    }
