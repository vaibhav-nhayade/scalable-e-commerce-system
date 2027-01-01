
"use client";

interface ProductPricingProps {
  productId: string;
}

function getDemoPricing(productId: string) {
  const seed = Number.parseInt(productId.slice(0, 8), 16);

  const currentPrice = 799 + (seed % 4201);
  const discountPercent = 10 + (seed % 31);
  const mrp = Math.round(currentPrice / (1 - discountPercent / 100));

  return {
    currentPrice,
    mrp,
    discountPercent: Math.round(((mrp - currentPrice) / mrp) * 100),
    savings: mrp - currentPrice,
  };
}

const currency = new Intl.NumberFormat("en-IN", {
  style: "currency",
  currency: "INR",
  maximumFractionDigits: 0,
});

export function ProductPricing({ productId }: ProductPricingProps) {
  const pricing = getDemoPricing(productId);

  return (
    <section className="rounded-xl border border-border bg-card p-5">
      <div className="mb-4 flex items-center justify-between gap-3">
        <h2 className="text-sm font-semibold">Price details</h2>

        <span className="rounded-full border border-amber-500/40 bg-amber-500/10 px-2.5 py-1 text-[10px] font-semibold uppercase tracking-wide text-amber-700 dark:text-amber-400">
          Demo pricing
        </span>
      </div>

      <div className="flex flex-wrap items-baseline gap-3">
        <span className="text-3xl font-bold tracking-tight text-foreground">
          {currency.format(pricing.currentPrice)}
        </span>

        <span className="text-sm text-muted-foreground line-through">
          {currency.format(pricing.mrp)}
        </span>

        <span className="rounded-md bg-emerald-500/10 px-2 py-1 text-xs font-semibold text-emerald-700 dark:text-emerald-400">
          {pricing.discountPercent}% off
        </span>
      </div>

      <p className="mt-3 text-sm text-muted-foreground">
        You save {currency.format(pricing.savings)} on this demonstration
        price.
      </p>

      <p className="mt-4 border-t border-border pt-4 text-xs text-muted-foreground">
        Taxes included in the simulated price. No real purchase or payment is
        available.
      </p>

      <p className="mt-3 text-xs leading-5 text-muted-foreground">
        Demonstration pricing is generated for this educational project.
        These amounts are not actual Olist prices, seller quotations or
        commercially available offers.
      </p>
    </section>
  );
}
