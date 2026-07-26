# 0004 — Supabase Auth issues identity; FastAPI is the only writer of business logic

**Status:** Accepted
**Date:** 2026-07-24
**Note:** Authentication is not implemented in Sprint 0. This ADR records
the boundary decision now so it is not improvised later, under a sprint
deadline, differently by whoever builds it.

## Context

The stack lists both Supabase (which is itself Postgres, plus Auth, plus
storage) and a separate FastAPI backend. Left unstated, this is a
plausible source of confusion: which system is the source of truth for a
request's identity, and which system is allowed to write data?

## Decision

- Supabase issues a JWT to the browser on sign-in.
- The browser sends that JWT to FastAPI on every request
  (`Authorization: Bearer <token>`).
- FastAPI verifies the JWT's signature and extracts `user_id`. All business
  logic and all writes happen in FastAPI services — the browser never
  queries Postgres directly.
- Row Level Security is enabled on Supabase-managed tables as
  defence-in-depth, not as the primary authorization mechanism. FastAPI's
  own authorization checks are what the system actually relies on.

## Consequences

- A security review only needs to look at FastAPI's route/service layer to
  understand who can do what — authorization logic does not live in two
  places.
- If RLS policies and FastAPI's own checks ever disagree, FastAPI's checks
  are load-bearing; RLS gaps are treated as defence-in-depth gaps, not as
  the primary authorization bug.
- Anonymous (unauthenticated) usage of styling endpoints must remain
  possible per spec §4.1 / §10.1 — this boundary is designed to support an
  optional, not mandatory, JWT.
