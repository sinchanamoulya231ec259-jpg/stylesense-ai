import { config } from "@/lib/config";
import type { OutfitWithRationale } from "@/lib/api/recommendations";

export type RefinementAction =
  | "swap"
  | "regenerate"
  | "cheaper"
  | "dressier"
  | "more_casual"
  | "more_colorful";

export interface CurrentItemIds {
  top: string | null;
  bottom: string | null;
  footwear: string | null;
  accessory: string | null;
}

export interface RefineRequest {
  occasion: string;
  budget_min?: number;
  budget_max: number;
  gender?: string | null;
  preferred_colors?: string[];
  current_item_ids: CurrentItemIds;
  locked_slots: string[];
  action: RefinementAction;
  swap_slot?: string | null;
}

export interface RefineResponse {
  outfit: OutfitWithRationale | null;
  message: string | null;
  llm_used: boolean;
}

export async function fetchRefine(body: RefineRequest): Promise<RefineResponse> {
  const response = await fetch(`${config.publicApiUrl}/api/v1/style/refine`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
    cache: "no-store",
  });
  if (!response.ok) {
    throw new Error(`Failed to refine outfit: HTTP ${response.status}`);
  }
  return response.json();
}
