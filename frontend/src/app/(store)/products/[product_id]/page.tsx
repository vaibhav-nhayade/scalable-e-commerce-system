
import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";

import { ProductGallery } from "@/components/products/product-detail/product-gallery";
import { ProductInformation } from "@/components/products/product-detail/product-information";
import { ProductDescription } from "@/components/products/product-detail/product-description";
import { ProductSpecifications } from "@/components/products/product-detail/product-specifications";

import { productService } from "@/services/product-service";
import {
  isApiError,
  isApiNetworkError,
  isApiTimeoutError,
} from "@/lib/api/errors";

interface ProductDetailPageProps {
  params: Promise<{
    product_id: string;
  }>;
}

export async function generateMetadata({
  params,
}: ProductDetailPageProps): Promise<Metadata> {
  const { product_id } = await params;

  return {
    title: `Product ${product_id.slice(0, 8)}`,
    description: "Explore product information on Commerce-Forward.",
  };
}

export default async function ProductDetailPage({
  params,
}: ProductDetailPageProps) {
  const { product_id } = await params;

  if (!/^[a-fA-F0-9]{32}$/.test(product_id)) {
    notFound();
  }

  let product;

  try {
    const response = await productService.getProductById(product_id);
    product = response.product;
  } catch (error) {
    if (isApiError(error) && error.status === 404) {
      notFound();
    }

    if (
      isApiError(error) ||
      isApiNetworkError(error) ||
      isApiTimeoutError(error)
    ) {
      throw error;
    }

    throw error;
  }

  if (!product) {
    notFound();
  }

  const category =
    product.product_category_name_english ??
    product.product_category_name ??
    "Product";

  const formattedCategory = category.replaceAll("_", " ");

  return (
    <main className="mx-auto w-full max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <nav
        aria-label="Breadcrumb"
        className="mb-8 flex flex-wrap items-center gap-2 text-sm text-muted-foreground"
      >
        <Link href="/" className="transition-colors hover:text-foreground">
          Home
        </Link>

        <span aria-hidden="true">/</span>

        <Link
          href="/products"
          className="transition-colors hover:text-foreground"
        >
          Products
        </Link>

        <span aria-hidden="true">/</span>

        <span className="font-medium text-foreground">
          {formattedCategory}
        </span>
      </nav>

      <div className="grid grid-cols-1 items-start gap-10 lg:grid-cols-2 lg:gap-16">
        <ProductGallery category={category} />

        <ProductInformation product={product} />
      </div>

      <ProductDescription product={product} />

      <ProductSpecifications product={product} />

      <section className="mt-14 border-t border-border pt-8">
        <h2 className="text-xl font-semibold tracking-tight">
          Discover more products
        </h2>

        <p className="mt-2 text-sm text-muted-foreground">
          Explore other products available in the marketplace catalogue.
        </p>

        <Link
          href="/products"
          className="mt-5 inline-flex h-10 items-center justify-center rounded-lg bg-primary px-5 text-sm font-medium text-primary-foreground transition-opacity hover:opacity-90"
        >
          Browse products
        </Link>
      </section>
    </main>
  );
}
