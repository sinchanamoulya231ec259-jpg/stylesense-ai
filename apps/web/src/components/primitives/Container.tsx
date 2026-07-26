import { type ComponentProps } from "react";

import { cn } from "@/lib/cn";

/**
 * Constrains content to the spec's 1200px max width with 24px gutters
 * (spec §12.2). Every top-level page section should wrap its content in
 * this, once, rather than each section choosing its own width and padding.
 */
export function Container({ className, ...props }: ComponentProps<"div">) {
  return (
    <div
      className={cn("mx-auto w-full max-w-[1200px] px-6", className)}
      {...props}
    />
  );
}
