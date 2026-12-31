import type { AuthUser } from "@/types/auth";

export type RouteAccess =
  | "public"
  | "authenticated"
  | "admin";

export function getRouteAccess(pathname: string): RouteAccess {
  if (
    pathname === "/admin" ||
    pathname.startsWith("/admin/")
  ) {
    return "admin";
  }

  if (
    pathname === "/account" ||
    pathname.startsWith("/account/") ||
    pathname === "/checkout" ||
    pathname.startsWith("/checkout/") ||
    pathname === "/orders" ||
    pathname.startsWith("/orders/")
  ) {
    return "authenticated";
  }

  return "public";
}

/**
 * Client-side navigation convenience only.
 * This function is NOT a security boundary.
 * The backend must independently verify sessions and roles.
 */
export function canAccessRoute(
  pathname: string,
  user: AuthUser | null,
): boolean {
  const access = getRouteAccess(pathname);

  if (access === "public") {
    return true;
  }

  if (!user) {
    return false;
  }

  if (access === "admin") {
    return user.role === "admin";
  }

  return true;
}
