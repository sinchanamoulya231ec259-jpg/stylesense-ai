# StyleSense AI

An AI-powered personal fashion stylist. Describe an occasion in plain
English — *"I need an outfit for a beach wedding under ₹6000"* — and get
three complete, explainable outfits: top, bottom, footwear, and an
optional accessory, each with a compatibility score breakdown and a
one-line stylist explanation.

Built as a portfolio engineering project, six sprints, one feature at a
time. No account required to use it.

## Try it

Once running locally (see [Setup](#setup) below), go to `/style` and try:

- `I need an outfit for a beach wedding under ₹6000`
- `office outfit for women in navy, under 5000`
- `festive look under ₹12,500`
- `casual weekend outfit, colorful`
- `surprise me` — deliberately vague, to see the "assumed defaults" path

Then use the per-card controls to lock an item and regenerate around it,
swap a single piece, or ask for something cheaper, dressier, more casual,
or more colorful.

## Architecture

![Architecture diagram](docs/assets/architecture.png)

The core design decision: **the recommendation engine is deterministic,
not the LLM.** An LLM only ever does two things — parse free text into a
structured brief, and write a sentence explaining outfits the engine
already picked. It never selects or invents a product. See
[`docs/00-spec.md`](docs/00-spec.md) and the ADRs in
[`docs/02-adr/`](docs/02-adr/) for the full reasoning, in particular
[ADR 0002](docs/02-adr/0002-retrieval-first-not-llm-first.md).

```
User prompt
    │
    ▼
Intent Parser  ──(LLM, or a deterministic fallback if no API key / call fails)
    │  structured brief: occasion, budget, gender, colors
    ▼
Assembly Engine  ── pure Python, no LLM, no network
    │  fetches candidates per slot from Postgres
    │  scores every combination: occasion / color harmony / budget / formality
    │  ranks, picks top 3 (or the best refinement for one outfit)
    ▼
Rationale Generator  ──(LLM, or a deterministic template fallback)
    │  outfits + scores  (never raw products it could invent from)
    ▼
Frontend  ── renders outfit cards, score breakdown, refinement controls
```

Refinement (swap/lock/cheaper/dressier/more-casual/more-colorful) reuses
the exact same assembly core — it's a second caller, not a second
implementation.

## Tech stack

| Layer | Choice | Why |
|---|---|---|
| Frontend | Next.js 16 (App Router), TypeScript, Tailwind v4 | Server Components for data-fetching pages, streaming-ready, one deploy target (Vercel) |
| Backend | FastAPI, Python 3.12, async SQLAlchemy | Async-native, OpenAPI for free, typed end to end |
| Database | Postgres 16 | Relational data (products/brands/categories) with real foreign keys; no separate vector store needed at this catalog size |
| AI | OpenAI (optional), behind a provider interface | Swappable, and the product works with zero AI configured — see below |
| Migrations | Alembic | Two real migrations: initial schema, then indexes |

Full justification for each choice is in [`docs/00-spec.md`](docs/00-spec.md) §7.

## AI is optional, by design

If `OPENAI_API_KEY` is unset, or a live call fails, the app falls back to
a deterministic parser (regex + keyword matching) and template-based
rationale — not a demo stub, the actual production fallback path. The API
response includes `llm_used: false` in that case so the frontend never
misrepresents how a result was produced. This is covered by a real
regression test (`tests/unit/test_llm_fallback.py`) that simulates a live
API call raising an exception, not just "no key configured."

## Setup

**Prerequisites:** Node.js 22+, Python 3.12+, Docker (optional, for the
Docker Compose path).

### Option A — Docker Compose

```bash
docker compose -f infra/docker-compose.yml up --build
```

Starts Postgres (with `pgvector` preinstalled, reserved for future use),
the API on :8000, and the frontend on :3000.

### Option B — native (fastest for active development)

```bash
# 1. Database
docker compose -f infra/docker-compose.yml up db

# 2. Backend
cd apps/api
python3 -m venv .venv
./.venv/bin/pip install -e ".[dev]"
cp .env.example .env
./.venv/bin/alembic upgrade head
./.venv/bin/python -m app.workers.seed_catalog   # seeds 40 sample products
./.venv/bin/uvicorn app.main:app --reload --port 8000

# 3. Frontend, in a separate terminal, from the repo root
npm install
cp apps/web/.env.example apps/web/.env.local
npm run dev:web
```

Visit http://localhost:3000. `/status` is an internal diagnostics page
confirming the frontend can reach the API.

### Optional: enable real AI

```bash
# apps/api/.env
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini
```

Without this, everything still works via the deterministic fallback (see
above) — this is genuinely optional, not a crippled demo mode.

## Deployment

**Frontend (Vercel):** import the repo, set **Root Directory** to
`apps/web` in project settings (this is an npm-workspaces monorepo, so
Vercel needs to know where the Next.js app actually lives). Set env vars:

| Variable | Value |
|---|---|
| `API_URL` | Your deployed backend URL, e.g. `https://api.yourdomain.com` |
| `NEXT_PUBLIC_API_URL` | Same value — this one is exposed to the browser (see `src/lib/config.ts` for why both exist) |

**Backend:** the Dockerfile at `apps/api/Dockerfile` is deploy-ready for
Render, Fly.io, or any container host. Env vars:

| Variable | Production value |
|---|---|
| `ENVIRONMENT` | `production` |
| `DATABASE_URL` | A managed Postgres connection string (Supabase, Render Postgres, etc.), `postgresql+asyncpg://...` |
| `CORS_ALLOWED_ORIGINS` | `["https://yourdomain.com"]` — your actual deployed frontend origin, not localhost |
| `OPENAI_API_KEY` | Optional, see above |

Run `alembic upgrade head` and the seed script once against the
production database before first use.

**Known deployment caveat:** free-tier hosts (Render, etc.) commonly
cold-start after inactivity, which will make the first request after a
period of idleness slow. Not something this codebase can fix on its own —
budget for a paid tier or a keep-warm ping if that matters for a demo.

## What's real and what isn't

Worth being direct about, since this is a portfolio piece:

- **The catalog is 40 procedurally-generated seed products**, not a real
  dataset — see [ADR 0001](docs/02-adr/0001-seeded-catalog.md). Prices,
  brands, and images (via placehold.co) are illustrative. The ingestion
  layer is built so a real dataset or affiliate feed swaps in without
  touching the recommendation engine.
- **Screenshots and a demo GIF are not included.** This project was built
  in a sandboxed environment with no network access to any
  browser-download source, so no real browser was available to capture
  them honestly. Run the app locally and grab your own — `/`, `/catalog`,
  and `/style` with a few outfits generated are the three worth having.
- **The seed data generator has a known cosmetic bug:** gender is assigned
  independent of category, so you can occasionally see e.g. a "men's
  skirt." Harmless for scoring, occasionally odd-looking in the catalog.

## Future improvements

Roughly in order of what would matter most next:

1. **Real catalog data.** Swap the seed generator for a licensed dataset
   or affiliate feed through the existing ingestion seam.
2. **Persistence for outfits.** Save/share a specific outfit via a
   shareable link — no auth needed, just an ID lookup.
3. **User accounts and a feedback loop.** Thumbs up/down feeding back into
   a learned style profile — explicitly out of scope for every sprint so
   far.
4. **Semantic search** over the catalog (embeddings + pgvector — the
   extension is already provisioned in the Docker Postgres image, unused
   until this lands).
5. **Selfie-based color analysis**, scoped narrowly (derived undertone
   only, never persisting the image) per `docs/00-spec.md` §0.4.
6. **A real evaluation harness** for recommendation quality — hallucination
   rate, budget compliance, diversity — instead of relying on manual
   spot-checks during development.

## Project layout

```
apps/web/       Next.js frontend
apps/api/       FastAPI backend
  app/services/assembly/   the deterministic scoring + assembly engine
  app/services/intent/     prompt → structured brief (LLM + fallback)
  app/services/stylist/    outfits → rationale text (LLM + fallback)
  app/integrations/llm/    provider interface, OpenAI implementation, fallback
docs/           Spec, ADRs, architecture diagram
infra/          docker-compose.yml
```

See [`docs/00-spec.md`](docs/00-spec.md) for the full original
specification and [`docs/02-adr/`](docs/02-adr/) for architecture decision
records.
