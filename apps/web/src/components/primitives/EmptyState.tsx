import { type ReactNode } from "react";

import { cn } from "@/lib/cn";

interface EmptyStateProps {
  icon?: ReactNode;
  title: string;
  description?: string;
  action?: ReactNode;
  className?: string;
}

/**
 * Not used on the Sprint 1 landing page — there's no user data yet for
 * anything to be empty. Built now as the reusable primitive future screens
 * with real data will need: an empty lookbook, a search with no matches.
 *
 * Per spec §12.4: an empty state is an invitation to act, not an apology.
 * Don't pass description copy that starts with "Sorry" or "Oops."
 */
export function EmptyState({
  icon,
  title,
  description,
  action,
  className,
}: EmptyStateProps) {
  return (
    <div
      className={cn(
        "flex flex-col items-center gap-3 rounded-card border border-border px-8 py-16 text-center",
        className,
      )}
    >
      {icon ? (
        <div aria-hidden="true" className="text-muted-foreground">
          {icon}
        </div>
      ) : null}
      <p className="text-heading-s font-medium text-foreground">{title}</p>
      {description ? (
        <p className="max-w-sm text-body-m text-muted-foreground">
          {description}
        </p>
      ) : null}
      {action ? <div className="mt-2">{action}</div> : null}
    </div>
  );
}
