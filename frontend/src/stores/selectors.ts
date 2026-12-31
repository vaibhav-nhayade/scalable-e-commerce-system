import type { CartItem } from "./cart-store";
import type { WishlistItem } from "./wishlist-store";

export const selectCartItems = (
  state: { items: CartItem[] },
) => state.items;

export const selectCartItemCount = (
  state: { items: CartItem[] },
) =>
  state.items.reduce(
    (total, item) => total + item.quantity,
    0,
  );

export const selectCartSubtotal = (
  state: { items: CartItem[] },
) =>
  state.items.reduce(
    (total, item) =>
      total + item.unitPrice * item.quantity,
    0,
  );

export const selectWishlistItems = (
  state: { items: WishlistItem[] },
) => state.items;

export const selectWishlistCount = (
  state: { items: WishlistItem[] },
) => state.items.length;
