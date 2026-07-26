# 0002 — Retrieval-first pipeline; the LLM never selects products directly

**Status:** Accepted
**Date:** 2026-07-24

## Context

The naive design for an "AI stylist" sends user intent straight to an LLM
and asks it to name an outfit. That architecture hallucinates products that
don't exist, is non-deterministic, costs money on every request, and can't
be evaluated (see spec §0.2). It is also the design every superficially
similar portfolio project uses.

## Decision

The recommendation pipeline is a fixed six-stage sequence, per spec §0.2:

```
intent (LLM) → constrain (deterministic) → retrieve (SQL + pgvector)
  → assemble (deterministic beam search + scoring) → rerank (LLM, grounded)
  → validate (strip any product ID not in the candidate set)
```

The LLM appears only at the edges: parsing free text into a structured
brief, and re-ranking / writing rationale for a small set of *already
assembled* outfits it cannot add products to. Outfit assembly itself
(`app/services/assembly/`, `app/services/scoring/`) is deterministic,
unit-tested, and fully explainable — every score decomposes into named
components (spec §5, F4).

## Consequences

- A validator (`app/services/stylist/`) must reject any LLM output
  referencing a product ID outside the input candidate set. This is a hard
  invariant enforced in code and measured in the eval suite (spec §16.2,
  target: 0% hallucination rate), not a prompt-engineering aspiration.
- Assembly logic must be pure functions of (candidates, constraints) with no
  dependency on FastAPI or any LLM client, so it stays unit-testable and so
  V2 wardrobe integration (spec §6) can reuse it unchanged.
- This adds real engineering work (beam search, a weighted scorer) that a
  pure-LLM design would skip — that work is the point, not overhead.
