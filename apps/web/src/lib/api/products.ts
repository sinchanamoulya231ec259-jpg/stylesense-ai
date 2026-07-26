import { config } from "@/lib/config";

export interface Brand {
  id: string;
  name: string;
  slug: string;
  tier: string;
}

export interface Category {
  id: string;
  parent_id: string | null;
  slot: string;
  name: string;
  slug: string;
}

export interface Product {
  id: string;
  title: string;
  description: string;
  gender: string;
  price_inr: number;
  mrp_inr: number;
  primary_color_name: string;
  primary_color_hex: string;
  pattern: string;
  formality_score: number;
  season_tags: string[];
  occasion_tags: string[];
  fabric: string;
  image_url: string;
  brand: Brand;
  category: Category;
}

export interface ProductListResponse {
  items: Product[];
  total: number;
  page: number;
  page_size: number;
}

export interface ProductFilters {
  page?: number;
  pageSize?: number;
  slot?: string;
  gender?: string;
}

export async function fetchProducts(
  filters: ProductFilters = {},
): Promise<ProductListResponse> {
  const params = new URLSearchParams();
  if (filters.page) params.set("page", String(filters.page));
  if (filters.pageSize) params.set("page_size", String(filters.pageSize));
  if (filters.slot) params.set("slot", filters.slot);
  if (filters.gender) params.set("gender", filters.gender);

  const response = await fetch(
    `${config.apiUrl}/api/v1/products?${params.toString()}`,
    { cache: "no-store" },
  );
  if (!response.ok) {
    throw new Error(`Failed to fetch products: HTTP ${response.status}`);
  }
  return response.json();
}

export async function fetchCategories(): Promise<Category[]> {
  const response = await fetch(`${config.apiUrl}/api/v1/categories`, {
    cache: "no-store",
  });
  if (!response.ok) {
    throw new Error(`Failed to fetch categories: HTTP ${response.status}`);
  }
  return response.json();
}
