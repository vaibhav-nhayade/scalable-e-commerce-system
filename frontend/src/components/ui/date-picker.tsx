"use client";

import * as React from "react";

import { cn } from "@/lib/utils";

type DatePickerProps = Omit<
  React.ComponentProps<"input">,
  "type" | "value" | "defaultValue" | "onChange"
> & {
  value?: string;
  defaultValue?: string;
  onValueChange?: (value: string) => void;
};

function DatePicker({
  className,
  value,
  defaultValue,
  onValueChange,
  ...props
}: DatePickerProps) {
  const [internalValue, setInternalValue] =
    React.useState(defaultValue ?? "");

  const controlled = value !== undefined;

  return (
    <input
      data-slot="date-picker"
      type="date"
      value={controlled ? value : internalValue}
      onChange={(event) => {
        if (!controlled) {
          setInternalValue(event.target.value);
        }

        onValueChange?.(event.target.value);
      }}
      className={cn(
        "flex h-10 w-full rounded-md border border-input bg-background",
        "px-3 py-2 text-sm text-foreground shadow-xs",
        "outline-none transition-colors",
        "focus-visible:border-ring focus-visible:ring-2 focus-visible:ring-ring/30",
        "disabled:cursor-not-allowed disabled:opacity-50",
        className
      )}
      {...props}
    />
  );
}

export { DatePicker };
export type { DatePickerProps };
