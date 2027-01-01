
import type { Product } from "@/types/api";

interface ProductSpecificationsProps {
  product: Product;
}

export function ProductSpecifications({
  product,
}: ProductSpecificationsProps) {
  const specifications = [
    {
      label: "Product ID",
      value: product.product_id,
    },
    {
      label: "Category",
      value:
        product.product_category_name_english ??
        product.product_category_name ??
        "Unavailable",
    },
    {
      label: "Weight",
      value:
        product.product_weight_g == null
          ? "Unavailable"
          : product.product_weight_g >= 1000
            ? `${(product.product_weight_g / 1000).toFixed(2)} kg`
            : `${product.product_weight_g} g`,
    },
    {
      label: "Length",
      value:
        product.product_length_cm == null
          ? "Unavailable"
          : `${product.product_length_cm} cm`,
    },
    {
      label: "Width",
      value:
        product.product_width_cm == null
          ? "Unavailable"
          : `${product.product_width_cm} cm`,
    },
    {
      label: "Height",
      value:
        product.product_height_cm == null
          ? "Unavailable"
          : `${product.product_height_cm} cm`,
    },
    {
      label: "Recorded photos",
      value: product.product_photos_qty ?? "Unavailable",
    },
    {
      label: "Name length",
      value: product.product_name_length ?? "Unavailable",
    },
    {
      label: "Description length",
      value: product.product_description_length ?? "Unavailable",
    },
  ];

  return (
    <section className="mt-10">
      <h2 className="text-xl font-semibold tracking-tight">
        Product specifications
      </h2>

      <div className="mt-5 overflow-hidden rounded-xl border border-border">
        {specifications.map((specification, index) => (
          <div
            key={specification.label}
            className={`grid grid-cols-2 gap-4 px-4 py-3 text-sm sm:px-5 ${
              index % 2 === 0 ? "bg-muted/40" : "bg-background"
            }`}
          >
            <span className="text-muted-foreground">
              {specification.label}
            </span>

            <span className="break-all text-right font-medium text-foreground">
              {specification.value}
            </span>
          </div>
        ))}
      </div>
    </section>
  );
}
