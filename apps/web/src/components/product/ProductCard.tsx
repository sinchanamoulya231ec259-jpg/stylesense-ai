import Image from "next/image";

import type { Product } from "@/lib/api/products";

const formatPrice = (paise: number) =>
  new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0,
  }).format(paise);

export function ProductCard({
  product,
  priority = false,
}: {
  product: Product;
  priority?: boolean;
}) {
  return (
    <div className="flex flex-col gap-3">
      <div className="relative aspect-[4/5] w-full overflow-hidden bg-surface">
        <Image
          src={product.image_url}
          alt={product.title}
          fill
          priority={priority}
          sizes="(min-width: 1024px) 25vw, (min-width: 640px) 33vw, 50vw"
          className="object-cover"
        />
      </div>
      <div>
        <p className="text-body-s text-muted-foreground">{product.brand.name}</p>
        <p className="text-body-m font-medium text-foreground">{product.title}</p>
        <div className="mt-1 flex items-center gap-2">
          <span className="text-data-m font-mono text-foreground">
            {formatPrice(product.price_inr)}
          </span>
          {product.mrp_inr > product.price_inr && (
            <span className="text-body-s text-muted-foreground line-through">
              {formatPrice(product.mrp_inr)}
            </span>
          )}
        </div>
      </div>
    </div>
  );
}
