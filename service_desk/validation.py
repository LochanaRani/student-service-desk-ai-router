"""Strict JSON parsing and output validation using only the Python standard library."""
import json
from typing import Any

ALLOWED_CATEGORIES = {"ACADEMIC", "ADMINISTRATIVE", "TECHNICAL", "LABORATORY"}
ALLOWED_PRIORITIES = {"LOW", "MEDIUM", "HIGH"}
REQUIRED_KEYS = {"category", "priority", "summary", "needs_human"}


class OutputValidationError(ValueError):
    """Raised when model/simulator output violates the JSON contract."""


def parse_and_validate(raw: str) -> dict:
    if not isinstance(raw, str) or not raw.strip():
        raise OutputValidationError("Empty response: expected a non-empty JSON string.")

    try:
        # Reject NaN/Infinity, which Python's json module otherwise accepts.
        def reject_constant(value):
            raise OutputValidationError(f"Invalid JSON constant: {value}")
        payload = json.loads(raw, parse_constant=reject_constant)
    except OutputValidationError:
        raise
    except (json.JSONDecodeError, TypeError) as exc:
        raise OutputValidationError(f"Malformed JSON: {exc.msg if hasattr(exc, 'msg') else exc}") from exc

    if not isinstance(payload, dict):
        raise OutputValidationError("Top-level JSON value must be an object.")

    keys = set(payload.keys())
    if keys != REQUIRED_KEYS:
        missing = sorted(REQUIRED_KEYS - keys)
        extra = sorted(keys - REQUIRED_KEYS)
        raise OutputValidationError(f"Schema keys mismatch. Missing={missing}; extra={extra}.")

    if payload["category"] not in ALLOWED_CATEGORIES:
        raise OutputValidationError(f"Invalid category: {payload['category']!r}.")

    if payload["priority"] not in ALLOWED_PRIORITIES:
        raise OutputValidationError(f"Invalid priority: {payload['priority']!r}.")

    if not isinstance(payload["summary"], str) or not payload["summary"].strip():
        raise OutputValidationError("Summary must be a non-empty string.")
    if len(payload["summary"].strip()) > 160:
        raise OutputValidationError("Summary must be at most 160 characters.")

    if not isinstance(payload["needs_human"], bool):
        raise OutputValidationError("needs_human must be a JSON boolean.")

    return payload
