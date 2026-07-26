import Link from "next/link";

import { EmptyState } from "@/components/primitives/EmptyState";
import { ProductCard } from "@/components/product/ProductCard";
import { fetchProducts } from "@/lib/api/products";

const SLOTS = [
  { label: "All", value: undefined },
  { label: "Tops", value: "top" },
  { label: "Bottoms", value: "bottom" },
  { label: "Footwear", value: "footwear" },
  { label: "Accessories", value: "accessory" },
];

const PAGE_SIZE = 12;

interface CatalogPageProps {
  searchParams: Promise<{ slot?: string; page?: string }>;
}

export default async function CatalogPage({ searchParams }: CatalogPageProps) {
  const params = await searchParams;
  const slot = params.slot;
  const page = Number(params.page ?? "1") || 1;

  const { items, total } = await fetchProducts({
    slot,
    page,
    pageSize: PAGE_SIZE,
  });

  const totalPages = Math.max(1, Math.ceil(total / PAGE_SIZE));

  const hrefFor = (nextSlot?: string, nextPage?: number) => {
    const p = new URLSearchParams();
    if (nextSlot) p.set("slot", nextSlot);
    if (nextPage && nextPage > 1) p.set("page", String(nextPage));
    const qs = p.toString();
    return qs ? `/catalog?${qs}` : "/catalog";
  };

  return (
    <div className="mx-auto max-w-[1200px] px-6 py-16">
      <h1 className="text-display-l font-display text-foreground">Catalog</h1>
      <p className="mt-2 text-body-m text-muted-foreground">
        {total} products — seeded sample data, not live inventory.
      </p>

      <nav aria-label="Filter by category" className="mt-8 flex flex-wrap gap-2">
        {SLOTS.map((s) => {
          const isActive = s.value === slot || (!s.value && !slot);
          return (
            <Link
              key={s.label}
              href={hrefFor(s.value)}
              className={`rounded-control border px-4 py-2 text-body-s transition-colors ${
                isActive
                  ? "border-accent bg-accent text-accent-foreground"
                  : "border-border text-foreground hover:bg-surface"
              }`}
            >
              {s.label}
            </Link>
          );
        })}
      </nav>

      {items.length === 0 ? (
        <EmptyState
          className="mt-12"
          title="No products match this filter"
          description="Try a different category — the seed catalog only has 40 products."
          action={
            <Link
              href="/catalog"
              className="text-body-s font-medium text-accent hover:underline"
            >
              Clear filters
            </Link>
          }
        />
      ) : (
        <>
          <div className="mt-8 grid grid-cols-2 gap-x-6 gap-y-10 sm:grid-cols-3 lg:grid-cols-4">
            {items.map((product, index) => (
              <ProductCard key={product.id} product={product} priority={index < 4} />
            ))}
          </div>

          {totalPages > 1 && (
            <div className="mt-12 flex items-center justify-center gap-4">
              <Link
                href={hrefFor(slot, page - 1)}
                aria-disabled={page <= 1}
                className={`text-body-s ${
                  page <= 1
                    ? "pointer-events-none text-muted-foreground/50"
                    : "text-foreground hover:underline"
                }`}
              >
                Previous
              </Link>
              <span className="text-body-s text-muted-foreground">
                Page {page} of {totalPages}
              </span>
              <Link
                href={hrefFor(slot, page + 1)}
                aria-disabled={page >= totalPages}
                className={`text-body-s ${
                  page >= totalPages
                    ? "pointer-events-none text-muted-foreground/50"
                    : "text-foreground hover:underline"
                }`}
              >
                Next
              </Link>
            </div>
          )}
        </>
      )}
    </div>
  );
}
