# 0003 — Postgres with pgvector, not a separate vector database

**Status:** Accepted
**Date:** 2026-07-24

## Context

The recommendation pipeline needs vector similarity search over product and
brief embeddings (spec §5, F3). A dedicated vector database (Pinecone,
Weaviate, etc.) is one common answer; running vector search inside the
existing relational database is another.

## Decision

Use Postgres with the `pgvector` extension for embeddings, in the same
database as every other table. At the catalogue scale this project
operates at (thousands, not tens of millions, of SKUs), a second database
system adds an operational and consistency-management cost with no
retrieval-quality benefit.

## Consequences

- One connection pool, one backup strategy, one consistency model. A
  product update and its embedding are the same transaction, not two
  systems that can drift out of sync.
- `product_embeddings` is a separate table from `products` (spec §9.2)
  specifically so re-embedding with a new model version is an additive
  migration, not a destructive one — this was chosen partly *because* we
  are not using a purpose-built vector store's model-versioning features.
- This decision is revisited if and when the catalogue scale or query
  latency profile genuinely outgrows what an indexed (IVFFlat/HNSW) column
  in Postgres can serve — not before. See spec §18, question 4.
