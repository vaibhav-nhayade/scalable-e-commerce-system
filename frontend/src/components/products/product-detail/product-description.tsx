
import type { Product } from "@/types/api";

interface ProductDescriptionProps {
  product: Product;
}

function formatCategory(product: Product): string {
  const value =
    product.product_category_name_english ??
    product.product_category_name ??
    "general merchandise";

  return value.replaceAll("_", " ").toLowerCase();
}

export function ProductDescription({ product }: ProductDescriptionProps) {
  const category = formatCategory(product);
  const weight =
    product.product_weight_g == null
      ? "not recorded"
      : `${product.product_weight_g} grams`;

  const dimensions =
    product.product_length_cm != null &&
    product.product_width_cm != null &&
    product.product_height_cm != null
      ? `${product.product_length_cm} cm long, ${product.product_width_cm} cm wide and ${product.product_height_cm} cm high`
      : "not fully recorded in the source catalogue";

  return (
    <section className="mt-12 border-t border-border pt-9">
      <div className="max-w-3xl">
        <p className="text-xs font-semibold uppercase tracking-[0.18em] text-muted-foreground">
          Product overview
        </p>

        <h2 className="mt-2 text-2xl font-semibold tracking-tight">
          About this product
        </h2>

        <div className="mt-6 space-y-5 text-sm leading-7 text-muted-foreground">
          <p>
            This catalogue entry belongs to the {category} category in the
            Commerce-Forward marketplace. It is represented by a unique
            product reference that allows the item to be identified and
            retrieved consistently across the product catalogue. The
            classification provides a starting point for product discovery,
            category navigation and future recommendation experiences.
          </p>

          <p>
            According to the available catalogue record, the product has a
            recorded weight of {weight}. Its listed physical dimensions are
            { " " }{dimensions}. These measurements can help customers
            understand the recorded physical characteristics of the catalogue
            item. They should not be interpreted as independently verified
            packaging or installation measurements.
          </p>

          <p>
            Material composition, surface finish, colour, manufacturing
            method and detailed care instructions are not supplied by the
            current Olist product metadata. Consequently, this description
            does not make unsupported claims about whether the item is made
            from wood, metal, ceramic, fabric or any other material. Those
            details should be added after reliable product-level information
            and mapped product images become available.
          </p>

          <p>
            For interior styling, customers can explore this category
            alongside complementary home and furniture products. Final
            placement, compatibility and maintenance decisions should be
            based on the actual manufacturer's instructions and verified
            product characteristics rather than category-level assumptions.
          </p>

          <p>
            Commerce-Forward uses this catalogue record to demonstrate
            structured product discovery, product identification and
            data-driven marketplace functionality. The description is
            generated catalogue copy, not a manufacturer-provided product
            description or a verified statement of materials, finish or
            intended use.
          </p>
        </div>

        <div className="mt-6 rounded-lg border border-border bg-muted/30 p-4">
          <p className="text-xs font-medium text-foreground">
            Catalogue data disclosure
          </p>
          <p className="mt-1 text-xs leading-5 text-muted-foreground">
            This description is generated from available catalogue metadata.
            Unavailable product characteristics have not been invented.
          </p>
        </div>
      </div>
    </section>
  );
}
