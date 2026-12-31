import Link from "next/link";

import { brand } from "@/config/brand";

interface MarketplaceHeroProps {
  categoryCount: number;
}

export function MarketplaceHero({
  categoryCount,
}: MarketplaceHeroProps) {
  return (
    <section className="relative overflow-hidden border-b border-border bg-surface-secondary">
      <div className="mx-auto grid max-w-7xl items-center gap-12 px-4 py-20 sm:px-6 sm:py-24 lg:grid-cols-[1.2fr_0.8fr] lg:px-8 lg:py-28">
        <div className="max-w-2xl">
          <p className="mb-5 text-xs font-semibold uppercase tracking-[0.2em] text-muted-foreground">
            Discover. Explore. Shop smarter.
          </p>

          <h1 className="text-4xl font-semibold leading-[1.12] tracking-tight sm:text-5xl lg:text-6xl">
            Discover products.
            <span className="block text-muted-foreground">
              Find what matters.
            </span>
          </h1>

          <p className="mt-6 max-w-xl text-base leading-7 text-muted-foreground sm:text-lg">
            Explore a data-driven marketplace designed to make product
            discovery simpler, more relevant and more intuitive.
          </p>

          <div className="mt-9 flex flex-wrap gap-3">
            <Link
              href="#categories"
              className="inline-flex h-11 items-center justify-center rounded-md bg-primary px-6 text-sm font-medium text-primary-foreground transition-opacity hover:opacity-90"
            >
              Explore categories
            </Link>

            <Link
              href="/login"
              className="inline-flex h-11 items-center justify-center rounded-md border border-border bg-background px-6 text-sm font-medium transition-colors hover:bg-accent"
            >
              Your account
            </Link>
          </div>
        </div>

        <div className="relative hidden min-h-[300px] items-center justify-center lg:flex">
          <div className="absolute h-64 w-64 rounded-full border border-border" />
          <div className="absolute h-48 w-48 rounded-full border border-border" />

          <div className="relative flex size-40 flex-col items-center justify-center rounded-3xl border border-border bg-background shadow-sm">
            <span className="text-4xl font-semibold tracking-tighter">
              CF
            </span>
            <span className="mt-2 text-xs font-medium text-muted-foreground">
              {brand.name}
            </span>
          </div>

          <div className="absolute right-4 top-8 rounded-lg border border-border bg-background px-4 py-3 shadow-sm">
            <p className="text-xs text-muted-foreground">
              Product discovery
            </p>
            <p className="mt-1 text-sm font-semibold">
              Made intelligent
            </p>
          </div>

          <div className="absolute bottom-8 left-0 rounded-lg border border-border bg-background px-4 py-3 shadow-sm">
            <p className="text-xs text-muted-foreground">
              Marketplace
            </p>
            <p className="mt-1 text-sm font-semibold">
              {categoryCount > 0
                ? `${categoryCount} categories available`
                : "Explore the marketplace"}
            </p>
          </div>
        </div>
      </div>
    </section>
  );
}
