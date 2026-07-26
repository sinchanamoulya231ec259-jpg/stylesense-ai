import { cva, type VariantProps } from "class-variance-authority";
import { type ComponentProps } from "react";

import { cn } from "@/lib/cn";

export const buttonVariants = cva(
  [
    "inline-flex items-center justify-center gap-2 whitespace-nowrap",
    "rounded-control font-sans font-medium",
    "transition-colors duration-150",
    "disabled:pointer-events-none disabled:opacity-50",
  ].join(" "),
  {
    variants: {
      variant: {
        primary: "bg-accent text-accent-foreground hover:opacity-90",
        secondary:
          "border border-border bg-transparent text-foreground hover:bg-surface",
        ghost: "text-foreground hover:bg-surface",
      },
      size: {
        sm: "h-9 px-3 text-body-s",
        md: "h-11 px-5 text-body-m",
        lg: "h-12 px-7 text-body-l",
      },
    },
    defaultVariants: {
      variant: "primary",
      size: "md",
    },
  },
);

export interface ButtonProps
  extends ComponentProps<"button">,
    VariantProps<typeof buttonVariants> {}

/**
 * Use for actions the user takes on the current page (submit, open a menu,
 * dismiss a dialog). For navigation to a different route, apply
 * `buttonVariants(...)` to a Next.js `Link` instead — see
 * `components/marketing/Hero.tsx` for an example. Styling the same way in
 * both cases keeps them visually indistinguishable to the user, which is
 * correct: what differs is the underlying element, not the appearance.
 */
export function Button({
  className,
  variant,
  size,
  ...props
}: ButtonProps) {
  return (
    <button
      className={cn(buttonVariants({ variant, size }), className)}
      {...props}
    />
  );
}
