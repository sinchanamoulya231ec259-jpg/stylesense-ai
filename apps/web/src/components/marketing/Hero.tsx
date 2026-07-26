import Link from "next/link";

import { buttonVariants } from "@/components/primitives/Button";
import { SwatchRail, type Swatch } from "@/components/primitives/SwatchRail";
import { cn } from "@/lib/cn";

interface ExampleLook {
  occasion: string;
  formality: string;
  swatches: Swatch[];
}

/**
 * Hardcoded, clearly-labeled illustrative examples — not real recommendations.
 * There is no catalog or recommendation engine yet (Sprint 4+). These exist
 * to give the hero's signature visual something concrete to show.
 */
const EXAMPLE_LOOKS: ExampleLook[] = [
  {
    occasion: "Office offsite",
    formality: "Smart casual",
    swatches: [
      { color: "#EDEAE2", weight: 3, label: "Top" },
      { color: "#3F4A3D", weight: 2, label: "Bottom" },
      { color: "#8B7355", weight: 2, label: "Footwear" },
      { color: "#15171B", weight: 1, label: "Accessory" },
    ],
  },
  {
    occasion: "Wedding reception",
    formality: "Festive",
    swatches: [
      { color: "#6B2737", weight: 3, label: "Top" },
      { color: "#1B1B1F", weight: 2, label: "Bottom" },
      { color: "#C9A870", weight: 1, label: "Accessory" },
      { color: "#2B2320", weight: 2, label: "Footwear" },
    ],
  },
  {
    occasion: "First date",
    formality: "Casual",
    swatches: [
      { color: "#2A3A4A", weight: 3, label: "Top" },
      { color: "#D8D2C4", weight: 2, label: "Bottom" },
      { color: "#5C4A3D", weight: 2, label: "Footwear" },
      { color: "#1D2026", weight: 1, label: "Accessory" },
    ],
  },
];

export function Hero() {
  return (
    <section className="pb-20 pt-16 md:pb-28 md:pt-24">
      <div className="mx-auto flex max-w-[1200px] flex-col items-center px-6 text-center">
        <p
          className="animate-stagger-in text-label uppercase text-muted-foreground"
          style={{ animationDelay: "0ms" }}
        >
          AI-powered personal styling
        </p>

        <h1
          className="animate-stagger-in mt-4 max-w-3xl text-display-l font-display text-foreground md:text-display-xl"
          style={{ animationDelay: "60ms" }}
        >
          Tell us the occasion. We&rsquo;ll tell you what to wear.
        </h1>

        <p
          className="animate-stagger-in mt-6 max-w-xl text-body-l text-muted-foreground"
          style={{ animationDelay: "120ms" }}
        >
          Describe where you&rsquo;re headed, your budget, and your style.
          Get three complete outfits — top, bottom, footwear, and
          accessories — with an honest explanation for each.
        </p>

        <div
          className="animate-stagger-in mt-8 flex flex-col gap-3 sm:flex-row"
          style={{ animationDelay: "180ms" }}
        >
          <Link href="/style" className={cn(buttonVariants({ size: "lg" }))}>
            Start styling
          </Link>
          <a
            href="#how-it-works"
            className={cn(
              buttonVariants({ variant: "secondary", size: "lg" }),
            )}
          >
            See how it works
          </a>
        </div>

        <div
          className="animate-stagger-in mt-16 grid w-full gap-4 sm:grid-cols-3"
          style={{ animationDelay: "240ms" }}
        >
          {EXAMPLE_LOOKS.map((look) => (
            <div
              key={look.occasion}
              className="flex flex-col gap-3 rounded-card border border-border bg-surface p-5 text-left"
            >
              <SwatchRail swatches={look.swatches} />
              <div>
                <p className="text-body-m font-medium text-foreground">
                  {look.occasion}
                </p>
                <p className="text-body-s text-muted-foreground">
                  {look.formality}
                </p>
              </div>
            </div>
          ))}
        </div>
        <p
          className="animate-stagger-in mt-4 text-body-s text-muted-foreground"
          style={{ animationDelay: "280ms" }}
        >
          Illustrative examples — live recommendations arrive in a later
          sprint.
        </p>
      </div>
    </section>
  );
}
