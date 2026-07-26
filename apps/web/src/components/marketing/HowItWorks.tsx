import { Container } from "@/components/primitives/Container";

interface Step {
  title: string;
  description: string;
}

const STEPS: Step[] = [
  {
    title: "Describe the occasion",
    description:
      "Tell us where you're headed, your budget, and how you want to feel — in your own words, or with a few quick taps.",
  },
  {
    title: "Get three complete outfits",
    description:
      "Top, bottom, footwear, and accessories, chosen together — not four separate product pages you have to reconcile yourself.",
  },
  {
    title: "Refine what doesn't fit",
    description:
      "Lock the piece you like, swap the one you don't, or ask for something cheaper or dressier. The rest adjusts around your choice.",
  },
  {
    title: "Save it or share it",
    description:
      "Keep a look for later, or send a link — no account required to see what someone else put together.",
  },
];

export function HowItWorks() {
  return (
    <section id="how-it-works" className="scroll-mt-16 py-20 md:py-28">
      <Container>
        <h2 className="max-w-lg text-display-l font-display text-foreground">
          How it works
        </h2>

        <ol className="mt-12 grid gap-10 md:grid-cols-4 md:gap-6">
          {STEPS.map((step, index) => (
            <li key={step.title} className="flex flex-col gap-3">
              <span className="font-mono text-data-m text-muted-foreground">
                {String(index + 1).padStart(2, "0")}
              </span>
              <p className="text-heading-s font-medium text-foreground">
                {step.title}
              </p>
              <p className="text-body-m text-muted-foreground">
                {step.description}
              </p>
            </li>
          ))}
        </ol>
      </Container>
    </section>
  );
}
