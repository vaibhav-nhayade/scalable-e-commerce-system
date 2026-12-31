
import type { Metadata } from "next";

import { ProductGrid } from "@/components/products/product-grid";
import { productService } from "@/services/product-service";
import type { Product } from "@/types/api";

export const metadata: Metadata = {
  title: "Products | Commerce-Forward",
  description:
    "Explore the Commerce-Forward product catalogue and discover products across multiple categories.",
};

const PRODUCTS_PER_PAGE = 24;

export default async function ProductsPage() {
  let products: Product[] = [];
  let total = 0;
  let hasError = false;

  try {
    const response = await productService.getProducts({
      limit: PRODUCTS_PER_PAGE,
      offset: 0,
    });

    products = response.products;
    total = response.total;
  } catch {
    hasError = true;
  }

  return (
    <main className="mx-auto w-full max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
      <section className="mb-8">
        <p className="mb-2 text-xs font-semibold uppercase tracking-[0.18em] text-muted-foreground">
          Commerce-Forward Catalogue
        </p>

        <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-end">
          <div>
            <h1 className="text-3xl font-semibold tracking-tight text-foreground sm:text-4xl">
              Explore products
            </h1>

            <p className="mt-2 max-w-xl text-sm leading-6 text-muted-foreground sm:text-base">
              Discover products from our marketplace catalogue.
            </p>
          </div>

          {!hasError && (
            <p className="text-sm text-muted-foreground">
              {total.toLocaleString("en-IN")} products available
            </p>
          )}
        </div>
      </section>

      {hasError ? (
        <section
          className="rounded-xl border border-destructive/30 bg-destructive/5 p-6"
          role="alert"
        >
          <h2 className="font-semibold text-foreground">
            Unable to load products
          </h2>

          <p className="mt-2 text-sm text-muted-foreground">
            The product catalogue is temporarily unavailable. Check the
            backend connection and try again.
          </p>
        </section>
      ) : (
        <ProductGrid products={products} />
      )}
    </main>
  );
}
