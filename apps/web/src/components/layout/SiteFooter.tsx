import Link from "next/link";

import { Container } from "@/components/primitives/Container";

import { NAV_LINKS } from "./nav-links";

export function SiteFooter() {
  return (
    <footer className="border-t border-border">
      <Container className="flex flex-col gap-6 py-12 md:flex-row md:items-start md:justify-between">
        <div className="max-w-sm">
          <p className="font-display text-heading-s text-foreground">
            StyleSense AI
          </p>
          <p className="mt-2 text-body-s text-muted-foreground">
            An AI-powered personal fashion stylist. Currently in active
            development — this site reflects the product as it&apos;s
            actually built, not as it will eventually be.
          </p>
        </div>

        <nav aria-label="Footer" className="flex flex-col gap-2">
          {NAV_LINKS.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              className="text-body-s text-muted-foreground transition-colors hover:text-foreground"
            >
              {link.label}
            </Link>
          ))}
        </nav>
      </Container>

      <Container className="border-t border-border py-6">
        <p className="text-body-s text-muted-foreground">
          &copy; {new Date().getFullYear()} StyleSense AI. Built as a
          portfolio engineering project.
        </p>
      </Container>
    </footer>
  );
}
