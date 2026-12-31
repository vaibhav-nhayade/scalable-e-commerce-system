import type { ReactNode } from "react";

import { SiteHeader } from "@/components/layout/site-header";
import { SiteFooter } from "@/components/layout/site-footer";

export default function StoreLayout({
  children,
}: Readonly<{
  children: ReactNode;
}>) {
  return (
    <div className="flex min-h-screen flex-col">
      <SiteHeader />

      <main className="min-w-0 flex-1">
        {children}
      </main>

      <SiteFooter />
    </div>
  );
}
