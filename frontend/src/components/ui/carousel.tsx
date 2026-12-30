"use client";

import * as React from "react";
import { ChevronLeft, ChevronRight } from "lucide-react";

import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";

type CarouselProps = React.ComponentProps<"div"> & {
  children: React.ReactNode;
  index?: number;
  defaultIndex?: number;
  onIndexChange?: (index: number) => void;
};

type CarouselContextValue = {
  index: number;
  count: number;
  goTo: (index: number) => void;
  previous: () => void;
  next: () => void;
};

const CarouselContext =
  React.createContext<CarouselContextValue | null>(null);

function useCarousel() {
  const context = React.useContext(CarouselContext);

  if (!context) {
    throw new Error("Carousel components must be used inside Carousel.");
  }

  return context;
}

function Carousel({
  children,
  className,
  index,
  defaultIndex = 0,
  onIndexChange,
  ...props
}: CarouselProps) {
  const items = React.Children.toArray(children);
  const [internalIndex, setInternalIndex] = React.useState(defaultIndex);

  const currentIndex = index ?? internalIndex;
  const count = items.length;

  const goTo = (nextIndex: number) => {
    const normalized = Math.max(0, Math.min(nextIndex, count - 1));

    if (index === undefined) {
      setInternalIndex(normalized);
    }

    onIndexChange?.(normalized);
  };

  const previous = () => goTo(currentIndex - 1);
  const next = () => goTo(currentIndex + 1);

  return (
    <CarouselContext.Provider
      value={{ index: currentIndex, count, goTo, previous, next }}
    >
      <div
        data-slot="carousel"
        className={cn("relative w-full", className)}
        {...props}
      >
        {children}
      </div>
    </CarouselContext.Provider>
  );
}

function CarouselContent({
  className,
  ...props
}: React.ComponentProps<"div">) {
  const { index } = useCarousel();

  return (
    <div className="overflow-hidden">
      <div
        data-slot="carousel-content"
        className={cn(
          "flex transition-transform duration-300 ease-out",
          className
        )}
        style={{ transform: `translateX(-${index * 100}%)` }}
        {...props}
      />
    </div>
  );
}

function CarouselItem({
  className,
  ...props
}: React.ComponentProps<"div">) {
  return (
    <div
      data-slot="carousel-item"
      className={cn("min-w-0 shrink-0 grow-0 basis-full", className)}
      {...props}
    />
  );
}

function CarouselPrevious({
  className,
  ...props
}: React.ComponentProps<typeof Button>) {
  const { previous, index } = useCarousel();

  return (
    <Button
      type="button"
      variant="outline"
      size="icon"
      aria-label="Previous slide"
      disabled={index === 0}
      onClick={previous}
      className={cn("absolute left-2 top-1/2 z-10 -translate-y-1/2", className)}
      {...props}
    >
      <ChevronLeft />
    </Button>
  );
}

function CarouselNext({
  className,
  ...props
}: React.ComponentProps<typeof Button>) {
  const { next, index, count } = useCarousel();

  return (
    <Button
      type="button"
      variant="outline"
      size="icon"
      aria-label="Next slide"
      disabled={index >= count - 1}
      onClick={next}
      className={cn("absolute right-2 top-1/2 z-10 -translate-y-1/2", className)}
      {...props}
    >
      <ChevronRight />
    </Button>
  );
}

function CarouselIndicator({
  className,
  ...props
}: React.ComponentProps<"div">) {
  const { index, count, goTo } = useCarousel();

  return (
    <div
      data-slot="carousel-indicator"
      className={cn("flex items-center justify-center gap-2", className)}
      {...props}
    >
      {Array.from({ length: count }, (_, itemIndex) => (
        <button
          key={itemIndex}
          type="button"
          aria-label={`Go to slide ${itemIndex + 1}`}
          aria-current={index === itemIndex ? "true" : undefined}
          onClick={() => goTo(itemIndex)}
          className={cn(
            "size-2 rounded-full transition-colors",
            index === itemIndex ? "bg-primary" : "bg-muted-foreground/30"
          )}
        />
      ))}
    </div>
  );
}

export {
  Carousel,
  CarouselContent,
  CarouselItem,
  CarouselPrevious,
  CarouselNext,
  CarouselIndicator,
};
