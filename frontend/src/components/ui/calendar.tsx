"use client";

import * as React from "react";
import { ChevronLeft, ChevronRight } from "lucide-react";

import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";

type CalendarProps = {
  value?: Date;
  defaultValue?: Date;
  onValueChange?: (date: Date | undefined) => void;
  disabled?: boolean;
  disabledDates?: (date: Date) => boolean;
  minDate?: Date;
  maxDate?: Date;
  className?: string;
};

const weekdays = ["Su", "Mo", "Tu", "We", "Th", "Fr", "Sa"];

function sameDay(a: Date, b: Date) {
  return (
    a.getFullYear() === b.getFullYear() &&
    a.getMonth() === b.getMonth() &&
    a.getDate() === b.getDate()
  );
}

function Calendar({
  value,
  defaultValue,
  onValueChange,
  disabled = false,
  disabledDates,
  minDate,
  maxDate,
  className,
}: CalendarProps) {
  const [internalValue, setInternalValue] =
    React.useState<Date | undefined>(defaultValue);

  const selectedDate = value !== undefined ? value : internalValue;

  const [visibleMonth, setVisibleMonth] = React.useState(() => {
    const initial = value ?? defaultValue ?? new Date();
    return new Date(initial.getFullYear(), initial.getMonth(), 1);
  });

  const year = visibleMonth.getFullYear();
  const month = visibleMonth.getMonth();

  const firstDay = new Date(year, month, 1).getDay();
  const daysInMonth = new Date(year, month + 1, 0).getDate();

  const isDateDisabled = (date: Date) => {
    const beforeMinimum =
      minDate && date.getTime() < new Date(
        minDate.getFullYear(),
        minDate.getMonth(),
        minDate.getDate()
      ).getTime();

    const afterMaximum =
      maxDate && date.getTime() > new Date(
        maxDate.getFullYear(),
        maxDate.getMonth(),
        maxDate.getDate()
      ).getTime();

    return Boolean(
      disabled ||
      beforeMinimum ||
      afterMaximum ||
      disabledDates?.(date)
    );
  };

  const selectDate = (date: Date) => {
    if (isDateDisabled(date)) return;

    if (value === undefined) {
      setInternalValue(date);
    }

    onValueChange?.(date);
  };

  const changeMonth = (offset: number) => {
    setVisibleMonth(new Date(year, month + offset, 1));
  };

  const days = Array.from(
    { length: firstDay + daysInMonth },
    (_, index) => index < firstDay ? null : index - firstDay + 1
  );

  return (
    <div
      data-slot="calendar"
      className={cn("w-full max-w-sm rounded-xl border border-border bg-card p-3", className)}
    >
      <div className="mb-3 flex items-center justify-between">
        <Button
          type="button"
          variant="outline"
          size="icon-sm"
          aria-label="Previous month"
          onClick={() => changeMonth(-1)}
          disabled={disabled}
        >
          <ChevronLeft />
        </Button>

        <div
          className="text-sm font-semibold"
          aria-live="polite"
        >
          {visibleMonth.toLocaleDateString("en-US", {
            month: "long",
            year: "numeric",
          })}
        </div>

        <Button
          type="button"
          variant="outline"
          size="icon-sm"
          aria-label="Next month"
          onClick={() => changeMonth(1)}
          disabled={disabled}
        >
          <ChevronRight />
        </Button>
      </div>

      <div
        className="grid grid-cols-7 gap-1"
        role="grid"
        aria-label="Calendar"
      >
        {weekdays.map((day) => (
          <div
            key={day}
            role="columnheader"
            className="flex h-9 items-center justify-center text-xs font-medium text-muted-foreground"
          >
            {day}
          </div>
        ))}

        {days.map((day, index) => {
          if (day === null) {
            return <div key={`empty-${index}`} />;
          }

          const date = new Date(year, month, day);
          const isSelected =
            selectedDate && sameDay(date, selectedDate);

          const isToday = sameDay(date, new Date());
          const isDisabled = isDateDisabled(date);

          return (
            <button
              key={day}
              type="button"
              role="gridcell"
              aria-label={date.toLocaleDateString()}
              aria-selected={Boolean(isSelected)}
              disabled={isDisabled}
              onClick={() => selectDate(date)}
              className={cn(
                "flex size-9 items-center justify-center rounded-md text-sm",
                "transition-colors hover:bg-accent hover:text-accent-foreground",
                "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                isToday && !isSelected && "border border-border font-semibold",
                isSelected && "bg-primary text-primary-foreground hover:bg-primary",
                isDisabled && "cursor-not-allowed opacity-30 hover:bg-transparent"
              )}
            >
              {day}
            </button>
          );
        })}
      </div>
    </div>
  );
}

export { Calendar };
export type { CalendarProps };
