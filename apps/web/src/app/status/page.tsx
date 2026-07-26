import type { Metadata } from "next";

import { Container } from "@/components/primitives/Container";
import { config } from "@/lib/config";

export const metadata: Metadata = {
  title: "System status",
};

/**
 * Shape of the FastAPI /health response.
 *
 * This is hand-written and temporary. Once the API surface grows beyond a
 * health check (Sprint 4+), response types move to `packages/shared-types`
 * and are generated from the backend's OpenAPI schema so the two apps can
 * never drift out of sync. See packages/shared-types/README.md.
 */
interface HealthResponse {
  status: "ok";
  service: string;
}

type HealthCheckResult =
  | { state: "reachable"; body: HealthResponse }
  | { state: "unreachable"; error: string };

async function checkApiHealth(): Promise<HealthCheckResult> {
  try {
    const response = await fetch(`${config.apiUrl}/health`, {
      cache: "no-store",
    });

    if (!response.ok) {
      return {
        state: "unreachable",
        error: `API responded with HTTP ${response.status}`,
      };
    }

    const body = (await response.json()) as HealthResponse;
    return { state: "reachable", body };
  } catch (cause) {
    const message = cause instanceof Error ? cause.message : "Unknown error";
    return { state: "unreachable", error: message };
  }
}

/**
 * Internal diagnostics page, not linked from navigation. Confirms the
 * frontend can reach the backend — useful when setting up a local
 * environment or debugging a deployment, not part of the product itself.
 */
export default async function StatusPage() {
  const health = await checkApiHealth();

  return (
    <Container className="flex flex-col items-center gap-6 py-24 text-center">
      <h1 className="text-heading-m font-display text-foreground">
        System status
      </h1>
      <p className="max-w-md text-body-m text-muted-foreground">
        Internal diagnostics page confirming the frontend can reach the
        backend. Not part of the product experience.
      </p>

      <div className="rounded-card border border-border bg-surface px-6 py-4 text-left">
        <p className="text-body-m font-medium text-foreground">
          API connectivity
        </p>
        {health.state === "reachable" ? (
          <p className="mt-1 text-body-s text-success">
            Reachable — service &ldquo;{health.body.service}&rdquo; reported
            status &ldquo;{health.body.status}&rdquo;.
          </p>
        ) : (
          <p className="mt-1 text-body-s text-danger">
            Unreachable — {health.error}. Is the API running at{" "}
            {config.apiUrl}?
          </p>
        )}
      </div>
    </Container>
  );
}
