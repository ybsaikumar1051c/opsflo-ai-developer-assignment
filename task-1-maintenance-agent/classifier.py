"""Complaint classification and priority assignment.

Primary path: an LLM (Gemini) constrained to the Classification schema.
Fallback: keyword rules, used when the LLM is unavailable so that a complaint
is never lost. Each record states which path produced it.
"""

import logging
import os
import re
import time

from google import genai
from google.genai import types

from models import Category, Classification, Priority
from prompt import SYSTEM_PROMPT, build_user_prompt

logger = logging.getLogger(__name__)

DEFAULT_MODEL = "gemini-3.5-flash-lite"
MAX_ATTEMPTS = 3
REQUEST_TIMEOUT_MS = 30_000

# Checked in order: a complaint naming a sensor is a Sensor issue even if it also
# mentions another component ("temperature sensor on the motor").
CATEGORY_KEYWORDS = [
    (Category.SENSOR, ["sensor", "gauge", "reading", "readings", "calibration", "thermocouple"]),
    (Category.ELECTRICAL, ["wiring", "wire", "wires", "electrical", "fuse", "breaker", "voltage",
                           "short circuit", "spark", "sparks", "sparking", "burning smell",
                           "motor is overheating", "power supply"]),
    (Category.MECHANICAL, ["belt", "bearing", "bearings", "gear", "gears", "gearbox", "roller",
                           "rollers", "pump", "valve", "leak", "leaking", "vibration", "vibrating",
                           "jam", "jammed", "noise", "noises", "grinding"]),
]
HIGH_KEYWORDS = ["stopped", "not working", "shut down", "fire", "smoke", "spark", "sparks",
                 "sparking", "burning", "overheating", "shock", "wiring", "short circuit",
                 "injury", "emergency"]
LOW_KEYWORDS = ["minor", "slight", "slightly", "cosmetic", "routine", "paint", "label"]


def _contains(text: str, keywords: list[str]) -> bool:
    """Whole-word match, so 'wire' does not match 'wireless'."""
    return any(re.search(rf"\b{re.escape(word)}\b", text) for word in keywords)


def classify_with_rules(complaint: str) -> Classification:
    text = complaint.lower()
    category = next(
        (cat for cat, words in CATEGORY_KEYWORDS if _contains(text, words)), Category.UNKNOWN
    )
    if _contains(text, HIGH_KEYWORDS):
        priority = Priority.HIGH
    elif _contains(text, LOW_KEYWORDS):
        priority = Priority.LOW
    else:
        priority = Priority.MEDIUM
    return Classification(
        category=category,
        priority=priority,
        explanation="Classified by keyword rules because the LLM was not used.",
    )


def classify_with_llm(complaint: str, client: genai.Client) -> Classification:
    """Call the LLM, retrying on API errors and on output that fails validation."""
    model = os.getenv("LLM_MODEL") or DEFAULT_MODEL
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            response = client.models.generate_content(
                model=model,
                contents=build_user_prompt(complaint),
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    response_mime_type="application/json",
                    response_schema=Classification,
                    temperature=0,
                ),
            )
            # Validate ourselves rather than trusting the provider's schema support.
            return Classification.model_validate_json(response.text or "")
        except Exception as error:
            # 4xx errors other than rate limiting (bad key, bad model) will not
            # succeed on a retry.
            code = getattr(error, "code", None)
            permanent = isinstance(code, int) and 400 <= code < 500 and code != 429
            if permanent or attempt == MAX_ATTEMPTS:
                raise
            logger.info("LLM attempt %d failed (%s); retrying", attempt, type(error).__name__)
            time.sleep(2**attempt)
    raise AssertionError("unreachable")


def classify(complaint: str, use_llm: bool = True) -> tuple[Classification, str]:
    """Return the classification and the method used ("llm" or "rules")."""
    if not use_llm:
        return classify_with_rules(complaint), "rules"

    api_key = os.getenv("LLM_API_KEY")
    if not api_key:
        logger.warning("LLM_API_KEY is not set; using keyword rules")
        return classify_with_rules(complaint), "rules"

    try:
        client = genai.Client(
            api_key=api_key, http_options=types.HttpOptions(timeout=REQUEST_TIMEOUT_MS)
        )
        return classify_with_llm(complaint, client), "llm"
    except Exception as error:
        reason = getattr(error, "code", None) or type(error).__name__
        logger.warning("LLM unavailable (%s); using keyword rules", reason)
        return classify_with_rules(complaint), "rules"
