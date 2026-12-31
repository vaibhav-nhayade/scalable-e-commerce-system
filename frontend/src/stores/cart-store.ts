import { create } from "zustand";
import { createJSONStorage, persist } from "zustand/middleware";

export interface CartItem {
  productId: string;
  name: string;
  unitPrice: number;
  imageUrl?: string;
  category?: string;
  quantity: number;
}

interface AddToCartInput {
  productId: string;
  name: string;
  unitPrice: number;
  imageUrl?: string;
  category?: string;
  quantity?: number;
}

interface CartState {
  items: CartItem[];

  addItem: (product: AddToCartInput) => void;
  removeItem: (productId: string) => void;
  updateQuantity: (productId: string, quantity: number) => void;
  clearCart: () => void;

  getItemCount: () => number;
  getSubtotal: () => number;
}

function isValidProduct(product: AddToCartInput): boolean {
  return (
    product.productId.trim().length > 0 &&
    product.name.trim().length > 0 &&
    Number.isFinite(product.unitPrice) &&
    product.unitPrice >= 0
  );
}

export const useCartStore = create<CartState>()(
  persist(
    (set, get) => ({
      items: [],

      addItem: (product) => {
        if (!isValidProduct(product)) {
          throw new Error("Invalid product information.");
        }

        const quantity = product.quantity ?? 1;

        if (!Number.isInteger(quantity) || quantity <= 0) {
          throw new Error("Quantity must be a positive integer.");
        }

        set((state) => {
          const existing = state.items.find(
            (item) => item.productId === product.productId,
          );

          if (existing) {
            return {
              items: state.items.map((item) =>
                item.productId === product.productId
                  ? {
                      ...item,
                      quantity: item.quantity + quantity,
                    }
                  : item,
              ),
            };
          }

          return {
            items: [
              ...state.items,
              {
                ...product,
                quantity,
              },
            ],
          };
        });
      },

      removeItem: (productId) => {
        set((state) => ({
          items: state.items.filter(
            (item) => item.productId !== productId,
          ),
        }));
      },

      updateQuantity: (productId, quantity) => {
        if (!Number.isInteger(quantity)) {
          throw new Error("Quantity must be an integer.");
        }

        if (quantity <= 0) {
          get().removeItem(productId);
          return;
        }

        set((state) => ({
          items: state.items.map((item) =>
            item.productId === productId
              ? { ...item, quantity }
              : item,
          ),
        }));
      },

      clearCart: () => {
        set({ items: [] });
      },

      getItemCount: () =>
        get().items.reduce(
          (total, item) => total + item.quantity,
          0,
        ),

      getSubtotal: () =>
        get().items.reduce(
          (total, item) =>
            total + item.unitPrice * item.quantity,
          0,
        ),
    }),
    {
      name: "commerce-forward-cart",
      storage: createJSONStorage(() => localStorage),
      skipHydration: true,
      partialize: (state) => ({
        items: state.items,
      }),
      version: 1,
    },
  ),
);
