"use client";

import * as React from "react";
import { Dialog as DialogPrimitive } from "@base-ui/react/dialog";
import { X } from "lucide-react";

import { cn } from "@/lib/utils";

function Sheet({
  ...props
}: DialogPrimitive.Root.Props) {
  return <DialogPrimitive.Root {...props} />;
}

function SheetTrigger({
  ...props
}: DialogPrimitive.Trigger.Props) {
  return <DialogPrimitive.Trigger {...props} />;
}

function SheetClose({
  ...props
}: DialogPrimitive.Close.Props) {
  return <DialogPrimitive.Close {...props} />;
}

type SheetContentProps = DialogPrimitive.Popup.Props & {
  side?: "top" | "right" | "bottom" | "left";
};

function SheetContent({
  side = "right",
  className,
  children,
  ...props
}: SheetContentProps) {
  const sideClasses = {
    top: "inset-x-0 top-0 border-b data-[open]:slide-in-from-top data-[closed]:slide-out-to-top",
    right: "inset-y-0 right-0 h-full w-3/4 border-l sm:max-w-sm data-[open]:slide-in-from-right data-[closed]:slide-out-to-right",
    bottom: "inset-x-0 bottom-0 border-t data-[open]:slide-in-from-bottom data-[closed]:slide-out-to-bottom",
    left: "inset-y-0 left-0 h-full w-3/4 border-r sm:max-w-sm data-[open]:slide-in-from-left data-[closed]:slide-out-to-left",
  };

  return (
    <DialogPrimitive.Portal>
      <DialogPrimitive.Backdrop
        className={cn(
          "fixed inset-0 z-50 bg-black/50",
          "data-[open]:animate-in data-[closed]:animate-out",
          "data-[closed]:fade-out-0 data-[open]:fade-in-0"
        )}
      />
      <DialogPrimitive.Viewport className="fixed inset-0 z-50 overflow-hidden">
        <DialogPrimitive.Popup
          data-slot="sheet-content"
          className={cn(
            "fixed z-50 flex flex-col gap-4 bg-background p-6 shadow-lg",
            "duration-300",
            "data-[open]:animate-in data-[closed]:animate-out",
            sideClasses[side],
            className
          )}
          {...props}
        >
          {children}
          <DialogPrimitive.Close
            aria-label="Close panel"
            className={cn(
              "absolute right-4 top-4 rounded-sm opacity-70",
              "transition-opacity hover:opacity-100",
              "focus-visible:outline-none focus-visible:ring-2",
              "focus-visible:ring-ring/30"
            )}
          >
            <X className="size-4" />
          </DialogPrimitive.Close>
        </DialogPrimitive.Popup>
      </DialogPrimitive.Viewport>
    </DialogPrimitive.Portal>
  );
}

function SheetHeader({
  className,
  ...props
}: React.ComponentProps<"div">) {
  return (
    <div
      className={cn("flex flex-col gap-1.5 text-left", className)}
      {...props}
    />
  );
}

function SheetFooter({
  className,
  ...props
}: React.ComponentProps<"div">) {
  return (
    <div
      className={cn("mt-auto flex flex-col-reverse gap-2 sm:flex-row sm:justify-end", className)}
      {...props}
    />
  );
}

function SheetTitle({
  className,
  ...props
}: DialogPrimitive.Title.Props) {
  return (
    <DialogPrimitive.Title
      className={cn("text-lg font-semibold text-foreground", className)}
      {...props}
    />
  );
}

function SheetDescription({
  className,
  ...props
}: DialogPrimitive.Description.Props) {
  return (
    <DialogPrimitive.Description
      className={cn("text-sm text-muted-foreground", className)}
      {...props}
    />
  );
}

export {
  Sheet,
  SheetTrigger,
  SheetClose,
  SheetContent,
  SheetHeader,
  SheetFooter,
  SheetTitle,
  SheetDescription,
};
