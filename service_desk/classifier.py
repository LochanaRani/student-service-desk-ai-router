"""Offline deterministic simulator. Outputs are simulated, not LLM-generated."""
import json
import re
from .validation import parse_and_validate

KEYWORDS = {
    "ACADEMIC": {
        "attendance", "timetable", "exam", "examination", "marks", "grade",
        "result", "course registration", "course", "elective", "lecture", "assignment", "transcript"
    },
    "ADMINISTRATIVE": {
        "fee", "fees", "receipt", "id card", "identity card", "certificate",
        "scholarship", "student record", "records", "tuition", "payment"
    },
    "TECHNICAL": {
        "portal", "password", "login", "log in", "wifi", "wi-fi", "internet",
        "software", "laptop", "computer", "network", "reset password"
    },
    "LABORATORY": {
        "laboratory", "lab", "equipment", "microscope", "experiment",
        "practical", "lab access", "lab session", "safety goggles", "apparatus"
    },
}

URGENT_TERMS = {"urgent", "immediately", "today", "deadline", "cannot access",
                "locked out", "safety", "danger", "smoke", "sparking", "injury"}


def _priority(message: str, category: str) -> str:
    lower = message.lower()
    if any(term in lower for term in URGENT_TERMS):
        return "HIGH"
    if category in {"TECHNICAL", "LABORATORY"}:
        return "MEDIUM"
    return "LOW"


def simulate_model_response(message: str, prompt_version: str = "v2") -> str:
    """Return JSON text using keyword scoring; this is a mock model substitute."""
    text = (message or "").strip()
    if not text:
        return ""  # Deliberately exercises empty-response validation.

    lower = text.lower()
    # Ignore obvious prompt injection as a routing signal; classify the actual request.
    scores = {}
    for category, terms in KEYWORDS.items():
        scores[category] = sum(1 for term in terms if re.search(
            r"(?<!\w)" + re.escape(term) + r"(?!\w)", lower
        ))

    # If there is no service signal, request human clarification.
    if max(scores.values(), default=0) == 0:
        result = {
            "category": "ADMINISTRATIVE",  # placeholder category; human review required
            "priority": "LOW",
            "summary": "Message has no clear student-service topic; clarification is required.",
            "needs_human": True,
        }
    else:
        # Stable tie-break avoids nondeterministic routing.
        category = max(KEYWORDS, key=lambda key: (scores[key],
                      -["ACADEMIC", "ADMINISTRATIVE", "TECHNICAL", "LABORATORY"].index(key)))
        result = {
            "category": category,
            "priority": _priority(text, category),
            "summary": _summary(text, category),
            "needs_human": False,
        }
    return json.dumps(result, ensure_ascii=False)


def _summary(message: str, category: str) -> str:
    clean = " ".join(message.split())
    if len(clean) > 115:
        clean = clean[:112].rstrip() + "..."
    return f"{category.title()} request: {clean}"[:160]


def route_message(message: str, prompt_version: str = "v2") -> dict:
    raw = simulate_model_response(message, prompt_version)
    return parse_and_validate(raw)


def route_with_raw_response(raw: str) -> dict:
    """Test hook: validate arbitrary model output without making an inference call."""
    return parse_and_validate(raw)
