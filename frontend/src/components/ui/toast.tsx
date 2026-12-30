"use client";

import * as React from "react";
import { Toast as ToastPrimitive } from "@base-ui/react/toast";
import { X } from "lucide-react";

import { cn } from "@/lib/utils";

const toastManager = ToastPrimitive.createToastManager();

type ToastProviderProps = {
  children: React.ReactNode;
  timeout?: number;
  limit?: number;
};

function ToastRegion() {
  const manager = ToastPrimitive.useToastManager();

  return (
    <ToastPrimitive.Portal>
      <ToastPrimitive.Viewport
        className={cn(
          "fixed right-0 top-0 z-[100] flex w-full max-w-sm flex-col gap-2",
          "p-4 outline-none sm:bottom-0 sm:top-auto"
        )}
      >
        {manager.toasts.map((toast) => (
          <ToastPrimitive.Root
            key={toast.id}
            toast={toast}
            className={cn(
              "group relative flex w-full flex-col gap-1 rounded-lg",
              "border border-border bg-card p-4 pr-10 text-card-foreground shadow-lg",
              "outline-none transition-all",
              "data-[starting-style]:translate-y-2 data-[starting-style]:opacity-0",
              "data-[ending-style]:translate-y-2 data-[ending-style]:opacity-0"
            )}
          >
            <ToastPrimitive.Content className="min-w-0">
              {toast.title && (
                <ToastPrimitive.Title className="text-sm font-semibold" />
              )}

              {toast.description && (
                <ToastPrimitive.Description className="mt-1 text-sm text-muted-foreground" />
              )}
            </ToastPrimitive.Content>

            <ToastPrimitive.Close
              aria-label="Close notification"
              className="absolute right-3 top-3 rounded-sm text-muted-foreground hover:text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
            >
              <X className="size-4" />
            </ToastPrimitive.Close>
          </ToastPrimitive.Root>
        ))}
      </ToastPrimitive.Viewport>
    </ToastPrimitive.Portal>
  );
}

function ToastProvider({
  children,
  timeout = 5000,
  limit = 3,
}: ToastProviderProps) {
  return (
    <ToastPrimitive.Provider
      toastManager={toastManager}
      timeout={timeout}
      limit={limit}
    >
      {children}
      <ToastRegion />
    </ToastPrimitive.Provider>
  );
}

function useToast() {
  return React.useMemo(
    () => ({
      toast: toastManager.add,
      dismiss: toastManager.close,
      update: toastManager.update,
      promise: toastManager.promise,
    }),
    []
  );
}

export {
  ToastProvider,
  ToastRegion,
  useToast,
  toastManager,
};
