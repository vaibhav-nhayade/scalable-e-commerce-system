import Link from "next/link";

export function MainNavigation() {
  return (
    <nav
      aria-label="Main navigation"
      className="flex items-center gap-5 text-sm font-medium"
    >
      <Link
        href="/"
        className="text-foreground transition-colors hover:text-primary"
      >
        Home
      </Link>

      <Link
        href="/#categories"
        className="text-muted-foreground transition-colors hover:text-foreground"
      >
        Categories
      </Link>

      <Link
        href="/login"
        className="text-muted-foreground transition-colors hover:text-foreground"
      >
        Account
      </Link>
    </nav>
  );
}
