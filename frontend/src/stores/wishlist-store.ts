import { create } from "zustand";
import { createJSONStorage, persist } from "zustand/middleware";

export interface WishlistItem {
  productId: string;
  name: string;
  unitPrice: number;
  imageUrl?: string;
  category?: string;
}

interface WishlistState {
  items: WishlistItem[];

  addItem: (product: WishlistItem) => void;
  removeItem: (productId: string) => void;
  toggleItem: (product: WishlistItem) => void;
  isInWishlist: (productId: string) => boolean;
  clearWishlist: () => void;
}

function isValidProduct(product: WishlistItem): boolean {
  return (
    product.productId.trim().length > 0 &&
    product.name.trim().length > 0 &&
    Number.isFinite(product.unitPrice) &&
    product.unitPrice >= 0
  );
}

export const useWishlistStore = create<WishlistState>()(
  persist(
    (set, get) => ({
      items: [],

      addItem: (product) => {
        if (!isValidProduct(product)) {
          throw new Error("Invalid wishlist product.");
        }

        if (get().items.some(
          (item) => item.productId === product.productId,
        )) {
          return;
        }

        set((state) => ({
          items: [...state.items, product],
        }));
      },

      removeItem: (productId) => {
        set((state) => ({
          items: state.items.filter(
            (item) => item.productId !== productId,
          ),
        }));
      },

      toggleItem: (product) => {
        if (!isValidProduct(product)) {
          throw new Error("Invalid wishlist product.");
        }

        if (get().isInWishlist(product.productId)) {
          get().removeItem(product.productId);
        } else {
          get().addItem(product);
        }
      },

      isInWishlist: (productId) =>
        get().items.some(
          (item) => item.productId === productId,
        ),

      clearWishlist: () => {
        set({ items: [] });
      },
    }),
    {
      name: "commerce-forward-wishlist",
      storage: createJSONStorage(() => localStorage),
      skipHydration: true,
      partialize: (state) => ({
        items: state.items,
      }),
      version: 1,
    },
  ),
);
