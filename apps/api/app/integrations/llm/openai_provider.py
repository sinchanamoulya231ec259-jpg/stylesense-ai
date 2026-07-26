"""Real OpenAI-backed LLM provider.

Not exercised by live API calls in this sandbox (no network egress to
api.openai.com here, and no key configured) — verified structurally and via
the fallback path instead. See app/integrations/llm/fallback.py docstring.
"""

import json

from openai import AsyncOpenAI

from app.integrations.llm.base import OutfitDict
from app.schemas.style import ALLOWED_OCCASIONS, LLMParsedBrief

PARSE_SYSTEM_PROMPT = f"""You parse a free-text outfit request into JSON.

Allowed occasion values (pick the closest one, always): {ALLOWED_OCCASIONS}

Return ONLY a JSON object with these exact keys:
- occasion: one of the allowed values above
- budget_min: integer, INR, default 0 if not mentioned
- budget_max: integer, INR — infer a reasonable number if not stated
- gender: "men", "women", "unisex", or null if not mentioned
- preferred_colors: array of color name strings mentioned, else []
- style_keywords: array of style/aesthetic words mentioned, else []
- missing_fields: array naming any of [occasion, budget] you had to guess

No prose, no markdown fences — a single JSON object only."""

RATIONALE_SYSTEM_PROMPT = """You are a fashion stylist writing one-sentence
explanations for outfits a recommendation engine already assembled and
scored. You may only describe the items and scores given to you — never
mention a product, color, or brand that isn't in the input. Return a JSON
array of strings, one per outfit, same order as the input. Each string is
1-2 sentences, confident and specific, no hedging, no emoji."""


class OpenAIProvider:
    def __init__(self, api_key: str, model: str) -> None:
        self._client = AsyncOpenAI(api_key=api_key)
        self._model = model

    async def parse_prompt(self, prompt: str) -> LLMParsedBrief:
        response = await self._client.chat.completions.create(
            model=self._model,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": PARSE_SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            temperature=0,
            timeout=10,
        )
        content = response.choices[0].message.content
        if content is None:
            raise ValueError("OpenAI returned an empty parse response")
        data = json.loads(content)
        return LLMParsedBrief.model_validate(data)

    async def generate_rationales(
        self, *, occasion: str, outfits: list[OutfitDict]
    ) -> list[str]:
        response = await self._client.chat.completions.create(
            model=self._model,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": RATIONALE_SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": json.dumps({"occasion": occasion, "outfits": outfits}),
                },
            ],
            temperature=0.4,
            timeout=10,
        )
        content = response.choices[0].message.content
        if content is None:
            raise ValueError("OpenAI returned an empty rationale response")
        data = json.loads(content)
        # Model is asked for a bare array but json_object mode requires an
        # object at the top level — accept either shape defensively.
        rationales = data if isinstance(data, list) else data.get("rationales", [])
        if len(rationales) != len(outfits):
            raise ValueError("Rationale count did not match outfit count")
        return rationales
