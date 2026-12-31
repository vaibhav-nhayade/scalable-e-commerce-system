import Link from "next/link";
import { brand } from "@/config/brand";

export default function AdminLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <div className="flex min-h-screen flex-col bg-background">
      <header className="border-b border-border">
        <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-4 sm:px-6 lg:px-8">
          <Link href="/admin/dashboard" className="font-semibold tracking-tight">
            {brand.name} / Administration
          </Link>

          <Link
            href="/"
            className="text-sm text-muted-foreground hover:text-foreground"
          >
            View storefront
          </Link>
        </div>
      </header>

      <main className="mx-auto w-full max-w-7xl flex-1 px-4 py-8 sm:px-6 lg:px-8">
        {children}
      </main>
    </div>
  );
}
