const DEFAULT_API_BASE_URL = "http://127.0.0.1:8000";

function normalizeUrl(value: string): string {
  return value.replace(/\/+$/, "");
}

function validateApiUrl(value: string): string {
  try {
    const url = new URL(value);

    if (!["http:", "https:"].includes(url.protocol)) {
      throw new Error("Unsupported protocol.");
    }

    return normalizeUrl(value);
  } catch {
    throw new Error(
      "NEXT_PUBLIC_API_BASE_URL must be a valid HTTP or HTTPS URL.",
    );
  }
}

export const ENV = {
  apiBaseUrl: validateApiUrl(
    process.env.NEXT_PUBLIC_API_BASE_URL?.trim() ||
      DEFAULT_API_BASE_URL,
  ),
  isDevelopment: process.env.NODE_ENV === "development",
  isProduction: process.env.NODE_ENV === "production",
} as const;
