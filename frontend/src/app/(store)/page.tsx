import { MarketplaceHero } from "@/components/layout/marketplace-hero";
import { productService } from "@/services/product-service";

function formatCategoryName(value: string): string {
  return value
    .replace(/_/g, " ")
    .replace(/\b\w/g, (character) => character.toUpperCase());
}

async function getMarketplaceCategories() {
  try {
    const response = await productService.getCategories();

    return response.categories ?? [];
  } catch {
    return [];
  }
}

export default async function StoreHomePage() {
  const categories = await getMarketplaceCategories();

  return (
    <>
      <MarketplaceHero categoryCount={categories.length} />

      <section
        id="categories"
        className="mx-auto max-w-7xl scroll-mt-24 px-4 py-16 sm:px-6 lg:px-8 lg:py-20"
      >
        <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <p className="text-xs font-semibold uppercase tracking-[0.18em] text-muted-foreground">
              Explore the marketplace
            </p>

            <h2 className="mt-3 text-3xl font-semibold tracking-tight">
              Browse categories
            </h2>

            <p className="mt-3 max-w-xl text-sm leading-6 text-muted-foreground">
              Discover the product categories available in our marketplace.
            </p>
          </div>

          <p className="text-sm text-muted-foreground">
            {categories.length} categories
          </p>
        </div>

        {categories.length > 0 ? (
          <div className="mt-9 grid grid-cols-2 gap-3 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5">
            {categories.map((category) => {
              const categoryName =
                category.product_category_name_english ||
                category.product_category_name;

              return (
                <div
                  key={category.product_category_name}
                  className="group flex min-h-28 items-center rounded-xl border border-border bg-card p-4 transition-colors hover:bg-accent"
                >
                  <div>
                    <p className="text-sm font-semibold leading-5">
                      {formatCategoryName(categoryName)}
                    </p>

                    <p className="mt-2 text-xs text-muted-foreground">
                      Explore category
                    </p>
                  </div>
                </div>
              );
            })}
          </div>
        ) : (
          <div className="mt-9 rounded-xl border border-border bg-card px-6 py-12 text-center">
            <p className="font-medium">
              Categories are currently unavailable.
            </p>

            <p className="mt-2 text-sm text-muted-foreground">
              Please check the backend connection and try again.
            </p>
          </div>
        )}
      </section>

      <section className="border-y border-border bg-surface-secondary">
        <div className="mx-auto grid max-w-7xl gap-10 px-4 py-16 sm:px-6 md:grid-cols-3 lg:px-8">
          <div>
            <p className="text-sm font-semibold">
              Thoughtful discovery
            </p>
            <p className="mt-2 text-sm leading-6 text-muted-foreground">
              Explore a structured product catalogue with a focus on
              relevant discovery.
            </p>
          </div>

          <div>
            <p className="text-sm font-semibold">
              Data-driven experience
            </p>
            <p className="mt-2 text-sm leading-6 text-muted-foreground">
              Built on real marketplace data and designed to support
              recommendation technology.
            </p>
          </div>

          <div>
            <p className="text-sm font-semibold">
              Engineering-led platform
            </p>
            <p className="mt-2 text-sm leading-6 text-muted-foreground">
              Developed with modern frontend, backend and database
              technologies.
            </p>
          </div>
        </div>
      </section>
    </>
  );
}
