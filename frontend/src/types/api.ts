export interface Product {
  product_id: string;
  product_category_name: string | null;
  product_category_name_english: string | null;
  product_weight_g: number | null;
  product_length_cm: number | null;
  product_height_cm: number | null;
  product_width_cm: number | null;
  product_name_length: number | null;
  product_description_length: number | null;
  product_photos_qty: number | null;
}

export interface ProductListResponse {
  count: number;
  total: number;
  limit: number;
  offset: number;
  products: Product[];
}

export interface Category {
  product_category_name: string;
  product_category_name_english: string | null;
}

export interface CategoryListResponse {
  count: number;
  categories: Category[];
}

export interface CategoryProductListResponse
  extends ProductListResponse {
  category: string;
}

/**
 * Recommendation records contain algorithm-specific fields.
 * The product ID is common to the recommendation algorithms.
 */
export interface RecommendationItem {
  product_id: string;
  [key: string]: unknown;
}

export interface RecommendationResponse {
  recommendation_type: string;
  count: number;
  recommendations: RecommendationItem[];
}

export interface CustomerRecommendationResponse
  extends RecommendationResponse {
  customer_id: string;
}

export interface SimilarProductsResponse
  extends RecommendationResponse {
  product_id: string;
}

export interface ApiHealthResponse {
  status: string;
  service: string;
  timestamp: string;
}

export interface DatabaseHealthResponse {
  status: string;
  database: string;
  database_name: string;
}

export interface ProductQueryParams {
  limit?: number;
  offset?: number;
}

export interface RecommendationQueryParams {
  top_n?: number;
}

export interface PersonalizedRecommendationParams
  extends RecommendationQueryParams {
  top_k?: number;
}
