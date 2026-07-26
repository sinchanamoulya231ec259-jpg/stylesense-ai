import Link from "next/link";

import { buttonVariants } from "@/components/primitives/Button";
import { Container } from "@/components/primitives/Container";

export default function NotFound() {
  return (
    <Container className="flex flex-col items-center gap-4 py-24 text-center">
      <p className="text-label uppercase text-muted-foreground">404</p>
      <h1 className="text-display-l font-display text-foreground">
        Not built yet
      </h1>
      <p className="max-w-md text-body-l text-muted-foreground">
        This page is part of the roadmap, not the current build. Check back
        as more of StyleSense AI ships.
      </p>
      <Link href="/" className={buttonVariants({ variant: "secondary" })}>
        Back to home
      </Link>
    </Container>
  );
}
