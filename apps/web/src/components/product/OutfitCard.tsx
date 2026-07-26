"use client";

import { Lock, RefreshCw, Unlock } from "lucide-react";
import Image from "next/image";
import { useState } from "react";

import { ScoreBreakdown } from "@/components/product/ScoreBreakdown";
import { useToast } from "@/components/primitives/Toast";
import { fetchRefine, type RefinementAction } from "@/lib/api/refine";
import type { OutfitWithRationale } from "@/lib/api/recommendations";
import { cn } from "@/lib/cn";

const formatPrice = (paise: number) =>
  new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0,
  }).format(paise);

const CORE_SLOTS = ["top", "bottom", "footwear"] as const;

export interface RefinementContext {
  occasion: string;
  budgetMin?: number;
  budgetMax: number;
  gender?: string | null;
  preferredColors: string[];
}

const MOOD_ACTIONS: { action: RefinementAction; label: string }[] = [
  { action: "cheaper", label: "Cheaper" },
  { action: "dressier", label: "Dressier" },
  { action: "more_casual", label: "More casual" },
  { action: "more_colorful", label: "More colorful" },
];

export function OutfitCard({
  outfit: initialOutfit,
  rank,
  context,
}: {
  outfit: OutfitWithRationale;
  rank: number;
  context: RefinementContext;
}) {
  const [outfit, setOutfit] = useState(initialOutfit);
  const [lockedSlots, setLockedSlots] = useState<Set<string>>(new Set());
  const [loadingSlot, setLoadingSlot] = useState<string | null>(null);
  const [updateCount, setUpdateCount] = useState(0);
  const { showToast } = useToast();

  const isLoading = loadingSlot !== null;

  function toggleLock(slot: string) {
    setLockedSlots((prev) => {
      const next = new Set(prev);
      if (next.has(slot)) next.delete(slot);
      else next.add(slot);
      return next;
    });
  }

  function currentItemIds() {
    const bySlot = new Map(outfit.items.map((i) => [i.category.slot, i.id]));
    return {
      top: bySlot.get("top") ?? null,
      bottom: bySlot.get("bottom") ?? null,
      footwear: bySlot.get("footwear") ?? null,
      accessory: bySlot.get("accessory") ?? null,
    };
  }

  async function runRefinement(
    action: RefinementAction,
    opts: { swapSlot?: string; loadingKey: string },
  ) {
    setLoadingSlot(opts.loadingKey);
    try {
      const response = await fetchRefine({
        occasion: context.occasion,
        budget_min: context.budgetMin,
        budget_max: context.budgetMax,
        gender: context.gender,
        preferred_colors: context.preferredColors,
        current_item_ids: currentItemIds(),
        locked_slots: Array.from(lockedSlots),
        action,
        swap_slot: opts.swapSlot,
      });
      if (response.outfit) {
        setOutfit(response.outfit);
        setUpdateCount((c) => c + 1);
      }
      if (response.message) {
        showToast(response.message, response.outfit ? "success" : "error");
      }
    } catch {
      showToast("Couldn't refine this outfit — is the API running?", "error");
    } finally {
      setLoadingSlot(null);
    }
  }

  return (
    <div
      key={updateCount}
      className="animate-stagger-in flex flex-col gap-4 rounded-card border border-border p-5"
    >
      <div className="flex items-center justify-between">
        <span className="text-label uppercase text-muted-foreground">
          Look {rank}
        </span>
        <span className="rounded-control bg-accent px-2 py-1 font-mono text-body-s text-accent-foreground">
          {Math.round(outfit.compatibility_score * 100)}% match
        </span>
      </div>

      <div className="grid grid-cols-2 gap-2">
        {outfit.items.map((item) => {
          const slot = item.category.slot;
          const isCore = (CORE_SLOTS as readonly string[]).includes(slot);
          const locked = lockedSlots.has(slot);
          const slotLoading = loadingSlot === slot;

          return (
            <div key={item.id} className="flex flex-col gap-1">
              <div className="relative aspect-[4/5] w-full overflow-hidden bg-surface">
                <Image
                  src={item.image_url}
                  alt={item.title}
                  fill
                  sizes="(min-width: 1024px) 20vw, 40vw"
                  className={cn("object-cover", slotLoading && "opacity-50")}
                />
              </div>
              <div className="flex items-center justify-between gap-1">
                <p className="truncate text-body-s text-muted-foreground">
                  {item.category.name}
                </p>
                <div className="flex shrink-0 gap-1">
                  <button
                    type="button"
                    onClick={() => toggleLock(slot)}
                    aria-label={locked ? `Unlock ${slot}` : `Lock ${slot}`}
                    aria-pressed={locked}
                    className={cn(
                      "rounded-control p-1 hover:bg-surface",
                      locked && "text-accent",
                    )}
                  >
                    {locked ? (
                      <Lock className="h-3.5 w-3.5" aria-hidden="true" />
                    ) : (
                      <Unlock className="h-3.5 w-3.5" aria-hidden="true" />
                    )}
                  </button>
                  {isCore && (
                    <button
                      type="button"
                      onClick={() =>
                        runRefinement("swap", { swapSlot: slot, loadingKey: slot })
                      }
                      disabled={isLoading || locked}
                      aria-label={`Swap ${slot}`}
                      className="rounded-control p-1 hover:bg-surface disabled:pointer-events-none disabled:opacity-40"
                    >
                      <RefreshCw
                        className={cn("h-3.5 w-3.5", slotLoading && "animate-spin")}
                        aria-hidden="true"
                      />
                    </button>
                  )}
                </div>
              </div>
            </div>
          );
        })}
      </div>

      <div className="flex items-center justify-between border-t border-border pt-3">
        <span className="text-body-s text-muted-foreground">Total</span>
        <span className="font-mono text-data-l text-foreground">
          {formatPrice(outfit.total_price_inr)}
        </span>
      </div>

      <ScoreBreakdown breakdown={outfit.score_breakdown} />

      {outfit.rationale && (
        <p className="border-t border-border pt-3 text-body-s text-muted-foreground">
          {outfit.rationale}
        </p>
      )}

      <div className="flex flex-wrap gap-2 border-t border-border pt-3">
        {MOOD_ACTIONS.map(({ action, label }) => (
          <button
            key={action}
            type="button"
            onClick={() => runRefinement(action, { loadingKey: action })}
            disabled={isLoading}
            className="rounded-control border border-border px-2.5 py-1 text-body-s text-foreground hover:bg-surface disabled:pointer-events-none disabled:opacity-40"
          >
            {loadingSlot === action ? "\u2026" : label}
          </button>
        ))}
      </div>
    </div>
  );
}
