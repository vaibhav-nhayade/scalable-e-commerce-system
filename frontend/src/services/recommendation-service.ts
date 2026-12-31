// @'
import { apiRequest } from "@/lib/api/client";
import type {
  CustomerRecommendationResponse,
  PersonalizedRecommendationParams,
  RecommendationQueryParams,
  RecommendationResponse,
  SimilarProductsResponse,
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

export const recommendationService = {
  getPopularRecommendations(
    params: RecommendationQueryParams = {},
  ): Promise<RecommendationResponse> {
    return apiRequest(
      `/api/v1/recommendations/popular${buildQuery(params)}`,
    );
  },

  getHybridRecommendations(
    customerId: string,
    params: PersonalizedRecommendationParams = {},
  ): Promise<CustomerRecommendationResponse> {
    return apiRequest(
      `/api/v1/recommendations/customers/${encodeURIComponent(customerId)}/hybrid${buildQuery(params)}`,
    );
  },

  getCollaborativeRecommendations(
    customerId: string,
    params: PersonalizedRecommendationParams = {},
  ): Promise<CustomerRecommendationResponse> {
    return apiRequest(
      `/api/v1/recommendations/customers/${encodeURIComponent(customerId)}/collaborative${buildQuery(params)}`,
    );
  },

  getItemBasedRecommendations(
    customerId: string,
    params: RecommendationQueryParams = {},
  ): Promise<CustomerRecommendationResponse> {
    return apiRequest(
      `/api/v1/recommendations/customers/${encodeURIComponent(customerId)}/items${buildQuery(params)}`,
    );
  },

  getSimilarProducts(
    productId: string,
    params: RecommendationQueryParams = {},
  ): Promise<SimilarProductsResponse> {
    return apiRequest(
      `/api/v1/recommendations/products/${encodeURIComponent(productId)}/similar${buildQuery(params)}`,
    );
  },
};
// '@ | Set-Content .\src\services\recommendation-service.ts -Encoding utf8