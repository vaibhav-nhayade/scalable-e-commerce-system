
"use client";

import { useState } from "react";
import { Check, Copy } from "lucide-react";

import type { Product } from "@/types/api";
import { ProductPricing } from "./product-pricing";

interface ProductInformationProps {
  product: Product;
}

export function ProductInformation({
  product,
}: ProductInformationProps) {
  const [copied, setCopied] = useState(false);

  const category =
    product.product_category_name_english ??
    product.product_category_name;

  const formattedCategory = category
    ? category
        .replaceAll("_", " ")
        .replace(/\b\w/g, (char) => char.toUpperCase())
    : "Uncategorized";

  async function copyProductId() {
    try {
      await navigator.clipboard.writeText(product.product_id);
      setCopied(true);

      window.setTimeout(() => setCopied(false), 2000);
    } catch {
      setCopied(false);
    }
  }

  return (
    <section className="space-y-6">
      <div>
        <p className="text-xs font-semibold uppercase tracking-[0.18em] text-muted-foreground">
          {formattedCategory}
        </p>

        <h1 className="mt-3 text-2xl font-semibold tracking-tight sm:text-3xl">
          Product #{product.product_id.slice(0, 8)}
        </h1>

        <div className="mt-4 flex flex-wrap items-center gap-3">
          <span className="text-xs text-muted-foreground">
            Product ID
          </span>

          <code className="break-all rounded-md bg-muted px-2 py-1 text-xs text-foreground">
            {product.product_id}
          </code>

          <button
            type="button"
            onClick={copyProductId}
            className="inline-flex items-center gap-1.5 rounded-md px-2 py-1 text-xs font-medium text-primary hover:bg-muted focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
          >
            {copied ? (
              <>
                <Check className="size-3.5" />
                Copied
              </>
            ) : (
              <>
                <Copy className="size-3.5" />
                Copy ID
              </>
            )}
          </button>
        </div>
      </div>

      <div className="rounded-xl border border-border bg-muted/30 p-4">
        <p className="text-sm font-medium">Product information</p>

        <p className="mt-2 text-sm leading-6 text-muted-foreground">
          Explore the catalogue information and recorded physical
          specifications for this product. Additional verified commercial
          information will be integrated as the marketplace develops.
        </p>
      </div>

      <ProductPricing productId={product.product_id} />
    </section>
  );
}
