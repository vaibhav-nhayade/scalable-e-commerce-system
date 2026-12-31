import { ENV } from "@/lib/env";

export const API_CONFIG = {
  baseUrl: ENV.apiBaseUrl,
  timeoutMs: 20_000,
} as const;
