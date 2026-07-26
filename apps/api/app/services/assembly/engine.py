"""Deterministic outfit assembly: combine candidates, score, rank.

No LLM anywhere in this module. `_assemble` is the shared core used by both
the initial top-3 build (all slots free) and refinement (some slots locked
to their current item) — one algorithm, not two, per the sprint requirement
to reuse rather than duplicate.
"""

from collections.abc import Callable
from itertools import product as cartesian_product
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Product
from app.repositories.catalog import get_products_by_ids, list_candidates_by_slot
from app.services.scoring.heuristics import (
    OCCASION_FORMALITY,
    average_formality,
    average_saturation,
    score_outfit,
)

TOP_N = 3
MAX_ACCESSORY_CANDIDATES = 20
CORE_SLOTS = ["top", "bottom", "footwear"]
ALL_SLOTS = [*CORE_SLOTS, "accessory"]


class AssembledOutfit:
    def __init__(self, items: list[Product], breakdown: dict[str, float]) -> None:
        self.items = items
        self.breakdown = breakdown
        self.total_price_inr = sum(p.price_inr for p in items)


def _assemble(
    candidate_lists: dict[str, list[Product]],
    *,
    occasion: str,
    budget_min: int,
    budget_max: int,
    preferred_colors: list[str],
    formality_target: int,
) -> list[AssembledOutfit]:
    """Score every combination across CORE_SLOTS, best first. Each entry in
    candidate_lists is either the full candidate pool for a free slot, or a
    single-item list ([current_product]) for a locked slot."""
    scored: list[AssembledOutfit] = []
    for combo in cartesian_product(*(candidate_lists[s] for s in CORE_SLOTS)):
        breakdown = score_outfit(
            list(combo),
            occasion=occasion,
            budget_min=budget_min,
            budget_max=budget_max,
            preferred_colors=preferred_colors,
            formality_target=formality_target,
        )
        scored.append(AssembledOutfit(list(combo), breakdown))

    scored.sort(key=lambda o: o.breakdown["overall"], reverse=True)
    return scored


def _select_matching(
    scored: list[AssembledOutfit], predicate: Callable[[AssembledOutfit], bool]
) -> tuple[AssembledOutfit, bool]:
    """Return the best-scoring outfit satisfying predicate, or the global
    best with matched=False if nothing qualifies. `scored` is already
    sorted by overall score descending."""
    for outfit in scored:
        if predicate(outfit):
            return outfit, True
    return scored[0], False


def _pick_diverse(scored: list[AssembledOutfit], n: int) -> list[AssembledOutfit]:
    """Take the top N, skipping any outfit that reuses the exact same top
    product as one already picked — avoids three near-identical results."""
    picked: list[AssembledOutfit] = []
    used_top_ids = set()
    for outfit in scored:
        top_id = outfit.items[0].id
        if top_id in used_top_ids and len(picked) < len(scored):
            continue
        picked.append(outfit)
        used_top_ids.add(top_id)
        if len(picked) == n:
            break
    return picked


def _best_accessory(
    core_items: list[Product],
    accessories: list[Product],
    *,
    occasion: str,
    budget_min: int,
    budget_max: int,
    preferred_colors: list[str],
    formality_target: int,
) -> Product | None:
    best: tuple[float, Product] | None = None
    for accessory in accessories:
        breakdown = score_outfit(
            [*core_items, accessory],
            occasion=occasion,
            budget_min=budget_min,
            budget_max=budget_max,
            preferred_colors=preferred_colors,
            formality_target=formality_target,
        )
        if best is None or breakdown["overall"] > best[0]:
            best = (breakdown["overall"], accessory)
    return best[1] if best else None


def _rescore(
    outfit: AssembledOutfit,
    *,
    occasion: str,
    budget_min: int,
    budget_max: int,
    preferred_colors: list[str],
    formality_target: int,
) -> None:
    outfit.breakdown = score_outfit(
        outfit.items,
        occasion=occasion,
        budget_min=budget_min,
        budget_max=budget_max,
        preferred_colors=preferred_colors,
        formality_target=formality_target,
    )
    outfit.total_price_inr = sum(p.price_inr for p in outfit.items)


async def build_recommendations(
    db: AsyncSession,
    *,
    occasion: str,
    budget_min: int,
    budget_max: int,
    gender: str | None,
    preferred_colors: list[str],
) -> tuple[list[AssembledOutfit], str | None]:
    candidate_lists = {
        slot: await list_candidates_by_slot(db, slot=slot, gender=gender)
        for slot in CORE_SLOTS
    }
    accessories = await list_candidates_by_slot(db, slot="accessory", gender=gender)

    missing = [slot for slot in CORE_SLOTS if not candidate_lists[slot]]
    if missing:
        return [], f"No products available for: {', '.join(missing)}."

    formality_target = OCCASION_FORMALITY.get(occasion, 3)
    scored = _assemble(
        candidate_lists,
        occasion=occasion,
        budget_min=budget_min,
        budget_max=budget_max,
        preferred_colors=preferred_colors,
        formality_target=formality_target,
    )
    top_outfits = _pick_diverse(scored, TOP_N)

    if accessories:
        for outfit in top_outfits:
            best_accessory = _best_accessory(
                outfit.items,
                accessories[:MAX_ACCESSORY_CANDIDATES],
                occasion=occasion,
                budget_min=budget_min,
                budget_max=budget_max,
                preferred_colors=preferred_colors,
                formality_target=formality_target,
            )
            if best_accessory is not None:
                outfit.items.append(best_accessory)
                _rescore(
                    outfit,
                    occasion=occasion,
                    budget_min=budget_min,
                    budget_max=budget_max,
                    preferred_colors=preferred_colors,
                    formality_target=formality_target,
                )

    message = None
    if not top_outfits:
        message = "No combinations could be assembled from the current catalog."

    return top_outfits, message


async def refine_outfit(
    db: AsyncSession,
    *,
    occasion: str,
    budget_min: int,
    budget_max: int,
    gender: str | None,
    preferred_colors: list[str],
    current_item_ids: dict[str, UUID | None],
    locked_slots: set[str],
    action: str,
    swap_slot: str | None,
) -> tuple[AssembledOutfit | None, str | None]:
    """Regenerate a single outfit around a set of locked slots. Reuses
    `_assemble`, the same core the initial top-3 build uses — this is not
    a second scoring/assembly implementation."""
    current_ids = [v for v in current_item_ids.values() if v is not None]
    current_products = await get_products_by_ids(db, current_ids)

    missing_current = [
        slot
        for slot in CORE_SLOTS
        if current_item_ids.get(slot) and current_item_ids[slot] not in current_products
    ]
    if missing_current:
        return None, f"Current item(s) no longer exist: {', '.join(missing_current)}."

    formality_target = OCCASION_FORMALITY.get(occasion, 3)
    if action == "dressier":
        formality_target = min(5, formality_target + 1)
    elif action == "more_casual":
        formality_target = max(1, formality_target - 1)

    current_core_items = []
    for s in CORE_SLOTS:
        item_id = current_item_ids.get(s)
        if item_id is not None and item_id in current_products:
            current_core_items.append(current_products[item_id])
    current_core_total = sum(p.price_inr for p in current_core_items)
    current_avg_formality = average_formality(current_core_items)
    current_avg_saturation = average_saturation(current_core_items)

    effective_budget_min = budget_min
    effective_budget_max = budget_max
    if action == "cheaper":
        current_total = sum(
            current_products[pid].price_inr
            for pid in current_item_ids.values()
            if pid is not None
        )
        effective_budget_max = max(500, int(current_total * 0.8))
        effective_budget_min = 0

    free_core_slots = set()
    if action == "swap":
        if swap_slot is None:
            return None, "swap_slot is required for the swap action."
        free_core_slots = {swap_slot} & set(CORE_SLOTS)
    else:
        free_core_slots = set(CORE_SLOTS) - locked_slots

    candidate_lists: dict[str, list[Product]] = {}
    for slot in CORE_SLOTS:
        current_id = current_item_ids.get(slot)
        if slot in free_core_slots:
            pool = await list_candidates_by_slot(db, slot=slot, gender=gender)
            if action == "swap" and current_id is not None:
                pool = [p for p in pool if p.id != current_id]
            if not pool:
                return None, f"No alternative products available for: {slot}."
            candidate_lists[slot] = pool
        else:
            if current_id is None or current_id not in current_products:
                return None, f"Missing current item for locked slot: {slot}."
            candidate_lists[slot] = [current_products[current_id]]

    scored = _assemble(
        candidate_lists,
        occasion=occasion,
        budget_min=effective_budget_min,
        budget_max=effective_budget_max,
        preferred_colors=preferred_colors,
        formality_target=formality_target,
    )
    if not scored:
        return None, "No combinations could be assembled."

    guarantee_message = None
    if action == "cheaper":
        best, matched = _select_matching(
            scored, lambda o: o.total_price_inr < current_core_total
        )
        if not matched:
            guarantee_message = "No cheaper alternative available in the catalog."
    elif action == "dressier":
        best, matched = _select_matching(
            scored, lambda o: average_formality(o.items) > current_avg_formality
        )
        if not matched:
            guarantee_message = "No dressier alternative available in the catalog."
    elif action == "more_casual":
        best, matched = _select_matching(
            scored, lambda o: average_formality(o.items) < current_avg_formality
        )
        if not matched:
            guarantee_message = "No more-casual alternative available in the catalog."
    elif action == "more_colorful":
        best, matched = _select_matching(
            scored, lambda o: average_saturation(o.items) > current_avg_saturation
        )
        if not matched:
            guarantee_message = "No more colorful alternative available in the catalog."
    else:
        best = scored[0]

    # Accessory: locked (or swap targeting a different slot) keeps the
    # current one as-is; free means re-pick the best fit.
    accessory_free = (
        (action == "swap" and swap_slot == "accessory")
        or (action != "swap" and "accessory" not in locked_slots)
    )
    current_accessory_id = current_item_ids.get("accessory")

    if accessory_free:
        accessories = await list_candidates_by_slot(db, slot="accessory", gender=gender)
        if action == "swap" and current_accessory_id is not None:
            accessories = [a for a in accessories if a.id != current_accessory_id]
        best_accessory = _best_accessory(
            best.items,
            accessories[:MAX_ACCESSORY_CANDIDATES],
            occasion=occasion,
            budget_min=effective_budget_min,
            budget_max=effective_budget_max,
            preferred_colors=preferred_colors,
            formality_target=formality_target,
        )
        if best_accessory is not None:
            best.items.append(best_accessory)
    elif current_accessory_id is not None and current_accessory_id in current_products:
        best.items.append(current_products[current_accessory_id])

    # Search used a shifted budget/formality target to bias which items got
    # picked ("dressier" searches for higher formality, "cheaper" searches
    # a tighter budget). The score shown to the user reflects fit against
    # the *original* brief, not the temporary search bias — otherwise a
    # "dressier" result would misleadingly report a formality score against
    # a target the user never asked for.
    _rescore(
        best,
        occasion=occasion,
        budget_min=budget_min,
        budget_max=budget_max,
        preferred_colors=preferred_colors,
        formality_target=OCCASION_FORMALITY.get(occasion, 3),
    )

    return best, guarantee_message
