/**
 * Centralised environment configuration for the web app.
 *
 * Every environment variable the app depends on is read exactly once, here,
 * and validated at import time. This is the single place that knows the
 * *names* of env vars; the rest of the app imports `config` and never
 * touches `process.env` directly. That keeps a missing variable a loud,
 * immediate boot-time error instead of a silent `undefined` deep in a
 * component tree.
 */

function requireEnv(name: string, value: string | undefined): string {
  if (!value || value.trim().length === 0) {
    throw new Error(
      `Missing required environment variable: ${name}. ` +
        `Check apps/web/.env.local against apps/web/.env.example.`,
    );
  }
  return value;
}

export const config = {
  /**
   * Base URL of the FastAPI backend, e.g. http://localhost:8000.
   * No trailing slash — callers append their own leading slash.
   *
   * Deliberately NOT prefixed `NEXT_PUBLIC_`: every current caller of this
   * value runs inside a Server Component (see app/page.tsx), so the URL is
   * read fresh from the container/host environment at request time and
   * never shipped to the browser bundle. `NEXT_PUBLIC_` variables are
   * inlined at *build* time — using that prefix here would have meant
   * baking a URL into the Docker image at build time instead of reading
   * it at container start, and would leak an internal service address to
   * the client for no reason.
   *
   * If a future sprint adds a Client Component that calls the API
   * directly from the browser, that call needs its own
   * `NEXT_PUBLIC_API_URL` — add it alongside this one, don't repurpose it.
   */
  apiUrl: requireEnv("API_URL", process.env.API_URL),

  /**
   * Same backend, but readable from the browser bundle. Needed now that
   * the /style page's form submits directly from client-side JS, not
   * from a Server Component. Kept separate from `apiUrl` on purpose —
   * see the comment above.
   */
  publicApiUrl: requireEnv(
    "NEXT_PUBLIC_API_URL",
    process.env.NEXT_PUBLIC_API_URL,
  ),
} as const;
