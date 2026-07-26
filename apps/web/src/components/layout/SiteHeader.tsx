import Link from "next/link";

import { Container } from "@/components/primitives/Container";
import { buttonVariants } from "@/components/primitives/Button";
import { cn } from "@/lib/cn";

import { MobileNav } from "./MobileNav";
import { NAV_LINKS } from "./nav-links";

export function SiteHeader() {
  return (
    <header className="sticky top-0 z-30 border-b border-border bg-background/80 backdrop-blur-md">
      <Container className="flex h-16 items-center justify-between">
        <Link
          href="/"
          className="font-display text-heading-s tracking-tight text-foreground"
        >
          StyleSense AI
        </Link>

        <nav aria-label="Primary" className="hidden md:flex md:items-center md:gap-8">
          {NAV_LINKS.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              className="text-body-m text-muted-foreground transition-colors hover:text-foreground"
            >
              {link.label}
            </Link>
          ))}
        </nav>

        <div className="flex items-center gap-2">
          <Link
            href="/style"
            className={cn(buttonVariants({ variant: "primary", size: "sm" }), "hidden md:inline-flex")}
          >
            Start styling
          </Link>
          <MobileNav />
        </div>
      </Container>
    </header>
  );
}
