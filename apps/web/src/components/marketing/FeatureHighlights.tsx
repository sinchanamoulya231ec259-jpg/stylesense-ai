import {
  BookmarkPlus,
  CloudSun,
  MessagesSquare,
  RefreshCw,
  Search,
  SlidersHorizontal,
} from "lucide-react";
import { type ComponentType } from "react";

import { Container } from "@/components/primitives/Container";

interface Feature {
  icon: ComponentType<{ className?: string }>;
  title: string;
  description: string;
}

const FEATURES: Feature[] = [
  {
    icon: MessagesSquare,
    title: "Describe it in your own words",
    description:
      "No filters to configure. Say what the occasion is and what you're comfortable in — the rest gets figured out for you.",
  },
  {
    icon: SlidersHorizontal,
    title: "See why an outfit works",
    description:
      "Every look comes with a compatibility score you can expand — color harmony, formality, budget fit — not just a black-box suggestion.",
  },
  {
    icon: RefreshCw,
    title: "Lock, swap, adjust",
    description:
      "Like the shoes but not the shirt? Lock the shoes and regenerate around them, instead of starting over.",
  },
  {
    icon: CloudSun,
    title: "Weather and season aware",
    description:
      "A linen shirt isn't the answer in December. Recommendations account for where you are and what it's like outside.",
  },
  {
    icon: Search,
    title: "Search by feeling, not keyword",
    description:
      "\u201CSomething like this, but under \u20b91,500\u201D returns better results than filtering by eleven shades of beige.",
  },
  {
    icon: BookmarkPlus,
    title: "Save it, share it",
    description:
      "Keep a lookbook of outfits you've saved, or send a look to a friend with a link — no account required to view it.",
  },
];

export function FeatureHighlights() {
  return (
    <section id="features" className="scroll-mt-16 border-t border-border py-20 md:py-28">
      <Container>
        <div className="flex flex-col gap-2">
          <h2 className="max-w-lg text-display-l font-display text-foreground">
            What it does
          </h2>
          <p className="text-body-m text-muted-foreground">
            Built in the open, sprint by sprint — features below reflect the
            product roadmap, not all of them are live yet.
          </p>
        </div>

        <div className="mt-12 grid gap-8 sm:grid-cols-2 lg:grid-cols-3">
          {FEATURES.map((feature) => (
            <div key={feature.title} className="flex flex-col gap-3">
              <feature.icon
                className="h-6 w-6 text-accent"
                aria-hidden="true"
              />
              <p className="text-heading-s font-medium text-foreground">
                {feature.title}
              </p>
              <p className="text-body-m text-muted-foreground">
                {feature.description}
              </p>
            </div>
          ))}
        </div>
      </Container>
    </section>
  );
}
