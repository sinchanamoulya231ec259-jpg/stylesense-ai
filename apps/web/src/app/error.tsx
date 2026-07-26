"use client";

import Link from "next/link";
import { useEffect } from "react";

import { buttonVariants } from "@/components/primitives/Button";
import { Container } from "@/components/primitives/Container";

export default function Error({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  useEffect(() => {
    console.error(error);
  }, [error]);

  return (
    <Container className="flex flex-col items-center gap-4 py-24 text-center">
      <p className="text-label uppercase text-muted-foreground">Error</p>
      <h1 className="text-display-l font-display text-foreground">
        Something went wrong
      </h1>
      <p className="max-w-md text-body-l text-muted-foreground">
        This page hit an unexpected error. Try again, or head back home.
      </p>
      <div className="flex gap-3">
        <button onClick={reset} className={buttonVariants({ variant: "primary" })}>
          Try again
        </button>
        <Link href="/" className={buttonVariants({ variant: "secondary" })}>
          Back to home
        </Link>
      </div>
    </Container>
  );
}
