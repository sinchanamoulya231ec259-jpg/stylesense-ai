import * as Dialog from "@radix-ui/react-dialog";
import { Menu } from "lucide-react";
import Link from "next/link";

import { buttonVariants } from "@/components/primitives/Button";
import { Sheet, SheetContent, SheetTrigger } from "@/components/primitives/Sheet";
import { cn } from "@/lib/cn";

import { NAV_LINKS } from "./nav-links";

export function MobileNav() {
  return (
    <Sheet>
      <SheetTrigger
        className="inline-flex h-10 w-10 items-center justify-center rounded-control text-foreground hover:bg-surface md:hidden"
        aria-label="Open menu"
      >
        <Menu className="h-5 w-5" aria-hidden="true" />
      </SheetTrigger>
      <SheetContent title="Navigation" side="right">
        <nav
          aria-label="Mobile"
          className="flex flex-1 flex-col gap-1 px-6 pt-16"
        >
          {NAV_LINKS.map((link) => (
            <Dialog.Close key={link.href} asChild>
              <Link
                href={link.href}
                className="rounded-control px-3 py-3 text-body-l text-foreground hover:bg-surface"
              >
                {link.label}
              </Link>
            </Dialog.Close>
          ))}
          <Dialog.Close asChild>
            <Link
              href="/style"
              className={cn(buttonVariants({ variant: "primary" }), "mt-4")}
            >
              Start styling
            </Link>
          </Dialog.Close>
        </nav>
      </SheetContent>
    </Sheet>
  );
}
