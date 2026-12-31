export interface ApiErrorDetail {
  code: number;
  message: string;
}

export interface ApiValidationErrorItem {
  field: string;
  message: string;
  error_type: string;
}

export interface ApiErrorResponse {
  error: ApiErrorDetail;
  details?: ApiValidationErrorItem[];
}

export class ApiError extends Error {
  readonly status: number;
  readonly code: number;
  readonly details: ApiValidationErrorItem[];

  constructor(
    message: string,
    status: number,
    details: ApiValidationErrorItem[] = [],
  ) {
    super(message);

    this.name = "ApiError";
    this.status = status;
    this.code = status;
    this.details = details;
  }
}

export class ApiNetworkError extends Error {
  constructor(message = "Unable to connect to the server.") {
    super(message);
    this.name = "ApiNetworkError";
  }
}

export class ApiTimeoutError extends Error {
  constructor(message = "The request timed out.") {
    super(message);
    this.name = "ApiTimeoutError";
  }
}

export function isApiError(error: unknown): error is ApiError {
  return error instanceof ApiError;
}

export function isApiNetworkError(
  error: unknown,
): error is ApiNetworkError {
  return error instanceof ApiNetworkError;
}

export function isApiTimeoutError(
  error: unknown,
): error is ApiTimeoutError {
  return error instanceof ApiTimeoutError;
}
