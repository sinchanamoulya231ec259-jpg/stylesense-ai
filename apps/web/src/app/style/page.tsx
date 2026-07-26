"use client";

import { useState } from "react";

import { buttonVariants } from "@/components/primitives/Button";
import { EmptyState } from "@/components/primitives/EmptyState";
import { Skeleton } from "@/components/primitives/Skeleton";
import { OutfitCard, type RefinementContext } from "@/components/product/OutfitCard";
import {
  fetchRecommendations,
  fetchStyleFromPrompt,
  type OutfitWithRationale,
} from "@/lib/api/recommendations";
import { cn } from "@/lib/cn";

const OCCASIONS = ["casual", "weekend", "office", "festive", "wedding", "formal"];

type Status = "idle" | "loading" | "error" | "done";

const EXAMPLE_PROMPT = "I need an outfit for a beach wedding under \u20b96000";

export default function StylePage() {
  // Natural-language path
  const [prompt, setPrompt] = useState("");
  const [assumedNote, setAssumedNote] = useState<string | null>(null);
  const [llmUsed, setLlmUsed] = useState(false);

  // Structured filter path (from Sprint 3)
  const [occasion, setOccasion] = useState("office");
  const [budgetMax, setBudgetMax] = useState(8000);
  const [gender, setGender] = useState("unisex");
  const [colorInput, setColorInput] = useState("");

  const [status, setStatus] = useState<Status>("idle");
  const [outfits, setOutfits] = useState<OutfitWithRationale[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [refinementContext, setRefinementContext] = useState<RefinementContext | null>(
    null,
  );

  async function handlePromptSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!prompt.trim()) return;
    setStatus("loading");
    setError(null);

    try {
      const response = await fetchStyleFromPrompt(prompt);
      setOutfits(response.outfits);
      setAssumedNote(response.message);
      setLlmUsed(response.llm_used);
      setRefinementContext({
        occasion: response.parsed_brief.occasion,
        budgetMin: response.parsed_brief.budget_min,
        budgetMax: response.parsed_brief.budget_max,
        gender: response.parsed_brief.gender,
        preferredColors: response.parsed_brief.preferred_colors,
      });
      setStatus("done");
    } catch {
      setError("Couldn't reach the styling engine. Is the API running?");
      setStatus("error");
    }
  }

  async function handleFilterSubmit(e: React.FormEvent) {
    e.preventDefault();
    setStatus("loading");
    setError(null);
    setAssumedNote(null);

    const preferredColors = colorInput
      .split(",")
      .map((c) => c.trim())
      .filter(Boolean);

    try {
      const response = await fetchRecommendations({
        occasion,
        budget_max: budgetMax,
        gender: gender === "any" ? undefined : gender,
        preferred_colors: preferredColors,
      });
      setOutfits(response.outfits.map((o) => ({ ...o, rationale: null })));
      setLlmUsed(false);
      setRefinementContext({
        occasion,
        budgetMin: 0,
        budgetMax,
        gender: gender === "any" ? null : gender,
        preferredColors,
      });
      setStatus("done");
    } catch {
      setError("Couldn't reach the styling engine. Is the API running?");
      setStatus("error");
    }
  }

  return (
    <div className="mx-auto max-w-[1200px] px-6 py-16">
      <h1 className="text-display-l font-display text-foreground">
        Tell us the occasion
      </h1>
      <p className="mt-2 max-w-lg text-body-m text-muted-foreground">
        Describe it in your own words, or use the filters below. Either way,
        a deterministic engine — not an LLM — picks the products.
      </p>

      <form onSubmit={handlePromptSubmit} className="mt-8 flex flex-col gap-2">
        <label className="flex flex-col gap-1">
          <span className="text-label uppercase text-muted-foreground">
            Describe it
          </span>
          <div className="flex gap-2">
            <input
              type="text"
              placeholder={EXAMPLE_PROMPT}
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              className="flex-1 rounded-control border border-border bg-background px-3 py-2 text-body-m text-foreground"
            />
            <button
              type="submit"
              disabled={status === "loading"}
              className={cn(buttonVariants({ size: "md" }))}
            >
              {status === "loading" ? "Styling\u2026" : "Get outfits"}
            </button>
          </div>
        </label>
      </form>

      <details className="mt-4">
        <summary className="cursor-pointer text-body-s text-muted-foreground hover:text-foreground">
          Or use filters instead
        </summary>
        <form
          onSubmit={handleFilterSubmit}
          className="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-4"
        >
          <label className="flex flex-col gap-1">
            <span className="text-label uppercase text-muted-foreground">
              Occasion
            </span>
            <select
              value={occasion}
              onChange={(e) => setOccasion(e.target.value)}
              className="rounded-control border border-border bg-background px-3 py-2 text-body-m text-foreground"
            >
              {OCCASIONS.map((o) => (
                <option key={o} value={o}>
                  {o[0].toUpperCase() + o.slice(1)}
                </option>
              ))}
            </select>
          </label>

          <label className="flex flex-col gap-1">
            <span className="text-label uppercase text-muted-foreground">
              Budget (max, &#8377;)
            </span>
            <input
              type="number"
              min={500}
              step={500}
              value={budgetMax}
              onChange={(e) => setBudgetMax(Number(e.target.value))}
              className="rounded-control border border-border bg-background px-3 py-2 text-body-m text-foreground"
            />
          </label>

          <label className="flex flex-col gap-1">
            <span className="text-label uppercase text-muted-foreground">
              Gender
            </span>
            <select
              value={gender}
              onChange={(e) => setGender(e.target.value)}
              className="rounded-control border border-border bg-background px-3 py-2 text-body-m text-foreground"
            >
              <option value="any">Any</option>
              <option value="men">Men</option>
              <option value="women">Women</option>
              <option value="unisex">Unisex</option>
            </select>
          </label>

          <label className="flex flex-col gap-1">
            <span className="text-label uppercase text-muted-foreground">
              Preferred colors
            </span>
            <input
              type="text"
              placeholder="e.g. olive, charcoal"
              value={colorInput}
              onChange={(e) => setColorInput(e.target.value)}
              className="rounded-control border border-border bg-background px-3 py-2 text-body-m text-foreground"
            />
          </label>

          <button
            type="submit"
            disabled={status === "loading"}
            className={cn(buttonVariants({ variant: "secondary", size: "md" }), "sm:col-span-2 lg:col-span-1")}
          >
            {status === "loading" ? "Styling\u2026" : "Apply filters"}
          </button>
        </form>
      </details>

      {assumedNote && status === "done" && (
        <p className="mt-4 text-body-s text-muted-foreground">
          {assumedNote} {!llmUsed && "(parsed without AI — no API key configured)"}
        </p>
      )}

      <div className="mt-8">
        {status === "loading" && (
          <div className="grid gap-6 md:grid-cols-3">
            {Array.from({ length: 3 }).map((_, i) => (
              <div key={i} className="flex flex-col gap-3">
                <Skeleton className="h-6 w-24" />
                <div className="grid grid-cols-2 gap-2">
                  {Array.from({ length: 4 }).map((_, j) => (
                    <Skeleton key={j} className="aspect-[4/5] w-full" />
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}

        {status === "error" && (
          <EmptyState title="Something went wrong" description={error ?? undefined} />
        )}

        {status === "done" && outfits.length === 0 && (
          <EmptyState
            title="No outfits could be assembled"
            description="Try a wider budget or a different occasion."
          />
        )}

        {status === "done" && outfits.length > 0 && refinementContext && (
          <div className="grid gap-6 md:grid-cols-3">
            {outfits.map((outfit, i) => (
              <OutfitCard
                key={i}
                outfit={outfit}
                rank={i + 1}
                context={refinementContext}
              />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
