import { apiRequest } from "@/lib/api/client";
import type {
  ApiHealthResponse,
  DatabaseHealthResponse,
} from "@/types/api";

export const healthService = {
  checkApi(): Promise<ApiHealthResponse> {
    return apiRequest("/api/v1/health");
  },

  checkDatabase(): Promise<DatabaseHealthResponse> {
    return apiRequest("/api/v1/health/db");
  },
};
