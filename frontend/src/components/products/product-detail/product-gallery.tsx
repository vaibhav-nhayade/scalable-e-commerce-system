
"use client";

import { useState } from "react";
import { ImageIcon } from "lucide-react";

interface ProductGalleryProps {
  imageUrls?: string[];
  category?: string | null;
}

export function ProductGallery({
  imageUrls = [],
  category,
}: ProductGalleryProps) {
  const validImages = imageUrls
    .filter((url) => {
      try {
        const parsed = new URL(url);
        return parsed.protocol === "https:" || parsed.protocol === "http:";
      } catch {
        return false;
      }
    })
    .slice(0, 5);

  const [selectedIndex, setSelectedIndex] = useState(0);

  if (validImages.length === 0) {
    return (
      <div
        className="flex aspect-square w-full items-center justify-center rounded-2xl border border-border bg-muted/40"
        role="img"
        aria-label={`Product image unavailable${category ? ` for ${category}` : ""}`}
      >
        <div className="flex flex-col items-center gap-3 text-muted-foreground">
          <ImageIcon className="size-16 stroke-[1.1]" />
          <p className="text-sm font-medium">Product images coming soon</p>
          <p className="text-xs">Catalogue image mapping is pending</p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <div
        className="aspect-square w-full rounded-2xl border border-border bg-muted/30"
        role="img"
        aria-label={`Product image ${selectedIndex + 1}`}
        style={{
          backgroundImage: `url("${validImages[selectedIndex].replaceAll('"', "%22")}")`,
          backgroundPosition: "center",
          backgroundRepeat: "no-repeat",
          backgroundSize: "contain",
        }}
      />

      {validImages.length > 1 && (
        <div className="flex flex-wrap gap-3" aria-label="Product images">
          {validImages.map((url, index) => (
            <button
              key={`${url}-${index}`}
              type="button"
              onClick={() => setSelectedIndex(index)}
              aria-label={`View product image ${index + 1}`}
              aria-pressed={selectedIndex === index}
              className={`size-16 rounded-lg border bg-muted/30 transition-all focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring ${
                selectedIndex === index
                  ? "border-foreground ring-1 ring-foreground"
                  : "border-border hover:border-muted-foreground"
              }`}
              style={{
                backgroundImage: `url("${url.replaceAll('"', "%22")}")`,
                backgroundPosition: "center",
                backgroundRepeat: "no-repeat",
                backgroundSize: "contain",
              }}
            />
          ))}
        </div>
      )}
    </div>
  );
}
