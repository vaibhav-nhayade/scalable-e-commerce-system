
import { Skeleton } from "@/components/ui/skeleton";

export function ProductListSkeleton() {
  return (
    <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
      {Array.from({ length: 8 }).map((_, index) => (
        <div
          key={index}
          className="space-y-4 rounded-xl border border-border p-3"
        >
          <Skeleton className="aspect-[4/3] w-full rounded-lg" />

          <div className="space-y-2 px-1">
            <Skeleton className="h-3 w-1/3" />
            <Skeleton className="h-5 w-2/3" />
          </div>

          <div className="space-y-2 border-t border-border px-1 pt-3">
            <Skeleton className="h-3 w-full" />
            <Skeleton className="h-3 w-4/5" />
            <Skeleton className="h-3 w-3/4" />
          </div>
        </div>
      ))}
    </div>
  );
}
