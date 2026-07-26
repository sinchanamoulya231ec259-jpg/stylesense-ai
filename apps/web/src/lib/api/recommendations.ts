import { config } from "@/lib/config";
import type { Product } from "@/lib/api/products";

export interface RecommendationRequest {
  occasion: string;
  budget_min?: number;
  budget_max: number;
  gender?: string;
  preferred_colors?: string[];
}

export interface OutfitResult {
  items: Product[];
  total_price_inr: number;
  compatibility_score: number;
  score_breakdown: Record<string, number>;
}

export interface RecommendationResponse {
  outfits: OutfitResult[];
  message: string | null;
}

export interface ParsedBrief {
  occasion: string;
  budget_min: number;
  budget_max: number;
  gender: string | null;
  preferred_colors: string[];
  style_keywords: string[];
  missing_fields: string[];
}

export interface OutfitWithRationale extends OutfitResult {
  rationale: string | null;
}

export interface StylePromptResponse {
  parsed_brief: ParsedBrief;
  outfits: OutfitWithRationale[];
  message: string | null;
  llm_used: boolean;
}

export async function fetchStyleFromPrompt(
  prompt: string,
): Promise<StylePromptResponse> {
  const response = await fetch(`${config.publicApiUrl}/api/v1/style/prompt`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ prompt }),
    cache: "no-store",
  });
  if (!response.ok) {
    throw new Error(`Failed to fetch styling: HTTP ${response.status}`);
  }
  return response.json();
}

export async function fetchRecommendations(
  body: RecommendationRequest,
): Promise<RecommendationResponse> {
  const response = await fetch(`${config.publicApiUrl}/api/v1/recommendations`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
    cache: "no-store",
  });
  if (!response.ok) {
    throw new Error(`Failed to fetch recommendations: HTTP ${response.status}`);
  }
  return response.json();
}
