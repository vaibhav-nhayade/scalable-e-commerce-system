
import { ImageIcon } from "lucide-react";

interface ProductImagePlaceholderProps {
  category?: string | null;
}

export function ProductImagePlaceholder({
  category,
}: ProductImagePlaceholderProps) {
  return (
    <div
      className="relative flex aspect-[4/3] w-full items-center justify-center overflow-hidden rounded-lg bg-muted/60"
      role="img"
      aria-label={`Product image unavailable${category ? ` for ${category}` : ""}`}
    >
      <div className="flex flex-col items-center gap-2 text-muted-foreground">
        <ImageIcon className="h-10 w-10 stroke-[1.25]" aria-hidden="true" />
        <span className="text-xs font-medium tracking-wide">
          Product image
        </span>
      </div>
    </div>
  );
}
