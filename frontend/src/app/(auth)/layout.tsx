import Link from "next/link";
import { brand } from "@/config/brand";

export default function AuthLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <main className="flex min-h-screen flex-col bg-background">
      <header className="border-b border-border px-4 py-5">
        <div className="mx-auto max-w-5xl">
          <Link href="/" className="text-xl font-semibold tracking-tight">
            {brand.name}
          </Link>
        </div>
      </header>

      <div className="flex flex-1 items-center justify-center px-4 py-12">
        {children}
      </div>

      <footer className="border-t border-border px-4 py-5 text-center text-xs text-muted-foreground">
        Educational demonstration only. No real purchases or payments.
      </footer>
    </main>
  );
}
