# @stylesense/shared-types

Intentionally empty in Sprint 0.

Per the spec (docs/00-spec.md §8), this package will hold TypeScript types
generated from the FastAPI OpenAPI schema, so the frontend and backend can
never drift out of sync on request/response shapes.

Codegen is wired up once the API has endpoints worth generating types for
(Sprint 4, when `/briefs/parse` and `/recommendations` exist). Until then,
the web app uses small hand-written local types for the one endpoint that
exists (`/health`) — see `apps/web/src/app/page.tsx`.

Do not hand-write types here once codegen is active. A hand-maintained
duplicate of a generated type is exactly the kind of drift this package
exists to prevent.
