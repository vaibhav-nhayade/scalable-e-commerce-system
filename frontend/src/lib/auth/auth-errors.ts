import {
  ApiError,
  ApiNetworkError,
  ApiTimeoutError,
} from "@/lib/api/errors";

export type AuthErrorCode =
  | "INVALID_CREDENTIALS"
  | "EMAIL_ALREADY_EXISTS"
  | "UNAUTHORIZED"
  | "FORBIDDEN"
  | "VALIDATION_FAILED"
  | "NETWORK_ERROR"
  | "TIMEOUT"
  | "SERVER_ERROR"
  | "UNKNOWN";

export class AuthError extends Error {
  readonly code: AuthErrorCode;
  readonly status?: number;

  constructor(
    message: string,
    code: AuthErrorCode,
    status?: number,
  ) {
    super(message);
    this.name = "AuthError";
    this.code = code;
    this.status = status;
  }
}

export function normalizeAuthError(error: unknown): AuthError {
  if (error instanceof AuthError) {
    return error;
  }

  if (error instanceof ApiNetworkError) {
    return new AuthError(
      error.message,
      "NETWORK_ERROR",
    );
  }

  if (error instanceof ApiTimeoutError) {
    return new AuthError(
      error.message,
      "TIMEOUT",
    );
  }

  if (error instanceof ApiError) {
    if (error.status === 401) {
      return new AuthError(
        "Invalid email or password.",
        "INVALID_CREDENTIALS",
        401,
      );
    }

    if (error.status === 403) {
      return new AuthError(
        "You do not have permission to perform this action.",
        "FORBIDDEN",
        403,
      );
    }

    if (error.status === 409) {
      return new AuthError(
        "An account with this email may already exist.",
        "EMAIL_ALREADY_EXISTS",
        409,
      );
    }

    if (error.status === 422) {
      return new AuthError(
        "Please check the information you entered.",
        "VALIDATION_FAILED",
        422,
      );
    }

    if (error.status >= 500) {
      return new AuthError(
        "The authentication service is temporarily unavailable.",
        "SERVER_ERROR",
        error.status,
      );
    }

    return new AuthError(
      error.message,
      "UNKNOWN",
      error.status,
    );
  }

  return new AuthError(
    "An unexpected authentication error occurred.",
    "UNKNOWN",
  );
}
