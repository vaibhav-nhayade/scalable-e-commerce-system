"use client";

import type { ReactNode } from "react";

import { StoreProvider } from "@/components/providers/store-provider";
import { ThemeProvider } from "@/components/providers/theme-provider";
import { ToastProvider } from "@/components/ui/toast";

interface AppProvidersProps {
  children: ReactNode;
}

export function AppProviders({
  children,
}: AppProvidersProps) {
  return (
    <ThemeProvider defaultTheme="light">
      <StoreProvider>
        <ToastProvider>
          {children}
        </ToastProvider>
      </StoreProvider>
    </ThemeProvider>
  );
}
