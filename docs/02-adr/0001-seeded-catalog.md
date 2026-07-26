# 0001 — Seed the catalogue from a licensed public dataset, not a live scrape

**Status:** Accepted
**Date:** 2026-07-24

## Context

StyleSense AI recommends complete outfits, which requires a real product
catalogue with images, prices, and attributes. No such catalogue exists at
project start. See spec §0.1 for the full comparison of options.

## Decision

Seed the catalogue with 2,500–4,000 SKUs from a licensed public fashion
product dataset (real images and category/colour/season/usage metadata),
paired with modelled INR pricing. This is disclosed as seeded data in the
README, not presented as live inventory.

Ingestion is built behind a single adapter interface
(`apps/api/app/services/...` / `data/ingest/`) so that swapping in a real
affiliate feed (Amazon PA-API, Flipkart, Ajio) later is an additive adapter,
not a rewrite of retrieval, scoring, or the schema.

## Consequences

- Prices and stock are illustrative, not live — this must stay visible to
  anyone evaluating the project, not buried in a footnote.
- The catalogue's per-SKU `formality_score` and `occasion_tags` do not exist
  in the source dataset and must be generated (see spec §9.6) before
  retrieval or scoring can work meaningfully.
- Swapping to a real affiliate feed in V2 changes `data/ingest/` and
  possibly adds fields to `products`; it does not change
  `services/retrieval/`, `services/assembly/`, or the API contract.
