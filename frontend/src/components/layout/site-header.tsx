import Link from "next/link";

import { brand } from "@/config/brand";
import { MainNavigation } from "@/components/navigation/main-navigation";

export function SiteHeader() {
  return (
    <header className="sticky top-0 z-40 border-b border-border bg-background/95 backdrop-blur">
      <div className="mx-auto flex h-16 max-w-7xl items-center justify-between gap-6 px-4 sm:px-6 lg:px-8">
        <Link
          href="/"
          aria-label={`${brand.name} home`}
          className="shrink-0 text-lg font-bold tracking-tight sm:text-xl"
        >
          {brand.name}
          <span className="text-primary">.</span>
        </Link>

        <div className="hidden sm:block">
          <MainNavigation />
        </div>

        <Link
          href="/login"
          className="inline-flex h-9 shrink-0 items-center justify-center rounded-md bg-primary px-4 text-sm font-medium text-primary-foreground transition-opacity hover:opacity-90"
        >
          Sign in
        </Link>
      </div>

      <div className="border-t border-border px-4 py-3 sm:hidden">
        <MainNavigation />
      </div>
    </header>
  );
}
