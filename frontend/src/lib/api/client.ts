import { API_CONFIG } from "./config";
import {
  ApiError,
  ApiNetworkError,
  ApiTimeoutError,
  type ApiErrorResponse,
} from "./errors";

interface RequestOptions extends Omit<RequestInit, "signal"> {
  timeoutMs?: number;
}

function isApiErrorResponse(
  value: unknown,
): value is ApiErrorResponse {
  if (typeof value !== "object" || value === null) {
    return false;
  }

  const candidate = value as Record<string, unknown>;
  const error = candidate.error;

  if (typeof error !== "object" || error === null) {
    return false;
  }

  const detail = error as Record<string, unknown>;

  return (
    typeof detail.message === "string" &&
    typeof detail.code === "number"
  );
}

async function parseResponse(response: Response): Promise<unknown> {
  if (response.status === 204) {
    return undefined;
  }

  const contentType = response.headers.get("content-type") ?? "";

  if (!contentType.includes("application/json")) {
    if (!response.ok) {
      throw new ApiError(
        `Request failed with HTTP ${response.status}.`,
        response.status,
      );
    }

    throw new ApiError(
      "The server returned an unexpected response format.",
      response.status,
    );
  }

  try {
    return await response.json();
  } catch {
    throw new ApiError(
      "The server returned invalid JSON.",
      response.status,
    );
  }
}

export async function apiRequest<T>(
  endpoint: string,
  options: RequestOptions = {},
): Promise<T> {
  const {
    timeoutMs = API_CONFIG.timeoutMs,
    headers,
    ...requestOptions
  } = options;

  const url = `${API_CONFIG.baseUrl}${endpoint}`;

  let response: Response;

  try {
    response = await fetch(url, {
      ...requestOptions,
      headers: {
        Accept: "application/json",
        ...headers,
      },
      signal: AbortSignal.timeout(timeoutMs),
      cache: "no-store",
    });
  } catch (error) {
    if (error instanceof DOMException && error.name === "TimeoutError") {
      throw new ApiTimeoutError();
    }

    throw new ApiNetworkError(
      "Could not reach the Commerce-Forward API. Check that the backend is running.",
    );
  }

  const data = await parseResponse(response);

  if (!response.ok) {
    if (isApiErrorResponse(data)) {
      throw new ApiError(
        data.error.message,
        response.status,
        data.details ?? [],
      );
    }

    throw new ApiError(
      `Request failed with HTTP ${response.status}.`,
      response.status,
    );
  }

  return data as T;
}
