import { brand } from "@/config/brand";

export const APP_CONFIG = {
  name: brand.name,
  description: brand.description,
  locale: brand.locale,
  currency: brand.currency,

  pagination: {
    defaultPageSize: 20,
    maxPageSize: 100,
  },

  cart: {
    minimumQuantity: 1,
    maximumQuantity: 99,
  },

  features: {
    recommendations: true,
    wishlist: true,
    simulatedCheckout: true,
    authentication: true,
  },
} as const;
