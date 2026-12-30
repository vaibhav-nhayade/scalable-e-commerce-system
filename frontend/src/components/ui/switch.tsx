"use client";

import * as React from "react";
import { Switch as SwitchPrimitive } from "@base-ui/react/switch";

import { cn } from "@/lib/utils";

function Switch({
  className,
  ...props
}: SwitchPrimitive.Root.Props) {
  return (
    <SwitchPrimitive.Root
      data-slot="switch"
      className={cn(
        "group/switch relative inline-flex h-6 w-11 shrink-0",
        "cursor-pointer items-center rounded-full border border-transparent",
        "bg-muted transition-colors duration-200",
        "data-[checked]:bg-primary",
        "focus-visible:outline-none focus-visible:ring-2",
        "focus-visible:ring-ring/30 focus-visible:ring-offset-2",
        "data-[disabled]:cursor-not-allowed data-[disabled]:opacity-50",
        className
      )}
      {...props}
    >
      <SwitchPrimitive.Thumb
        className={cn(
          "pointer-events-none block size-5 rounded-full",
          "bg-background shadow-sm ring-0",
          "transition-transform duration-200",
          "group-data-[checked]/switch:translate-x-5",
          "group-data-[unchecked]/switch:translate-x-0"
        )}
      />
    </SwitchPrimitive.Root>
  );
}

export { Switch };
