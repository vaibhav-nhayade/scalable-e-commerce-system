import Link from "next/link";

export default function NotFound() {
  return (
    <main className="flex min-h-[70vh] flex-col items-center justify-center px-4 text-center">
      <p className="text-sm font-semibold text-muted-foreground">
        ERROR 404
      </p>

      <h1 className="mt-3 text-3xl font-semibold tracking-tight">
        Page not found
      </h1>

      <p className="mt-3 text-sm text-muted-foreground">
        The page you are looking for does not exist or has been moved.
      </p>

      <Link
        href="/"
        className="mt-6 text-sm font-medium underline underline-offset-4"
      >
        Return to homepage
      </Link>
    </main>
  );
}
