"use client";

import * as Dialog from "@radix-ui/react-dialog";
import { X } from "lucide-react";
import { type ReactNode } from "react";

import { cn } from "@/lib/cn";

export const Sheet = Dialog.Root;
export const SheetTrigger = Dialog.Trigger;

interface SheetContentProps {
  title: string;
  srOnlyTitle?: boolean;
  side?: "right" | "top";
  className?: string;
  children?: ReactNode;
}

export function SheetContent({
  title,
  srOnlyTitle = true,
  side = "right",
  className,
  children,
}: SheetContentProps) {
  return (
    <Dialog.Portal>
      <Dialog.Overlay className="fixed inset-0 z-40 bg-foreground/40 backdrop-blur-sm transition-opacity duration-150" />
      <Dialog.Content
        className={cn(
          "fixed z-50 flex flex-col bg-background shadow-lg outline-none",
          side === "right" &&
            "inset-y-0 right-0 h-full w-full max-w-xs border-l border-border",
          side === "top" &&
            "inset-x-0 top-0 max-h-[85vh] w-full border-b border-border",
          className,
        )}
      >
        <Dialog.Title className={srOnlyTitle ? "sr-only" : undefined}>
          {title}
        </Dialog.Title>
        {children}
        <Dialog.Close
          className="absolute right-4 top-4 rounded-control p-2 text-foreground hover:bg-surface"
          aria-label="Close menu"
        >
          <X className="h-5 w-5" aria-hidden="true" />
        </Dialog.Close>
      </Dialog.Content>
    </Dialog.Portal>
  );
}
