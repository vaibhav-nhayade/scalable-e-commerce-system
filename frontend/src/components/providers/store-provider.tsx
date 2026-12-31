"use client";

import { useEffect } from "react";

import { useCartStore } from "@/stores/cart-store";
import { useWishlistStore } from "@/stores/wishlist-store";

interface StoreProviderProps {
  children: React.ReactNode;
}

export function StoreProvider({
  children,
}: StoreProviderProps) {
  useEffect(() => {
    void useCartStore.persist.rehydrate();
    void useWishlistStore.persist.rehydrate();
  }, []);

  return children;
}
