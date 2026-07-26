# StyleSense AI — Engineering & Product Specification

**Version:** 0.1 (pre-implementation)
**Status:** Draft for review. No code has been written.
**Owner:** Serah
**Doc purpose:** This is the document a new engineer reads on day one before touching the repo.

---

## 0. Reality check — read this before the rest

This section exists because the rest of the document is only useful if six decisions are settled first. Every one of these has killed a project like this before.

### 0.1 There is no catalog. That is the whole project.

An AI stylist that outputs "Top / Bottom / Shoes / Accessories / Total cost" is a **retrieval system over a product catalog**. Without a catalog, an LLM will invent a ₹2,499 olive linen overshirt that does not exist, cannot be clicked, and cannot be priced. The demo dies on the first click and every technical reviewer sees it in ten seconds.

**Decision required at day zero, not week six.** Options:

| Option | Cost | Legal risk | Realism | Verdict |
|---|---|---|---|---|
| Scrape a live retailer | Low | High — ToS violation, IP on images | High until they change their DOM | **No** |
| Affiliate feeds (Amazon PA-API, Flipkart, Ajio via CJ/Impact) | Free–low | Low | High, real prices, real links | **Best if approved in time** |
| Public dataset (e.g. Fashion Product Images, ~44k SKUs with category/colour/season/usage metadata) + synthetic INR pricing | Free | Low, check licence | Medium — images are real, prices are yours | **Recommended default** |
| Hand-curated 300 SKUs | Time | None | Low variety, combinatorics collapse | Only as a fallback |

**Locked assumption for this spec:** a seeded catalogue of **2,500–4,000 SKUs**, real images, real attributes, modelled INR pricing, clearly disclosed as seeded in the README. Affiliate feeds are a V2 swap behind an ingestion interface so the swap costs one adapter, not a rewrite.

Everything downstream — schema, retrieval, budget maths, compatibility scoring — depends on this. Do not proceed past this line without choosing.

### 0.2 The LLM must not be the recommender

The naive build is: user text → GPT → outfit. That architecture is a wrapper, it hallucinates, it costs money per request, it is non-deterministic, and it is unevaluable. It is also exactly what every other "AI fashion" portfolio project on GitHub does.

**The correct architecture is retrieval-first.** The LLM has two narrow jobs at the edges of the pipeline, and no job in the middle:

```
1. INTENT      free text + form  → LLM (structured output) → StyleBrief JSON
2. CONSTRAIN   StyleBrief        → deterministic → hard filters (budget split, season, gender, size)
3. RETRIEVE    filters           → Postgres + pgvector  → ~40 candidates per slot
4. ASSEMBLE    candidates        → deterministic scorer → top ~10 complete outfits
5. RERANK      10 outfits        → LLM → picks 3, writes styling rationale
6. GROUND      response cites real product_ids only; any hallucinated SKU is dropped by a validator
```

The LLM receives a menu. It never writes a product name that is not in that menu. Step 4 — combinatorial outfit assembly with a scoring function — is where the actual engineering is, and it is the thing an interviewer will respect. Steps 1 and 5 are prompt engineering, which is table stakes.

### 0.3 The feature list is roughly three times too long

Listed: virtual try-on, AI size recommendation, AI fashion search, seller dashboard, admin dashboard, outfit compatibility score, trend prediction. Plus core styling, plus selfie analysis, plus weather, plus chat.

A portfolio project with twelve features at 40% depth reads as *worse* than one with four at 100%. Reviewers probe the weakest thing they can find, not the strongest.

**Cut now:**
- **Seller dashboard** — it is CRUD over a products table. It demonstrates nothing you cannot demonstrate elsewhere and it drags in roles, permissions, moderation, and image upload. Zero narrative value. Cut.
- **Virtual try-on** — either you call a third-party API (a screenshot and an invoice, not engineering) or you train diffusion inpainting (a six-month project). Cut from the build; keep as a one-slide "what's next".
- **AI trend prediction** — "prediction" with no time-series data is fiction, and reviewers will ask what you are training on within thirty seconds. Downgrade to **trend tagging**: a curated, dated `trend_tags` table you populate manually, used as a scoring feature. Honest, useful, defensible.

**Keep and go deep:**
- Conversational styling with grounded retrieval
- Outfit compatibility score (deterministic, explainable, testable)
- Semantic search over the catalogue
- Feedback loop that visibly changes the next recommendation
- An evaluation harness (§16 — the single biggest differentiator)

### 0.4 The selfie feature is a liability unless it does one specific thing

"Optional selfie upload" is currently a decoration. Answer this before building: what measurable input does it produce?

The only defensible V1 answer: **extract a dominant skin undertone (warm / cool / neutral) and hair/eye contrast level, map to a seasonal colour palette, use as a soft scoring feature on garment colour.** That is it. It is a thin heuristic and you should say so out loud rather than implying a model that does not exist.

Constraints, non-negotiable: process in memory, never persist the image, store only the derived three-value result, explicit consent copy, a fully functional flow if the user skips it. Face images are biometric data. A portfolio project that stores selfies in a public Supabase bucket is a security finding, not a feature.

### 0.5 Your stack has redundancy you will be asked to justify

You listed PostgreSQL **and** Supabase (Supabase *is* Postgres), plus Supabase Auth **and** FastAPI. That is defensible but only if you can state the split cleanly:

> Supabase is the managed Postgres instance, the auth provider, and object storage. FastAPI is the only writer of business logic; it verifies Supabase JWTs on every request. The browser never queries the database directly. Row Level Security is enabled as defence-in-depth, not as the primary authorisation layer.

If you cannot say that in an interview without hesitating, simplify the stack instead.

Second issue: **Render's free tier cold-starts at 30–60 seconds.** A "premium AI startup" whose first request hangs for a minute is not premium. Either budget for a paid instance, or add a cron ping plus an honest loading state, or move the API to Vercel functions and drop Render. Decide; do not discover this during a live demo.

### 0.6 If you cannot measure recommendation quality, you have a demo, not a product

Nobody builds this and it is the thing that separates you from the field. See §16. Build the eval harness in week 3, not week 10.

---

## 1. Product Vision

**One line:** StyleSense AI turns "I have no idea what to wear" into three complete, buyable outfits in under twenty seconds, each with a reason.

**The shift.** E-commerce fashion is built around *search and browse* — a paradigm that assumes the user already knows what they want. Most people do not. They know the **occasion** ("cousin's engagement, outdoor, Bangalore, October"), a **budget**, and a vague sense of what suits them. Converting that context into a coherent head-to-toe look is the actual job, and it is currently done by friends, Instagram, or nobody.

StyleSense AI inverts the interface: the user states a situation, the system returns finished outfits. Browsing becomes the fallback, not the default.

**What it is not:**
- Not a marketplace. Inventory is a data source, not the business.
- Not a chatbot bolted onto a grid. Chat is an input method; the output is a structured, visual look.
- Not a recommender that says "customers also bought." Every look carries an explanation a stylist would actually give.

**Design north star:** the product should feel like a well-lit dressing room with a good stylist in it — quiet, confident, opinionated. Three options, not three hundred. The interface's job is to make the user trust a decision, then get out of the way.

**Non-goals for V1:** payments, real inventory sync, logistics, social feed, user-generated content, mobile app.

---

## 2. User Personas

Four personas. Two are primary and drive V1 scope. Two are secondary and exist to bound the roadmap.

### P1 — Aditya, 24, first job, Bangalore *(primary)*
Software engineer, ₹85k/month, buys clothes twice a year in a panic. Owns seven t-shirts of the same cut. Has an office offsite, a friend's wedding, and a first date in the same month and dreads all three for the same reason.

- **Jobs to be done:** "Tell me what to wear so I stop thinking about it." "Make sure I am not underdressed."
- **Pain:** decision fatigue, no vocabulary for what he likes, zero confidence in colour.
- **Budget behaviour:** will spend ₹4,000–8,000 on a complete look if convinced it is correct. Will spend ₹0 if he has to compare 200 shirts.
- **Success:** he screenshots the outfit and buys two of the four items.
- **Design implication:** he needs the *explanation* more than the products. The "why this works" text is the feature.

### P2 — Meera, 27, marketing, Mumbai *(primary)*
Strong personal taste, follows fashion closely, shops often. Does not need to be told what looks good — needs help finding items that match a look already in her head, within budget.

- **Jobs to be done:** "I want a 90s-minimal monochrome look under ₹6,000." "Find me something like this but cheaper."
- **Pain:** search is keyword-based and useless for aesthetics. Filtering by "beige" returns eleven shades of beige across twelve pages.
- **Budget behaviour:** price-sensitive per item, not per outfit. Will trade down on the accessory to trade up on the shoe.
- **Success:** semantic search returns something she would have saved to a mood board.
- **Design implication:** she needs **control** — swap a single item, lock the rest, re-run. If the only interaction is "regenerate," she leaves.

### P3 — Rohan, 31, wedding season *(secondary)*
Three weddings, four functions, ethnic and Indo-western, dress codes he does not understand, a five-week window.

- **Why he matters:** occasion-specific styling is where the product is most valuable and least substitutable. Indian wedding-adjacent occasions are also a genuine differentiator versus a generic Western-catalogue clone.
- **Roadmap implication:** the occasion taxonomy must be Indian-first (mehendi, sangeet, haldi, reception, festive-office, temple visit) or the product reads as an imported template.

### P4 — Priya, 22, student *(secondary, boundary-setting)*
₹1,500 total budget, thrift-oriented, wants ideas more than purchases.

- **Why she matters:** she stress-tests the budget engine at the low end, where naive budget-splitting breaks (a ₹1,500 outfit cannot allocate 40% to footwear and return anything real).
- **Decision:** support her, but the system must degrade gracefully — return two items instead of four, and say why, rather than returning nothing or returning junk.

**Explicitly out of scope:** sellers, merchandisers, ops. Cutting the seller dashboard removes an entire persona class and roughly three weeks of build.

---

## 3. Business Problem

### 3.1 The user-side problem
Fashion e-commerce optimises for **catalogue breadth**, which maximises the probability that the right item exists and minimises the probability the user finds it. Symptoms: high bounce on category pages, deep filter usage correlating with abandonment, "what to wear for X" as a top-volume unbranded search query that no retailer answers well, and returns driven by items that were fine individually but wrong together.

The unserved job is **composition** — not "find me a shirt," but "assemble me an outfit."

### 3.2 The business-side problem
Retailers care about three numbers. Outfit-level recommendation moves all three:

| Metric | Mechanism |
|---|---|
| AOV / basket size | Recommending a look sells 3–4 units per intent instead of 1 |
| Conversion on cold traffic | Users with no specific intent currently convert near zero |
| Return rate | Returns driven by styling mismatch, not fit, are addressable by composition |

### 3.3 Why now
Three things became simultaneously cheap in the last eighteen months: multimodal embeddings for visual similarity, structured LLM output reliable enough for production intent parsing, and vector search as a Postgres extension rather than separate infrastructure. Building this in 2019 required a computer vision team.

### 3.4 Honest positioning
This is a portfolio project, not a company. Do not write a fake TAM slide — a reviewer who has seen a hundred of them will discount everything else you wrote. State the business logic, state that the catalogue is seeded, and let the engineering carry the weight. **Confident honesty reads as senior. Inflated claims read as junior.**

---

## 4. User Journey

### 4.1 First-run flow (Aditya, cold)

| # | Step | Screen | What happens | Latency target |
|---|---|---|---|---|
| 1 | Landing | Hero | A single input: *"What are you dressing for?"* No nav bar full of links. One thing to do. | — |
| 2 | Intent | Same | He types free text. Optional chips below: occasion / budget / vibe. Both paths converge on the same StyleBrief. | — |
| 3 | Clarify | Inline | If the brief is missing something load-bearing (budget, or gender presentation), ask **at most two** questions inline. Never a five-step wizard. | — |
| 4 | Context | Silent | City inferred or asked once → weather API → season, temperature band, rain flag folded into the brief. | <300 ms, cached 1 h |
| 5 | Generate | Streaming | Skeleton outfit cards appear immediately. Items populate as retrieval completes. Rationale streams in last. Never a spinner on a blank screen. | first paint <800 ms, complete <6 s |
| 6 | Review | Results | Three outfits. Each: four garment images, a colour swatch rail, total cost, compatibility score, two-sentence rationale. | — |
| 7 | Refine | Results | Per-item actions: **swap**, **lock**, **cheaper**, **dressier**. Locking pins an item and re-runs assembly around it. This is the retention feature. | <3 s |
| 8 | Act | Results | Save to lookbook, share link, click through to item. | — |
| 9 | Feedback | Inline | Lightweight: 👍 / 👎 plus optional reason chips (*too formal, wrong colour, over budget, not my style*). Feeds §16. | — |

### 4.2 Return flow (Meera, warm)
Skips 1–4. Her stored style profile pre-fills the brief. Landing shows her saved lookbooks and a single input. **The second session must be measurably better than the first** — if her thumbs-down on "too formal" last week does not shift this week's formality scoring, the feedback loop is theatre and a reviewer will catch it.

### 4.3 Degraded paths — specify these, they are where products die
- **Budget too low for four slots** → return the best 2-item look plus an explicit note: *"Under ₹1,500 we can do a top and bottom well, or add footwear at ₹2,200."* Never silently return junk.
- **No candidates match hard filters** → progressively relax the *least* load-bearing constraint (colour first, then formality, then budget by 15%) and **tell the user what was relaxed**.
- **LLM timeout or malformed output** → deterministic assembly result still renders, with a generic rationale. The product degrades to a good rule-based stylist, never to an error page.
- **Weather API down** → fall back to month-based seasonal defaults for the city.

---

## 5. Core Features (V1 — the only things that get built first)

### F1 — Conversational intent capture
Free text plus optional structured chips, both producing one validated `StyleBrief`. LLM with strict structured output; schema validation on the way out; deterministic fallback parser for the chip path so the form always works even when the model does not.

### F2 — Constraint construction and budget allocation
The unglamorous feature that decides whether output is usable. Converts a brief into hard and soft constraints:
- **Budget split** by occasion archetype, not a fixed ratio. Formal skews spend to footwear; casual skews to the top. Splits are configuration in a table, not constants in code, so they can be tuned without a deploy.
- **Season and temperature bands** → fabric and layering rules (no wool blazer at 34 °C; a light overshirt is legal at 22 °C).
- **Formality band** derived from occasion, with a permitted variance of ±1 across items in a look.

### F3 — Hybrid retrieval
Two-stage per slot: SQL filters on structured attributes (category, gender, price band, season, in-stock) narrow to a legal set; pgvector cosine similarity against the brief's style embedding ranks within it. Returns ~40 candidates per slot. Structured filters first is a deliberate choice — vector search alone will happily return a beautiful ₹12,000 coat for a ₹3,000 summer brief.

### F4 — Outfit assembly and compatibility scoring
The core algorithm. Candidate outfits are scored on a weighted, fully explainable function:

| Component | Weight | Method |
|---|---|---|
| Colour harmony | 0.30 | Convert dominant colours to LAB; score against monochrome / analogous / complementary / neutral-anchor rules; penalise >3 saturated hues in one look |
| Formality coherence | 0.25 | Variance of per-item formality scores (1–5); penalise spread >1 |
| Occasion fit | 0.20 | Overlap between item `occasion_tags` and brief occasion |
| Budget fit | 0.15 | Distance from target total; penalise both overshoot and heavy undershoot |
| Trend / freshness | 0.10 | Match against curated dated `trend_tags` |

Explored via beam search over slots, not full cross-product — 40⁴ is 2.5 million combinations and you do not need to enumerate them. Every score is decomposable, which means every score is **debuggable and demonstrable**. Showing the breakdown in the UI is worth more than any generated image.

### F5 — LLM stylist rerank and rationale
Receives the top ~10 assembled outfits as structured data, returns three ranked choices with a two-sentence rationale each. Prompt forbids introducing items. A validator strips any product ID not in the input set. Grounded generation, not free generation.

### F6 — Semantic catalogue search
Natural-language search over product embeddings. *"Something like a beige oversized shirt but under ₹1,500."* Serves Meera and doubles as a debugging tool for the embedding pipeline.

### F7 — Refinement controls
Swap, lock, cheaper, dressier. Locking re-runs assembly with a fixed slot. This turns a one-shot demo into an interactive product and is what makes the session length respectable.

### F8 — Lookbook and share
Persist an outfit, revisit it, share a public read-only link. Cheap to build, disproportionate to the perceived polish.

### F9 — Feedback capture and profile update
Thumbs plus reason chips. Reason chips map to explicit adjustments in the user's style profile (formality bias, colour aversions, price sensitivity). Must be visibly effective within the same session.

### F10 — Optional selfie → colour palette
Scoped exactly as §0.4. In-memory processing, derived values only, skippable.

### F11 — Evaluation harness
See §16. Internal, but it is the feature that makes an engineer sit up.

---

## 6. Future Features (V2+)

Sequenced by ratio of narrative value to build cost.

| Feature | Value | Cost | Verdict |
|---|---|---|---|
| **Wardrobe integration** — user uploads owned items, system styles around them | Very high — this is the actual product-market fit hypothesis and nobody does it | Medium | **Build first in V2** |
| **AI size recommendation** — brand-level fit-bias model from returns/feedback data | High, real ML with a real metric | Medium–high, needs data | Second |
| **Multi-look planning** — "five days, one suitcase, three outfits" | High, hard problem, great demo | Medium | Third |
| **Admin dashboard** — catalogue health, eval runs, cost/latency dashboards | Medium, shows operational maturity | Low | Cheap, do it |
| **CLIP-based visual similarity** — "more like this" from an image | Medium | Medium | If time |
| **Trend tagging** (downgraded from "prediction") | Medium if honest | Low | Yes, honestly framed |
| **Virtual try-on** | Looks impressive, thin underneath | Very high | Slide only |
| **Seller dashboard** | Near zero | Medium | **Cut** |
| **True trend prediction** | High if real | Needs 12+ months of time series you do not have | **Cut, do not fake** |

---

## 7. Tech Stack Justification

Every choice needs a one-sentence defence and a named alternative you rejected. Interviewers ask "why not X" and the wrong answer is "it's what I know."

### Frontend — Next.js 15 (App Router) + React + TypeScript + Tailwind
- **Why:** server components let heavy product grids render server-side with data-fetch colocation; streaming SSR is a hard requirement given a multi-second AI pipeline; Vercel deployment is one command; TypeScript types shared with the API contract stop an entire class of bug.
- **Rejected:** plain React SPA (no streaming, worse SEO on shareable lookbooks); Remix (fine, smaller ecosystem); Next.js API routes as the whole backend (Python is where the ML tooling lives).
- **Risk:** server/client component boundaries are the most common source of confusion. Fix the convention in the folder structure up front (§8).

### Backend — FastAPI + Python 3.12
- **Why:** async-native, which matters when a single request fans out to a weather API, an LLM, and several DB queries; Pydantic gives request/response validation and OpenAPI generation for free; Python is non-negotiable if embeddings or any ML enter the pipeline.
- **Rejected:** Node/Express (would force a second language boundary for the ML work); Django (ORM and admin are weight you do not need).

### Database — Postgres via Supabase, with pgvector
- **Why:** one system for relational data, JSONB attributes, full-text search, and vector similarity. A separate vector DB (Pinecone, Weaviate) is operational overhead and a second consistency problem at a scale of 4,000 vectors. **Say this in an interview** — knowing when *not* to add infrastructure is a senior signal.
- **Rejected:** MongoDB (this data is deeply relational — outfits→items→products); Pinecone (unjustified at this scale).

### Auth — Supabase Auth
- **Why:** JWT-based, email plus OAuth out of the box, and the JWT verifies cleanly in FastAPI middleware.
- **The boundary, stated precisely:** the browser gets a Supabase session token; every API call carries it; FastAPI verifies signature and extracts `user_id`; **all** business logic and writes go through FastAPI. RLS is enabled as defence-in-depth. The client never writes to the database directly.
- **Rejected:** rolling your own (a liability); Auth0/Clerk (fine, but adds a fourth vendor).

### AI — provider-agnostic behind an interface
- **Why:** two calls per recommendation (intent parse, rerank), both cheap and both structured-output. Never call an LLM in a loop over products.
- **Requirement:** an `LLMProvider` interface with OpenAI and Gemini implementations, so a price change or outage is a config swap. Cache aggressively — identical briefs within a TTL return cached results.
- **Embeddings:** start with a text embedding model over concatenated product attributes (cheap, works). CLIP image embeddings are a V2 upgrade; do not start there.

### Deployment — Vercel (web) + Render (API)
- **Why:** free tiers, git-push deploys, both trivially demonstrable.
- **Stated risk:** Render free-tier cold starts. Mitigation: a keep-warm cron, an honest first-load state, and a budget line for a paid instance before any live demo. Alternative: Fly.io, or collapse the API into Vercel functions and drop Render entirely.

### Observability — non-optional
Structured JSON logging, request IDs propagated end to end, per-stage latency in every recommendation record, token cost per request, Sentry on both ends. A pipeline you cannot see inside is a pipeline you cannot debug, and *showing the trace* is a stronger interview moment than showing the UI.

---

## 8. Folder Structure

Monorepo. One repo, one README, one commit history — this reads far better to a reviewer than three scattered repos.

```
stylesense-ai/
├── README.md                   # Architecture diagram + honest scope statement + demo GIF
├── docs/
│   ├── 00-spec.md              # this document
│   ├── 01-architecture.md      # diagrams, sequence flows
│   ├── 02-adr/                 # Architecture Decision Records, numbered
│   │   ├── 0001-seeded-catalog.md
│   │   ├── 0002-retrieval-first-not-llm-first.md
│   │   ├── 0003-postgres-pgvector-over-vector-db.md
│   │   └── 0004-supabase-auth-with-fastapi-boundary.md
│   └── 03-evaluation.md
│
├── apps/
│   ├── web/                              # Next.js
│   │   ├── src/
│   │   │   ├── app/
│   │   │   │   ├── (marketing)/page.tsx
│   │   │   │   ├── (app)/style/page.tsx          # main styling surface
│   │   │   │   ├── (app)/lookbook/[id]/page.tsx
│   │   │   │   ├── (app)/search/page.tsx
│   │   │   │   ├── (app)/profile/page.tsx
│   │   │   │   ├── share/[token]/page.tsx        # public, no auth
│   │   │   │   └── api/                          # BFF only: auth callback, webhooks
│   │   │   ├── components/
│   │   │   │   ├── primitives/     # Button, Input, Sheet, Skeleton — no domain knowledge
│   │   │   │   ├── outfit/         # OutfitCard, SwatchRail, SlotTile, ScoreBreakdown
│   │   │   │   ├── styling/        # BriefComposer, ClarifyPrompt, RefinementBar
│   │   │   │   └── layout/
│   │   │   ├── features/           # feature-scoped hooks + client state
│   │   │   ├── lib/                # api client, supabase client, formatters
│   │   │   ├── hooks/
│   │   │   ├── styles/tokens.css   # design tokens, single source of truth
│   │   │   └── types/              # generated from OpenAPI — never hand-written
│   │   └── package.json
│   │
│   └── api/                              # FastAPI
│       ├── app/
│       │   ├── main.py
│       │   ├── core/               # config, security, logging, exceptions
│       │   ├── api/v1/routes/      # thin HTTP layer, no logic
│       │   ├── schemas/            # Pydantic request/response models
│       │   ├── models/             # SQLAlchemy ORM
│       │   ├── services/           # ALL business logic lives here
│       │   │   ├── intent/         # brief parsing
│       │   │   ├── constraints/    # budget allocation, season rules
│       │   │   ├── retrieval/      # SQL + vector candidate fetch
│       │   │   ├── assembly/       # beam search, scoring  ← the crown jewel
│       │   │   ├── scoring/        # colour, formality, occasion, budget, trend
│       │   │   ├── stylist/        # LLM rerank + rationale + validator
│       │   │   └── profile/        # style profile updates from feedback
│       │   ├── integrations/       # llm/, weather/, embeddings/ — all behind interfaces
│       │   ├── repositories/       # DB access, keeps SQL out of services
│       │   └── workers/            # embedding backfill, catalogue ingest
│       ├── alembic/                # migrations, checked in, always
│       ├── tests/
│       │   ├── unit/               # scoring functions — deterministic, fast, thorough
│       │   ├── integration/
│       │   └── fixtures/
│       └── pyproject.toml
│
├── packages/
│   └── shared-types/               # generated TS types from OpenAPI schema
│
├── evals/                          # THE differentiator
│   ├── datasets/golden_briefs.jsonl
│   ├── rubrics/
│   ├── runners/
│   └── results/                    # committed, versioned, so improvement is visible
│
├── data/
│   ├── ingest/                     # catalogue loaders behind one interface
│   ├── enrich/                     # colour extraction, formality tagging, embedding gen
│   └── seeds/
│
└── infra/
    ├── docker-compose.yml          # local postgres + pgvector
    └── github/workflows/           # lint, typecheck, test, eval-on-PR
```

**Conventions to fix now, not later:**
- Routes contain no logic. If a route function is longer than fifteen lines, logic leaked.
- Services never import FastAPI. They are plain Python and therefore unit-testable without HTTP.
- Every external dependency (LLM, weather, embeddings) sits behind an interface with a fake implementation for tests. This is what lets the eval suite run offline and deterministically.
- Frontend types are generated from the OpenAPI schema. A hand-maintained duplicate type will drift and you will lose an afternoon to it.

---

## 9. Database Schema

Postgres 15+ with `pgvector` and `pg_trgm`. All IDs are UUIDs. All tables carry `created_at`; mutable tables carry `updated_at`.

### 9.1 Identity and profile

**`profiles`** — extends `auth.users`
| Column | Type | Notes |
|---|---|---|
| id | uuid PK | FK → auth.users.id |
| display_name | text | |
| gender_presentation | text | enum: masc / femme / neutral / unspecified — drives catalogue filtering |
| city | text | for weather |
| birth_year | smallint | nullable, soft signal only |
| default_budget_min / _max | int | INR paise or rupees — **pick one and document it** |
| style_vector | vector(768) | learned centroid of liked outfits, null until enough feedback |
| color_prefs | jsonb | `{liked: [], avoided: [], undertone: "warm"\|"cool"\|"neutral"\|null}` |
| formality_bias | numeric | −1.0…1.0, adjusted by feedback |
| sizes | jsonb | `{top:"M", bottom:"32", shoe:"9"}` |
| onboarding_complete | bool | |

Selfie images are never stored. Only `color_prefs.undertone` and a contrast level persist.

### 9.2 Catalogue

**`brands`** — id, name, slug, tier (`value`/`mid`/`premium`), country

**`categories`** — hierarchical, self-referencing
| Column | Type | Notes |
|---|---|---|
| id | uuid PK | |
| parent_id | uuid FK | null for roots |
| slot | text | enum: `top` / `bottom` / `footwear` / `accessory` / `outerwear` / `fullbody` — **this is the field assembly uses**, not the display name |
| name, slug | text | |
| layer_order | smallint | for future layering logic |

`fullbody` (dresses, kurta sets) matters: a look with a dress has no bottom slot. Handle this in assembly from day one or you will retrofit it painfully.

**`products`**
| Column | Type | Notes |
|---|---|---|
| id | uuid PK | |
| external_id | text UNIQUE | source system ID, for idempotent re-ingest |
| source | text | `dataset` / `affiliate:amazon` / `manual` |
| brand_id, category_id | uuid FK | |
| title, description | text | |
| gender | text | enum |
| price_inr | int | current |
| mrp_inr | int | for discount display |
| currency | char(3) | default INR — do it now, migrating currency later is misery |
| primary_color | text | canonical name |
| primary_color_lab | numeric[3] | **precomputed LAB — do not convert at query time** |
| secondary_colors | jsonb | array of {name, lab, coverage} |
| pattern | text | solid / striped / checked / printed / textured |
| formality_score | smallint | 1–5, see §9.6 |
| season_tags | text[] | summer / monsoon / winter / all |
| occasion_tags | text[] | wedding / office / casual / party / festive / sport |
| fabric | text | |
| image_url, image_urls | text / text[] | |
| is_active | bool | soft delete; never hard-delete a product referenced by a saved outfit |
| attributes | jsonb | source-specific overflow |

Indexes: `(category_id, gender, price_inr)`, GIN on `occasion_tags`, GIN on `season_tags`, trigram on `title`.

**`product_variants`** — id, product_id, size, sku, stock_qty, price_override. Thin in V1, load-bearing for size recommendation in V2.

**`product_embeddings`** — product_id PK/FK, embedding `vector(768)`, model_version text, generated_at. Separated from `products` so re-embedding with a new model is an additive migration, not a destructive one. IVFFlat or HNSW index on the vector column.

**`trend_tags`** — id, label, description, season, valid_from, valid_to, weight. Manually curated and dated. Honest.

**`product_trend_tags`** — join table, product_id + trend_tag_id + confidence.

### 9.3 Styling session

**`style_briefs`**
| Column | Type | Notes |
|---|---|---|
| id | uuid PK | |
| user_id | uuid FK | nullable — anonymous sessions must work |
| session_id | uuid | groups anonymous activity |
| raw_input | text | exactly what the user typed — invaluable for evals |
| occasion | text | |
| budget_min, budget_max | int | |
| style_keywords | text[] | |
| color_prefs | jsonb | |
| weather_snapshot | jsonb | `{temp_c, condition, humidity, fetched_at}` — **snapshot it**; a brief must be reproducible next month |
| brief_embedding | vector(768) | |
| parser_version | text | which prompt/model produced this |

Storing `raw_input` plus the parsed result gives you a free evaluation dataset for the intent parser. This costs nothing now and is expensive to add later.

**`outfits`**
| Column | Type | Notes |
|---|---|---|
| id | uuid PK | |
| brief_id, user_id | uuid FK | |
| rank | smallint | 1–3 within a response |
| total_price_inr | int | denormalised — prices change, saved outfits must not silently change |
| compatibility_score | numeric | |
| score_breakdown | jsonb | per-component scores — **this is what you show in the UI and the interview** |
| rationale | text | LLM output |
| llm_model, prompt_version | text | reproducibility |
| latency_ms | int | |
| token_cost | numeric | |
| is_saved | bool | |
| share_token | text UNIQUE | nullable, for public links |

**`outfit_items`** — outfit_id, product_id, slot, position, price_at_time_inr, was_locked bool. Composite PK (outfit_id, slot).

**`feedback`** — id, outfit_id, user_id, verdict (`up`/`down`/`saved`/`clicked_through`), reason_tags text[], free_text, created_at. Reason tags are a fixed enum so they are aggregatable.

**`conversations` / `messages`** — standard chat persistence; messages carry a nullable `brief_id` linking a turn to the recommendation it produced.

### 9.4 Wardrobe (V2, schema now)
**`wardrobe_items`** — id, user_id, image_url, category_id, colors, formality_score, notes. Defining this now keeps assembly generic over "candidate garments" rather than hard-coded to catalogue products, which is what makes V2 cheap.

### 9.5 Evaluation
**`eval_runs`** — id, git_sha, config jsonb, started_at, finished_at
**`eval_scores`** — run_id, brief_id, metric, value, judge_model, notes

Committing these results makes quality improvement *visible over time*. Almost nobody does this.

### 9.6 The two data problems you will underestimate

**`formality_score` and `occasion_tags` do not exist in any dataset.** You have to generate them for every SKU. Options: rule-based mapping from category and fabric (fast, crude), or a one-time batch LLM tagging pass over 4,000 products (~₹300–800, few hours, much better). Do the LLM pass, spot-check 100 by hand, and record the accuracy — that number is a talking point.

**Colour extraction is not `product.color`.** Dataset colour labels are noisy and coarse. Extract the dominant colour from the image (k-means on pixels, background-masked), convert to LAB, store both. Your entire colour-harmony score rests on this; if it is garbage, F4 is garbage.

---

## 10. API Design

**Base:** `/api/v1`. REST, JSON, plural nouns. Server-Sent Events for the streaming recommendation path.

### 10.1 Cross-cutting rules
- **Auth:** `Authorization: Bearer <supabase_jwt>`. Anonymous allowed on styling endpoints via `X-Session-Id`; anonymous sessions are claimable on signup.
- **Errors:** one envelope everywhere — `{error: {code, message, details, request_id}}`. `code` is a stable machine string (`BUDGET_TOO_LOW`, `NO_CANDIDATES`, `LLM_TIMEOUT`), because the frontend must branch on it. Never return a raw stack trace.
- **Idempotency:** `Idempotency-Key` header on POST /recommendations. Retries must not double-charge tokens.
- **Rate limits:** 10 recommendations/min authenticated, 3/min anonymous. Return `429` with `Retry-After`. Say this in an interview — unmetered LLM endpoints are how portfolio projects generate surprise invoices.
- **Pagination:** cursor-based on all list endpoints.
- **Versioning:** the `v1` prefix is not decoration; the response shape is a contract with generated TypeScript types.

### 10.2 Endpoints

| Method | Path | Purpose | Auth |
|---|---|---|---|
| POST | `/briefs/parse` | Free text → validated StyleBrief. Returns clarifying questions if incomplete. | Optional |
| POST | `/recommendations` | Brief → 3 outfits. `?stream=true` returns SSE. | Optional |
| GET | `/recommendations/{id}` | Fetch a completed set | Optional |
| POST | `/recommendations/{id}/refine` | Body: `{locked_slots, adjustments: {cheaper\|dressier\|swap_slot}}` → new set | Optional |
| GET | `/outfits/{id}` | Single outfit with full score breakdown | Optional |
| POST | `/outfits/{id}/save` | Save to lookbook | Required |
| POST | `/outfits/{id}/share` | Mint a share token | Required |
| GET | `/shared/{token}` | Public read-only outfit | None |
| POST | `/outfits/{id}/feedback` | Verdict + reason tags | Optional |
| GET | `/products/{id}` | Product detail | None |
| POST | `/search` | Semantic + filtered catalogue search | None |
| GET | `/profile` / PATCH `/profile` | Style profile read/update | Required |
| POST | `/profile/color-analysis` | multipart selfie → derived palette. **Never persists the image.** | Required |
| GET | `/lookbooks` | User's saved outfits | Required |
| GET | `/meta/occasions` \| `/meta/trends` | Taxonomy for UI chips | None |
| GET | `/health` \| `/health/deep` | Liveness; deep checks DB + LLM reachability | None |
| GET | `/admin/evals` \| `/admin/catalog/health` | Internal dashboards | Admin |

### 10.3 The two contracts that matter

**StyleBrief** (output of `/briefs/parse`, input to `/recommendations`):
```
{
  occasion: string,                 // canonical enum value
  occasion_confidence: number,
  budget: { min: int, max: int, currency: "INR" },
  style_keywords: string[],
  color_prefs: { liked: string[], avoided: string[] },
  gender_presentation: string,
  weather: { temp_c, condition, source, fetched_at } | null,
  formality_target: 1..5,
  missing_fields: string[],         // drives the inline clarify step
  clarifying_questions: string[]    // max 2, or empty
}
```

**Recommendation response:**
```
{
  brief_id, request_id,
  outfits: [{
    id, rank, total_price_inr,
    compatibility_score: 0..1,
    score_breakdown: { color, formality, occasion, budget, trend },
    rationale: string,
    items: [{ slot, product: {id, title, brand, price_inr, image_url,
                             primary_color, deep_link}, locked: bool }],
    swatches: [hex, ...]            // drives the signature UI element
  }],
  meta: { relaxed_constraints: string[], latency_ms, model, cached: bool }
}
```

`relaxed_constraints` is small and important: when the engine loosens a filter to find results, the UI can say so. Systems that silently ignore constraints feel broken; systems that explain themselves feel intelligent.

### 10.4 Streaming
SSE event sequence: `brief.parsed` → `candidates.retrieved` (counts only) → `outfit.assembled` (×3, full item data) → `rationale.delta` (token stream) → `done`. This is what makes a six-second pipeline feel fast. Build the non-streaming path first, then layer SSE on top — do not try to do both at once.

---

## 11. Component Architecture

### 11.1 System view

```
Browser (Next.js)
   │  Supabase JWT
   ▼
FastAPI  ── Routes (thin) ── Services (all logic) ── Repositories ── Postgres/pgvector
                                    │
                                    ├── Integrations: LLM │ Weather │ Embeddings
                                    └── Cache (Redis or Postgres-backed)
```

### 11.2 Recommendation pipeline — the internal contract
Each stage is a class with one public method, pure inputs and outputs, independently testable:

`IntentParser` → `ConstraintBuilder` → `CandidateRetriever` → `OutfitAssembler` → `StylistReranker` → `ResponseComposer`

`OutfitAssembler` depends only on a list of candidate garments and a constraint object. It does not know what an LLM or an HTTP request is. That single discipline is what makes V2 wardrobe integration a small change instead of a rewrite, and it is a strong architectural answer in an interview.

### 11.3 Frontend component tiers

**Tier 1 — primitives** (`components/primitives/`): Button, Input, Sheet, Skeleton, Tooltip, ScrollArea. No domain knowledge, no data fetching.

**Tier 2 — domain components** (`components/outfit/`, `components/styling/`):
- `BriefComposer` — the single input, chips, inline clarify
- `OutfitCard` — the core unit: swatch rail, 2×2 garment grid, price, score, rationale
- `SwatchRail` — **the signature element** (§12)
- `SlotTile` — one garment; hosts swap/lock affordances
- `ScoreBreakdown` — expandable, shows the five weighted components. Do not hide this; it is the proof the system is not a black box.
- `RefinementBar` — cheaper / dressier / regenerate
- `StreamingRationale` — token-streaming text with a stable reserved height (no layout shift)

**Tier 3 — feature containers** (`features/`): own data fetching and client state. `StylingSession` orchestrates brief → stream → results → refine.

**Tier 4 — routes** (`app/`): server components, auth, layout, data prefetch. Push `"use client"` as far down the tree as possible.

### 11.4 State
- **Server state:** TanStack Query. Do not reimplement caching.
- **Session state:** one `StylingSessionContext` — current brief, outfits, locked slots. Nothing more.
- **Global state:** none. If you reach for Redux here, the component boundaries are wrong.
- **URL state:** brief parameters live in the query string, so any result is shareable and refresh-safe.

---

## 12. UI Design System

**Direction:** *Gallery, not storefront.* Every screen is full of colourful garment photography. The interface chrome must therefore be **desaturated and cool** so that clothing is the only saturated thing on screen. This is a functional argument, not a taste one — a warm cream interface fights with warm garments and skin tones, which is precisely the wrong outcome for a styling product.

### 12.1 Signature element — the Swatch Rail
Every outfit card is fronted by a horizontal strip of the actual extracted colours of its four garments, proportioned by visual weight. It is borrowed from the textile colourway card and the paint chip — objects from the subject's own world.

It earns its place because it is **information, not decoration**: it is the visual rendering of the colour-harmony score the engine computed. Scanning three rails tells you which look is monochrome, which is high-contrast, which is neutral-anchored — before you have looked at a single garment. It is the one bold element; everything else stays quiet.

### 12.2 Layout
- 12-column grid, 1200 px max content width, 24 px gutters.
- Spacing scale, 4 px base: `4, 8, 12, 16, 24, 32, 48, 64, 96`. No arbitrary values.
- Generous vertical rhythm. Whitespace is the entire premium signal at this budget; you cannot afford custom photography, so you buy perceived quality with restraint.
- Outfit results: three cards, horizontally scrollable on mobile, three-up on desktop. **Never a masonry wall.** Pinterest is the inspiration for *mood*, not for density — the product's promise is fewer choices.
- Radius: 4 px on controls, 12 px on cards, 0 on images. Garment photos are hard-edged, like prints in a gallery.
- Borders: 1 px hairlines. Shadows only on elevated overlays, never on cards.

### 12.3 Motion
- Page-load: outfit cards stagger in at 60 ms intervals, 240 ms fade-and-rise. One orchestrated moment, nowhere else.
- Streaming rationale: text appears at a readable cadence, container height reserved so nothing shifts.
- Swap/lock: 160 ms crossfade on the slot tile only.
- `prefers-reduced-motion` disables all of it. Non-negotiable.

### 12.4 Voice
Confident, specific, never chatty. A stylist states an opinion.
- Good: *"Olive and off-white keeps this quiet enough for an office offsite. The suede sneaker stops it reading corporate."*
- Bad: *"Great choice! Here are some awesome outfits you might love! ✨"*

Errors direct, never apologise: *"Nothing under ₹1,500 works as a full look. Two items at ₹1,400, or the full look at ₹2,200."*
Empty states invite: *"No saved looks yet. Style something and save it here."*

### 12.5 Accessibility floor
WCAG AA contrast on all text. Visible keyboard focus rings — a 2 px accent outline, never `outline: none`. Full keyboard operation of swap/lock. Alt text generated from product title plus colour. Colour is never the sole carrier of meaning; the compatibility score is always a number, not just a hue.

---

## 13. Colour Palette

Six values. Cool, quiet, garment-neutral.

| Token | Hex | Role |
|---|---|---|
| `--ink` | `#15171B` | Primary text, dark surfaces. Cool near-black, never `#000` |
| `--slate` | `#5C6169` | Secondary text, metadata, labels |
| `--paper` | `#FAFAF9` | Page background. Neutral-cool off-white, deliberately not cream |
| `--mist` | `#EDEEEB` | Card surfaces, skeletons, chip fills |
| `--line` | `#DCDDD9` | Hairline borders, dividers |
| `--viridian` | `#12594A` | The single accent: primary actions, focus rings, active states |

**Why viridian.** It is deep enough to hold AA contrast on `--paper`, cool enough not to compete with warm garments, and it reads couture rather than SaaS. The obvious defaults were rejected on purpose: terracotta-on-cream is the current AI-generated house style and a reviewer will clock it; electric indigo reads generic-AI-startup; acid green on black reads crypto.

**Semantic tokens** (derive, never hardcode):
`--success #2E6B4F` · `--warning #8A6A1F` · `--danger #8B2F2A` · `--focus` = `--viridian`

**Score colours** are a three-stop ramp from `--slate` (weak) to `--viridian` (strong), always paired with a number.

**Dark mode:** `--ink` becomes the background, `--paper` the text, `--viridian` lightens to `#3E8F79` to hold contrast. Design light-first and derive dark; doing both simultaneously doubles the work and halves the quality of each.

**Rule:** garment images are the only saturated pixels on screen. If a UI element competes with a product photo, the UI element is wrong.

---

## 14. Typography

Three faces, three jobs. All self-hosted via `next/font` — no external font requests, no layout shift.

| Role | Face | Rationale |
|---|---|---|
| Display | **Instrument Serif** | Editorial, high-contrast, fashion-adjacent, and not the Playfair/Cormorant pairing that appears on every AI-generated landing page. Used with restraint — hero, section headers, occasion names only |
| Body / UI | **Geist Sans** | Neutral geometric grotesque, excellent at small sizes, native to the Vercel ecosystem. Carries every label, button, and paragraph |
| Data | **Geist Mono** | Prices, scores, budgets. Tabular numerals align vertically across three outfit cards, which makes cost comparison instant. This is a functional choice, not a stylistic one |

### 14.1 Type scale (1.25 ratio, 16 px base)

| Token | Size / Line height | Face | Use |
|---|---|---|---|
| `display-xl` | 56/60, −0.02em | Instrument Serif | Hero only |
| `display-l` | 40/44, −0.015em | Instrument Serif | Page titles |
| `heading-m` | 28/34 | Instrument Serif | Section headers |
| `heading-s` | 20/28 | Geist Sans 600 | Card titles |
| `body-l` | 17/28 | Geist Sans 400 | Styling rationale — the text people actually read |
| `body-m` | 15/24 | Geist Sans 400 | Default |
| `body-s` | 13/20 | Geist Sans 400 | Metadata |
| `label` | 12/16, +0.08em, uppercase | Geist Sans 500 | Slot labels: TOP / BOTTOM / FOOTWEAR |
| `data-l` | 24/28 | Geist Mono 500 | Total cost |
| `data-m` | 15/20 | Geist Mono 400 | Item prices, scores |

### 14.2 Rules
- Two type sizes maximum per component. More reads as chaos.
- Measure capped at 68 characters for the rationale. Longer lines destroy readability, and the rationale is the highest-value text in the product.
- Uppercase only at `label` size and only with tracking applied.
- Mobile: `display-xl` → 36/40, everything else holds. Do not scale the whole system down.

---

## 15. Development Roadmap

Ten weeks at part-time pace. Each phase has an exit criterion. **If a phase fails its criterion, fix it before advancing — a half-built feature is worse than an absent one.**

### Phase 0 — Foundations (Week 1)
Monorepo, Docker Postgres + pgvector, Alembic, FastAPI skeleton with `/health`, Next.js skeleton with design tokens, Supabase project, CI running lint/typecheck/test, ADRs 0001–0004 written.
**Exit:** an authenticated round trip — browser → JWT → FastAPI → DB → browser.

### Phase 1 — Catalogue (Week 2) ← *the phase everyone underestimates*
Source and license the dataset. Build the ingestion adapter. Extract dominant colours to LAB. Run the batch LLM tagging pass for `formality_score` and `occasion_tags`. Generate embeddings. Hand-audit 100 SKUs and record the accuracy.
**Exit:** 2,500+ products queryable, colour and formality verified on a sample, semantic search returning sane results from a script.
**Kill criterion:** if colour extraction or formality tagging is unusable, stop. Every downstream feature depends on this and no amount of prompt engineering fixes bad catalogue data.

### Phase 2 — Deterministic engine, no LLM (Week 3)
Constraint builder, budget allocation, hybrid retrieval, beam-search assembly, the five-component scorer. Comprehensive unit tests on scoring — these are fast, deterministic, and the most valuable tests in the repo.
**Exit:** a CLI command takes a hard-coded brief and prints three scored, sensible outfits with a full breakdown. **No LLM anywhere in the pipeline yet.** If it does not work here, an LLM will not save it.

### Phase 3 — Evaluation harness (Week 4)
Thirty golden briefs across occasions and budgets. Automated metrics (§16). LLM-as-judge with a written rubric. Results committed. Wire into CI.
**Exit:** `make eval` prints a scorecard. You now have a baseline, which means every later change is measurable rather than vibes-based.

### Phase 4 — LLM layer (Week 5)
Intent parser with structured output and a deterministic fallback. Stylist reranker with grounding validation. Provider interface with OpenAI and Gemini implementations. Response caching. Cost and latency logging per request.
**Exit:** free text in, three grounded outfits out, zero hallucinated products across the full golden set, p95 under 6 s.

### Phase 5 — Core UI (Weeks 6–7)
Design tokens, primitives, BriefComposer, OutfitCard, SwatchRail, ScoreBreakdown, results layout, refinement controls, degraded states, mobile.
**Exit:** the full flow works end to end in a browser, on a phone, with every degraded path handled.

### Phase 6 — Streaming, auth, persistence (Week 8)
SSE, skeleton-to-content transitions, Supabase auth flow, lookbook, share links, feedback capture and profile updates.
**Exit:** a returning user's feedback demonstrably changes the next recommendation. **Prove this in the demo video** — it is the single most convincing thirty seconds you can record.

### Phase 7 — Search, selfie, admin (Week 9)
Semantic search UI. Colour analysis (in-memory, skippable, consented). Minimal admin: eval history, catalogue health, cost dashboard.
**Exit:** all three shipped, or cut cleanly. No stubs in a portfolio repo.

### Phase 8 — Production polish (Week 10)
Rate limiting, error boundaries, Sentry, keep-warm, load test at 20 concurrent, README with architecture diagram and honest scope statement, 90-second demo video, deploy.
**Exit:** a stranger clones the repo, runs one command, gets a working local instance.

### Cut list, in order, if you fall behind
Admin dashboard → selfie analysis → semantic search UI → share links → streaming (ship the non-streaming path). **Never cut:** the eval harness, the score breakdown UI, the feedback loop. Those three are the entire differentiation.

---

## 16. Evaluation Strategy *(not in your original list — it is the most important section)*

Anyone can build a UI that calls an LLM. Almost nobody can answer "how do you know it is good?" That question is the interview.

### 16.1 Golden dataset
Thirty to fifty hand-written briefs spanning occasions, budgets (₹1,500 → ₹15,000), seasons, and gender presentations, including adversarial ones: impossible budgets, contradictory constraints, nonsense input, prompt injection attempts.

### 16.2 Automated metrics — deterministic, no LLM needed
| Metric | Target |
|---|---|
| Budget compliance — total within stated range | 100% |
| Slot completeness — every look has a legal slot set | 100% |
| Hallucination rate — product IDs not in the candidate set | **0%** |
| Duplicate rate — same product across the three outfits | <10% |
| Diversity — mean pairwise embedding distance across the three | above threshold |
| Formality variance — spread within a look | ≤1 |
| p95 latency, cost per recommendation | <6 s, tracked |

The hallucination metric is the one to lead with. "Zero hallucinated products across fifty briefs, enforced by a validator, verified in CI" is a sentence that ends a line of questioning.

### 16.3 LLM-as-judge
A separate model, a written rubric, scoring occasion appropriateness / colour coherence / rationale quality on 1–5. Calibrate against your own manual scores on twenty examples first and **report the agreement rate** — a judge you have not calibrated is a number you cannot defend.

### 16.4 Human evaluation
Fifteen outfits, five friends, blind A/B against a random-but-filtered baseline. Small n, and you say so. A small honest study beats a large fake one.

### 16.5 Regression testing in CI
Evals run on every PR touching the pipeline. A scoring change that improves colour harmony but breaks budget compliance gets caught by a machine, not by you three weeks later.

---

## 17. Risk Register

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Catalogue data quality (colour, formality) is poor | High | Fatal | Phase 1 kill criterion; hand-audit 100 SKUs before proceeding |
| LLM hallucinates products | Certain without guardrails | Fatal to credibility | Grounding validator; hallucination metric in CI |
| Combinatorial explosion in assembly | Medium | High | Beam search with pruning, hard candidate caps, latency budget per stage |
| Render cold start ruins the live demo | High | High | Keep-warm cron, paid tier before demos, or drop Render |
| LLM cost overrun | Medium | Medium | Rate limits, aggressive caching, cheap models for reranking, cost logged per request |
| Scope creep across twelve features | **Very high** | Fatal | The cut list is pre-agreed in §15 and not renegotiated at week 8 |
| Selfie/biometric handling | Medium | High | Never persist images; derived values only; explicit consent |
| Weather API rate limits | Medium | Low | Cache 1 h per city; month-based seasonal fallback |
| Dataset licence prohibits use | Low | High | Verify the licence in week 1, record it in the README |

---

## 18. How this gets interrogated

The portfolio goal is explicit, so here is the actual exam. Rehearse these until each answer is thirty seconds.

1. **"Where does the catalogue come from?"** — The first question, every time. Answer in one sentence, disclose that it is seeded, explain the affiliate-feed swap path.
2. **"So it's a GPT wrapper?"** — The trap question. The answer is §0.2: retrieval-first, the LLM never selects products, the assembly scorer is deterministic and here is its breakdown. Have the score breakdown on screen.
3. **"How do you know the recommendations are good?"** — §16. Show the committed scorecard.
4. **"What happens at 100k products instead of 4k?"** — Retrieval already uses an indexed vector search; beam width and candidate caps are configuration; the bottleneck moves to embedding generation, which is a batch job. Know your index type and why.
5. **"What is your p95 latency and cost per request?"** — Have the numbers. Not having them is the failure.
6. **"Why Postgres instead of a vector database?"** — Scale does not justify separate infrastructure; one consistency model, one backup. Naming when *not* to add a system is the senior signal.
7. **"What broke?"** — Have a real answer with a real fix. Colour extraction returning background pixels instead of garment pixels is a good one, because the fix (background masking) is concrete and the failure mode is non-obvious.
8. **"What would you build next and why?"** — Wardrobe integration, because styling around items the user already owns is the only version of this with a defensible retention story.

**The trap to avoid:** claiming a feature works better than it does. One overstated claim reframes everything else you said as marketing. Say "the compatibility score is a weighted heuristic, not a learned model, and here is how I would learn it with feedback data" — that answer is stronger than pretending it is ML.

---

## Appendix A — Open decisions blocking Phase 0

1. Catalogue source: dataset vs affiliate feed. **Blocks everything.**
2. Currency storage unit: rupees or paise. Pick one, write it down.
3. LLM provider for the tagging pass, with a cost ceiling.
4. Render paid tier vs Vercel functions vs keep-warm hack.
5. Anonymous-first or auth-gated. Recommendation: anonymous-first, since a login wall before the demo destroys conversion for a portfolio project.
6. Ethnicwear in scope for V1. Recommendation: yes for occasion coverage, no for its own assembly rules — treat a kurta set as `fullbody`.
