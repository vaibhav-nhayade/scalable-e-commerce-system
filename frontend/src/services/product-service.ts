
import { apiRequest } from "@/lib/api/client";
import type {
  CategoryListResponse,
  CategoryProductListResponse,
  Product,
  ProductListResponse,
  ProductQueryParams,
} from "@/types/api";

function buildQuery(params: object): string {
  const query = new URLSearchParams();

  for (const [key, value] of Object.entries(params)) {
    if (typeof value === "number") {
      query.set(key, String(value));
    }
  }

  const result = query.toString();

  return result ? `?${result}` : "";
}

export const productService = {
  getProducts(
    params: ProductQueryParams = {},
  ): Promise<ProductListResponse> {
    return apiRequest(
      `/api/v1/products/${buildQuery(params)}`,
    );
  },

  getCategories(): Promise<CategoryListResponse> {
    return apiRequest("/api/v1/products/categories");
  },

  getProductsByCategory(
    categoryName: string,
    params: ProductQueryParams = {},
  ): Promise<CategoryProductListResponse> {
    return apiRequest(
      `/api/v1/products/category/${encodeURIComponent(categoryName)}${buildQuery(params)}`,
    );
  },

  getProductById(productId: string): Promise<{ product: Product }> {
    return apiRequest(
      `/api/v1/products/${encodeURIComponent(productId)}`,
    );
  },
};
