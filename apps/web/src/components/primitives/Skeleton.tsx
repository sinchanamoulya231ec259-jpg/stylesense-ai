import { type ComponentProps } from "react";

import { cn } from "@/lib/cn";

/**
 * A pulsing placeholder block for content that hasn't loaded yet.
 *
 * Not used anywhere on the Sprint 1 landing page — a static marketing page
 * has nothing to wait on. This exists because the sprint calls for reusable
 * loading-state primitives, and this is the one every future data-backed
 * screen (outfit cards, the lookbook, search results) will reach for.
 */
export function Skeleton({ className, ...props }: ComponentProps<"div">) {
  return (
    <div
      role="status"
      aria-label="Loading"
      className={cn(
        "animate-pulse rounded-control bg-surface",
        className,
      )}
      {...props}
    />
  );
}
