"""Deterministic fallback for prompt parsing and rationale generation.

This is what runs when OPENAI_API_KEY is unset or the LLM call fails. It's
a real, permanent path — not a test double — so the product works with
zero AI configuration, degraded but honest about it (see llm_used in the
response).
"""

import re

from app.integrations.llm.base import OutfitDict
from app.schemas.style import ALLOWED_OCCASIONS, LLMParsedBrief

OCCASION_SYNONYMS: dict[str, list[str]] = {
    "wedding": ["wedding", "shaadi", "reception", "sangeet"],
    "festive": ["festive", "diwali", "festival", "celebration"],
    "office": ["office", "work", "meeting", "interview"],
    "formal": ["formal", "black tie", "gala"],
    "weekend": ["weekend", "brunch", "hangout"],
    "casual": ["casual", "everyday", "day out"],
}

COLOR_VOCABULARY = [
    "olive", "slate blue", "off-white", "charcoal", "rust", "sage",
    "burgundy", "sand", "ink navy", "camel", "black", "white", "navy",
    "blue", "green", "red", "beige", "brown", "gray", "grey", "pink",
]

STYLE_KEYWORD_VOCABULARY = [
    "minimal", "boho", "classic", "edgy", "beach", "vintage", "sporty",
    "elegant", "streetwear", "preppy",
]

GENDER_SYNONYMS = {
    "men": ["men", "man", "male", "guy", "groom"],
    "women": ["women", "woman", "female", "girl", "bride"],
    "unisex": ["unisex"],
}

DEFAULT_BUDGET_MAX = 6000

# Matches "under 6000", "under ₹6,000", "₹6000", "rs 6000", "budget of 6000"
BUDGET_PATTERN = re.compile(
    r"(?:under|below|within|budget\s+of|₹|rs\.?|inr)\s*₹?\s*([\d,]{3,})",
    re.IGNORECASE,
)


def fallback_parse(prompt: str) -> LLMParsedBrief:
    text = prompt.lower()
    missing: list[str] = []

    occasion = None
    for canonical, synonyms in OCCASION_SYNONYMS.items():
        if any(s in text for s in synonyms):
            occasion = canonical
            break
    if occasion is None:
        occasion = "casual"
        missing.append("occasion")

    budget_match = BUDGET_PATTERN.search(text)
    if budget_match:
        budget_max = int(budget_match.group(1).replace(",", ""))
    else:
        budget_max = DEFAULT_BUDGET_MAX
        missing.append("budget")

    gender = None
    for canonical, synonyms in GENDER_SYNONYMS.items():
        if any(re.search(rf"\b{re.escape(s)}\b", text) for s in synonyms):
            gender = canonical
            break

    preferred_colors = [c for c in COLOR_VOCABULARY if c in text]
    style_keywords = [k for k in STYLE_KEYWORD_VOCABULARY if k in text]

    return LLMParsedBrief(
        occasion=occasion if occasion in ALLOWED_OCCASIONS else "casual",
        budget_max=budget_max,
        gender=gender,
        preferred_colors=preferred_colors,
        style_keywords=style_keywords,
        missing_fields=missing,
    )


def fallback_rationale(*, occasion: str, outfit: OutfitDict) -> str:
    items = outfit["items"]
    breakdown = outfit["score_breakdown"]
    top_dimension = max(breakdown, key=lambda k: breakdown[k])

    colors = ", ".join(dict.fromkeys(i["primary_color_name"] for i in items))
    dimension_phrase = {
        "occasion": f"fits a {occasion} occasion well",
        "color": "the colors work well together",
        "budget": "it lands comfortably within budget",
        "formality": f"the formality level suits {occasion}",
    }.get(top_dimension, "it's a solid overall match")

    return f"Built around {colors} — {dimension_phrase}."
