
import Link from "next/link";

import type { Product } from "@/types/api";
import { ProductImagePlaceholder } from "./product-image-placeholder";

interface ProductCardProps {
  product: Product;
}

function formatCategory(product: Product): string {
  const category =
    product.product_category_name_english ??
    product.product_category_name;

  if (!category) return "Uncategorized";

  return category
    .replaceAll("_", " ")
    .replace(/\b\w/g, (character) => character.toUpperCase());
}

function formatDimensions(product: Product): string {
  const {
    product_length_cm,
    product_width_cm,
    product_height_cm,
  } = product;

  if (
    product_length_cm == null ||
    product_width_cm == null ||
    product_height_cm == null
  ) {
    return "Dimensions unavailable";
  }

  return `${product_length_cm} × ${product_width_cm} × ${product_height_cm} cm`;
}

function formatWeight(weight: number | null): string {
  if (weight == null) return "Weight unavailable";

  return weight >= 1000
    ? `${(weight / 1000).toFixed(2)} kg`
    : `${weight} g`;
}

export function ProductCard({ product }: ProductCardProps) {
  return (
    <Link
      href={`/products/${product.product_id}`}
      className="group flex h-full flex-col overflow-hidden rounded-xl border border-border bg-card p-3 transition-shadow duration-200 hover:shadow-md focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
      aria-label={`View product ${product.product_id}`}
    >
      <ProductImagePlaceholder
        category={product.product_category_name_english}
      />

      <div className="flex flex-1 flex-col gap-3 px-1 pb-1 pt-4">
        <div>
          <p className="mb-1 text-xs font-medium uppercase tracking-wider text-muted-foreground">
            {formatCategory(product)}
          </p>

          <h2 className="break-all text-sm font-semibold text-foreground">
            Product #{product.product_id.slice(0, 8)}
          </h2>
        </div>

        <div className="mt-auto space-y-2 border-t border-border pt-3 text-xs text-muted-foreground">
          <div className="flex items-center justify-between gap-2">
            <span>Dimensions</span>
            <span className="text-right text-foreground">
              {formatDimensions(product)}
            </span>
          </div>

          <div className="flex items-center justify-between gap-2">
            <span>Weight</span>
            <span className="text-foreground">
              {formatWeight(product.product_weight_g)}
            </span>
          </div>

          <div className="flex items-center justify-between gap-2">
            <span>Recorded photos</span>
            <span className="text-foreground">
              {product.product_photos_qty ?? "Unavailable"}
            </span>
          </div>
        </div>

        <span className="mt-1 text-sm font-medium text-primary">
          View product details →
        </span>
      </div>
    </Link>
  );
}
