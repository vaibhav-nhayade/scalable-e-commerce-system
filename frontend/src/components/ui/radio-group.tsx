"use client";

import * as React from "react";
import { RadioGroup as RadioGroupPrimitive } from "@base-ui/react/radio-group";
import { Radio as RadioPrimitive } from "@base-ui/react/radio";

import { cn } from "@/lib/utils";

type RadioGroupProps<Value = string> =
  RadioGroupPrimitive.Props<Value> & {
    orientation?: "horizontal" | "vertical";
  };

function RadioGroup<Value = string>({
  className,
  orientation = "vertical",
  ...props
}: RadioGroupProps<Value>) {
  return (
    <RadioGroupPrimitive
      data-slot="radio-group"
      aria-orientation={orientation}
      className={cn(
        "flex gap-3",
        orientation === "horizontal"
          ? "flex-row flex-wrap"
          : "flex-col",
        className
      )}
      {...props}
    />
  );
}

function RadioGroupItem<Value = string>({
  className,
  ...props
}: RadioPrimitive.Root.Props<Value>) {
  return (
    <RadioPrimitive.Root
      data-slot="radio-group-item"
      className={cn(
        "inline-flex size-4 shrink-0 items-center justify-center",
        "rounded-full border border-input bg-background",
        "transition-colors duration-200",
        "data-[checked]:border-primary",
        "focus-visible:outline-none focus-visible:ring-2",
        "focus-visible:ring-ring/30 focus-visible:ring-offset-2",
        "data-[disabled]:cursor-not-allowed data-[disabled]:opacity-50",
        className
      )}
      {...props}
    >
      <RadioPrimitive.Indicator className="flex items-center justify-center">
        <span className="size-2 rounded-full bg-primary" />
      </RadioPrimitive.Indicator>
    </RadioPrimitive.Root>
  );
}

export { RadioGroup, RadioGroupItem };
