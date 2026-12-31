const DEFAULT_API_BASE_URL = "http://127.0.0.1:8000";

function normalizeBaseUrl(url: string): string {
  return url.replace(/\/+$/, "");
}

export const API_CONFIG = {
  baseUrl: normalizeBaseUrl(
    process.env.NEXT_PUBLIC_API_BASE_URL?.trim() ||
      DEFAULT_API_BASE_URL,
  ),
  timeoutMs: 20_000,
} as const;
