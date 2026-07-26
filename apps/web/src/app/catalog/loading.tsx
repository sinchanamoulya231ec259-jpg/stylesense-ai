import { Skeleton } from "@/components/primitives/Skeleton";

export default function CatalogLoading() {
  return (
    <div className="mx-auto max-w-[1200px] px-6 py-16">
      <Skeleton className="h-10 w-48" />
      <Skeleton className="mt-3 h-5 w-64" />

      <div className="mt-8 flex gap-2">
        {Array.from({ length: 5 }).map((_, i) => (
          <Skeleton key={i} className="h-9 w-24" />
        ))}
      </div>

      <div className="mt-8 grid grid-cols-2 gap-x-6 gap-y-10 sm:grid-cols-3 lg:grid-cols-4">
        {Array.from({ length: 12 }).map((_, i) => (
          <div key={i} className="flex flex-col gap-3">
            <Skeleton className="aspect-[4/5] w-full" />
            <Skeleton className="h-4 w-20" />
            <Skeleton className="h-4 w-32" />
          </div>
        ))}
      </div>
    </div>
  );
}
