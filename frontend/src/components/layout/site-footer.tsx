
import Link from "next/link";

import { brand } from "@/config/brand";

export function SiteFooter() {
  return (
    <footer className="border-t border-border bg-background">
      <div className="mx-auto grid max-w-7xl gap-8 px-4 py-10 sm:px-6 md:grid-cols-2 lg:px-8">
        <div>
          <Link
            href="/"
            className="text-lg font-bold tracking-tight"
          >
            {brand.name}.
          </Link>

          <p className="mt-3 max-w-sm text-sm leading-6 text-muted-foreground">
            {brand.description}
          </p>
        </div>

        <div className="md:text-right">
          <p className="text-sm font-semibold">
            Important information
          </p>

          <p className="mt-3 text-sm leading-6 text-muted-foreground">
            Educational demonstration only. No real purchases or
            payments are processed.
          </p>
        </div>
      </div>

      <div className="border-t border-border">
        <div className="mx-auto max-w-7xl px-4 py-5 text-xs text-muted-foreground sm:px-6 lg:px-8">
          {brand.name}. All rights reserved. Educational project.
        </div>
      </div>
    </footer>
  );
}
