"use client";

import * as React from "react";
import { Combobox } from "@base-ui/react/combobox";
import { Check, Search } from "lucide-react";

import { cn } from "@/lib/utils";

type CommandOption = {
  value: string;
  label: string;
  description?: string;
  disabled?: boolean;
};

type CommandProps = {
  options: CommandOption[];
  value?: string | null;
  defaultValue?: string | null;
  onValueChange?: (value: string | null) => void;
  placeholder?: string;
  emptyMessage?: string;
  disabled?: boolean;
  className?: string;
};

function Command({
  options,
  value,
  defaultValue,
  onValueChange,
  placeholder = "Search commands...",
  emptyMessage = "No results found.",
  disabled = false,
  className,
}: CommandProps) {
  const [internalValue, setInternalValue] =
    React.useState<string | null>(defaultValue ?? null);

  const selectedValue = value !== undefined ? value : internalValue;

  return (
    <Combobox.Root<string>
      value={selectedValue}
      onValueChange={(nextValue) => {
        if (value === undefined) {
          setInternalValue(nextValue);
        }

        onValueChange?.(nextValue);
      }}
      items={options}
      itemToStringLabel={(item) => item}
      disabled={disabled}
      autoHighlight
    >
      <div
        data-slot="command"
        className={cn(
          "overflow-hidden rounded-xl border border-border bg-popover text-popover-foreground shadow-lg",
          className
        )}
      >
        <div className="flex items-center gap-2 border-b border-border px-3">
          <Search className="size-4 shrink-0 text-muted-foreground" aria-hidden="true" />

          <Combobox.Input
            placeholder={placeholder}
            aria-label="Search commands"
            className="h-11 w-full bg-transparent text-sm outline-none placeholder:text-muted-foreground disabled:cursor-not-allowed"
          />
        </div>

        <Combobox.List
          className="max-h-72 overflow-y-auto p-1 outline-none"
        >
          {options.map((option) => (
            <Combobox.Item
              key={option.value}
              value={option.value}
              disabled={option.disabled}
              className={cn(
                "flex cursor-pointer items-center gap-2 rounded-md px-3 py-2 text-sm",
                "outline-none data-[highlighted]:bg-accent",
                "data-[highlighted]:text-accent-foreground",
                "data-[disabled]:pointer-events-none data-[disabled]:opacity-40"
              )}
            >
              <span className="min-w-0 flex-1">
                <span className="block">{option.label}</span>
                {option.description && (
                  <span className="block text-xs text-muted-foreground">
                    {option.description}
                  </span>
                )}
              </span>

              <Combobox.Value>
                {selectedValue === option.value && (
                  <Check className="size-4" aria-hidden="true" />
                )}
              </Combobox.Value>
            </Combobox.Item>
          ))}

          <Combobox.Empty className="px-3 py-6 text-center text-sm text-muted-foreground">
            {emptyMessage}
          </Combobox.Empty>
        </Combobox.List>
      </div>
    </Combobox.Root>
  );
}

export { Command };
export type { CommandProps, CommandOption };
