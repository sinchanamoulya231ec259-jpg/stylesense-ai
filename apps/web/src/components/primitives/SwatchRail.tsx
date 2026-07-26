import { cn } from "@/lib/cn";

export interface Swatch {
  /** Any valid CSS color, typically a hex extracted from a garment image. */
  color: string;
  /** Relative visual weight within the rail. Values are normalized, so they
   * don't need to sum to any particular total. */
  weight: number;
  /** Optional label, e.g. a garment slot name, for accessible descriptions. */
  label?: string;
}

interface SwatchRailProps {
  swatches: Swatch[];
  className?: string;
  /**
   * Pass a description when the rail conveys real information (e.g. an
   * actual outfit's color-harmony breakdown) so assistive tech announces
   * it. Omit for purely decorative/illustrative use — the rail is then
   * hidden from the accessibility tree and any adjacent copy carries the
   * meaning instead.
   */
  accessibleLabel?: string;
}

/**
 * A horizontal strip of color, proportioned by visual weight — borrowed
 * from the textile colorway card and paint chip (spec §12.1). It renders
 * the same shape whether it's illustrating a marketing concept or, later,
 * an actual computed color-harmony score: this component only ever knows
 * about colors and proportions, never about products.
 */
export function SwatchRail({
  swatches,
  className,
  accessibleLabel,
}: SwatchRailProps) {
  const total = swatches.reduce((sum, s) => sum + s.weight, 0) || 1;

  return (
    <div
      className={cn(
        "flex h-3 w-full overflow-hidden rounded-control",
        className,
      )}
      role={accessibleLabel ? "img" : undefined}
      aria-label={accessibleLabel}
      aria-hidden={accessibleLabel ? undefined : true}
    >
      {swatches.map((swatch, index) => (
        <span
          key={`${swatch.color}-${index}`}
          style={{
            backgroundColor: swatch.color,
            width: `${(swatch.weight / total) * 100}%`,
          }}
        />
      ))}
    </div>
  );
}
