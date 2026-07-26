"""Deterministic outfit scoring.

No LLM, no ML — pure functions of product attributes and the request.
Each function returns 0..1. This module is what a future LLM reranker
consumes (via the assembled OutfitResult), not something an LLM replaces.
"""

import colorsys

from app.models import Product

OCCASION_FORMALITY: dict[str, int] = {
    "casual": 1,
    "weekend": 1,
    "office": 3,
    "festive": 4,
    "wedding": 5,
    "formal": 5,
}

WEIGHTS = {
    "occasion": 0.30,
    "color": 0.30,
    "budget": 0.20,
    "formality": 0.20,
}


def occasion_score(items: list[Product], occasion: str) -> float:
    if not items:
        return 0.0
    matches = sum(1 for p in items if occasion in p.occasion_tags)
    return matches / len(items)


def _hex_to_hsl(hex_color: str) -> tuple[float, float, float]:
    hex_color = hex_color.lstrip("#")
    r, g, b = (int(hex_color[i : i + 2], 16) / 255 for i in (0, 2, 4))
    h, lightness, s = colorsys.rgb_to_hls(r, g, b)
    return h * 360, s, lightness


def color_harmony_score(items: list[Product], preferred_colors: list[str]) -> float:
    if not items:
        return 0.0

    hsls = [_hex_to_hsl(p.primary_color_hex) for p in items]
    # Neutrals (low saturation) are excluded from hue-spread math — a gray
    # or off-white pairs with anything, so it shouldn't count against harmony.
    hues = [h for h, s, _ in hsls if s >= 0.15]

    if len(hues) <= 1:
        harmony = 1.0
    else:
        max_spread = 0.0
        for i in range(len(hues)):
            for j in range(i + 1, len(hues)):
                diff = abs(hues[i] - hues[j])
                diff = min(diff, 360 - diff)
                max_spread = max(max_spread, diff)
        # 0deg (monochrome/analogous) and 180deg (complementary) are both
        # good; 90deg (neither) is the worst point.
        nearest_ideal = min(max_spread, abs(180 - max_spread))
        harmony = max(0.0, 1 - nearest_ideal / 90)

    if not preferred_colors:
        return harmony

    normalized_prefs = [c.lower() for c in preferred_colors]

    def matches_preference(p: Product) -> bool:
        if p.primary_color_hex.lower() in normalized_prefs:
            return True
        return any(pref in p.primary_color_name.lower() for pref in normalized_prefs)

    preference_fraction = sum(1 for p in items if matches_preference(p)) / len(items)
    return 0.75 * harmony + 0.25 * preference_fraction


def budget_score(total_price_inr: int, budget_min: int, budget_max: int) -> float:
    if budget_min <= total_price_inr <= budget_max:
        return 1.0
    if total_price_inr > budget_max:
        return max(0.0, 1 - (total_price_inr - budget_max) / budget_max)
    # Under budget_min is penalized more gently than going over — an
    # outfit that's cheaper than asked for is a much smaller problem
    # than one the user can't afford.
    return max(0.0, 1 - (budget_min - total_price_inr) / budget_min * 0.5)


def formality_score(items: list[Product], target: int) -> float:
    if not items:
        return 0.0
    deviations = [abs(p.formality_score - target) for p in items]
    avg_deviation = sum(deviations) / len(deviations)
    return max(0.0, 1 - avg_deviation / 4)


def average_saturation(items: list[Product]) -> float:
    """Used only to re-rank near-ties for the "more colorful" refinement
    action — not part of the core weighted score, so it can't silently
    change how the standard top-3 recommendations are ranked."""
    if not items:
        return 0.0
    saturations = [_hex_to_hsl(p.primary_color_hex)[1] for p in items]
    return sum(saturations) / len(saturations)


def average_formality(items: list[Product]) -> float:
    """Used only by the dressier/more_casual refinement actions to
    guarantee a real shift relative to the current outfit — see
    engine.refine_outfit."""
    if not items:
        return 0.0
    return sum(p.formality_score for p in items) / len(items)


def score_outfit(
    items: list[Product],
    *,
    occasion: str,
    budget_min: int,
    budget_max: int,
    preferred_colors: list[str],
    formality_target: int,
) -> dict[str, float]:
    total_price = sum(p.price_inr for p in items)

    breakdown = {
        "occasion": round(occasion_score(items, occasion), 3),
        "color": round(color_harmony_score(items, preferred_colors), 3),
        "budget": round(budget_score(total_price, budget_min, budget_max), 3),
        "formality": round(formality_score(items, formality_target), 3),
    }
    overall = sum(breakdown[k] * WEIGHTS[k] for k in WEIGHTS)
    breakdown["overall"] = round(overall, 3)
    return breakdown
