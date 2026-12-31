import { apiRequest } from "@/lib/api/client";
import { AUTH_CONFIG } from "@/lib/auth/config";
import { normalizeAuthError } from "@/lib/auth/auth-errors";
import type {
  AuthResponse,
  AuthStateResponse,
  LoginCredentials,
  RegisterCredentials,
} from "@/types/auth";
import { useUserStore } from "@/stores/user-store";

const requestOptions = {
  credentials: AUTH_CONFIG.credentials,
} as const;

export const authService = {
  async login(
    credentials: LoginCredentials,
  ): Promise<AuthResponse> {
    try {
      const response = await apiRequest<AuthResponse>(
        AUTH_CONFIG.endpoints.login,
        {
          method: "POST",
          ...requestOptions,
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify(credentials),
        },
      );

      useUserStore.getState().setUser(response.user);

      return response;
    } catch (error) {
      throw normalizeAuthError(error);
    }
  },

  async register(
    credentials: RegisterCredentials,
  ): Promise<AuthResponse> {
    try {
      const response = await apiRequest<AuthResponse>(
        AUTH_CONFIG.endpoints.register,
        {
          method: "POST",
          ...requestOptions,
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify(credentials),
        },
      );

      useUserStore.getState().setUser(response.user);

      return response;
    } catch (error) {
      throw normalizeAuthError(error);
    }
  },

  async getCurrentUser(): Promise<AuthStateResponse> {
    try {
      const response = await apiRequest<AuthStateResponse>(
        AUTH_CONFIG.endpoints.me,
        {
          method: "GET",
          ...requestOptions,
        },
      );

      if (response.user) {
        useUserStore.getState().setUser(response.user);
      } else {
        useUserStore.getState().clearUser();
      }

      return response;
    } catch (error) {
      const authError = normalizeAuthError(error);

      if (authError.status === 401) {
        useUserStore.getState().clearUser();
      }

      throw authError;
    }
  },

  async logout(): Promise<void> {
    try {
      await apiRequest<void>(
        AUTH_CONFIG.endpoints.logout,
        {
          method: "POST",
          ...requestOptions,
        },
      );

      useUserStore.getState().clearUser();
    } catch (error) {
      throw normalizeAuthError(error);
    }
  },
};
