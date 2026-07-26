# syntax=docker/dockerfile:1
#
# Build context is the MONOREPO ROOT, not apps/web — this app lives in an
# npm-workspaces monorepo, so the root package.json and package-lock.json
# are required to install correctly. Build with:
#   docker build -f apps/web/Dockerfile .
# (docker-compose.yml is already configured with the right context.)

# ---- Dependencies -------------------------------------------------------------
FROM node:22-slim AS deps
WORKDIR /repo
COPY package.json package-lock.json ./
COPY apps/web/package.json apps/web/package.json
COPY packages/shared-types/package.json packages/shared-types/package.json
RUN npm ci

# ---- Builder --------------------------------------------------------------------
FROM node:22-slim AS builder
WORKDIR /repo
COPY --from=deps /repo/node_modules ./node_modules
COPY --from=deps /repo/apps/web/node_modules ./apps/web/node_modules
COPY . .

# This value is inlined into the client bundle at build time (see
# src/lib/config.ts for why the *server-only* API URL is intentionally
# NOT one of these). No NEXT_PUBLIC_ vars exist yet in Sprint 0; this
# ARG/ENV pair is the seam later sprints use once one is needed.
ARG NEXT_PUBLIC_API_URL
ENV NEXT_PUBLIC_API_URL=${NEXT_PUBLIC_API_URL}

RUN npm run build --workspace=apps/web

# ---- Runtime ---------------------------------------------------------------------
FROM node:22-slim AS runtime
WORKDIR /app

RUN groupadd --system app && useradd --system --gid app --no-create-home app

# `output: "standalone"` traces only the files actually needed at runtime.
# Static assets and public/ are excluded from that trace by design and
# must be copied in separately — see Next.js docs on standalone output.
COPY --from=builder /repo/apps/web/.next/standalone ./
COPY --from=builder /repo/apps/web/.next/static ./apps/web/.next/static
COPY --from=builder /repo/apps/web/public ./apps/web/public

RUN chown -R app:app /app
USER app

ENV PORT=3000 \
    HOSTNAME=0.0.0.0
EXPOSE 3000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD node -e "require('http').get('http://localhost:3000', r => process.exit(r.statusCode < 500 ? 0 : 1)).on('error', () => process.exit(1))"

# The standalone trace preserves the monorepo-relative path to the app.
CMD ["node", "apps/web/server.js"]
