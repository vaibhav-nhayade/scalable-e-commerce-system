import Link from "next/link";
import { brand } from "@/config/brand";

export default function StoreLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <div className="flex min-h-screen flex-col">
      <header className="border-b border-border bg-background">
        <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-4 sm:px-6 lg:px-8">
          <Link
            href="/"
            className="text-xl font-semibold tracking-tight"
          >
            {brand.name}
          </Link>

          <nav
            aria-label="Main navigation"
            className="flex items-center gap-5 text-sm"
          >
            <Link
              href="/"
              className="text-muted-foreground transition-colors hover:text-foreground"
            >
              Home
            </Link>

            <Link
              href="/login"
              className="text-muted-foreground transition-colors hover:text-foreground"
            >
              Account
            </Link>
          </nav>
        </div>
      </header>

      <main className="flex-1">
        {children}
      </main>

      <footer className="border-t border-border">
        <div className="mx-auto max-w-7xl px-4 py-6 text-sm text-muted-foreground sm:px-6 lg:px-8">
          {brand.name} — Educational demonstration platform.
        </div>
      </footer>
    </div>
  );
}
