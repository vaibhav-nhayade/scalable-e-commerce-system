export const AUTH_CONFIG = {
  endpoints: {
    login: "/api/v1/auth/login",
    register: "/api/v1/auth/register",
    logout: "/api/v1/auth/logout",
    me: "/api/v1/auth/me",
  },
  cookieBased: true,
  credentials: "include",
} as const;
