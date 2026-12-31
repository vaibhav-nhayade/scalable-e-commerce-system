import Link from "next/link";

export default function StoreHomePage() {
  return (
    <section className="mx-auto flex min-h-[65vh] max-w-7xl flex-col items-center justify-center px-4 py-20 text-center">
      <p className="mb-4 text-sm font-medium uppercase tracking-widest text-muted-foreground">
        Welcome to Commerce-Forward
      </p>

      <h1 className="max-w-3xl text-4xl font-semibold tracking-tight sm:text-5xl lg:text-6xl">
        Discover a smarter way to shop.
      </h1>

      <p className="mt-6 max-w-xl text-base leading-relaxed text-muted-foreground">
        An intelligent e-commerce platform built around product discovery,
        personalized recommendations and scalable technology.
      </p>

      <div className="mt-8 flex flex-wrap justify-center gap-3">
        <Link
          href="/login"
          className="inline-flex h-11 items-center justify-center rounded-md bg-primary px-6 text-sm font-medium text-primary-foreground transition-opacity hover:opacity-90"
        >
          Get started
        </Link>

        <Link
          href="/admin/dashboard"
          className="inline-flex h-11 items-center justify-center rounded-md border border-border px-6 text-sm font-medium transition-colors hover:bg-accent"
        >
          Admin dashboard
        </Link>
      </div>

      <p className="mt-12 max-w-lg text-xs text-muted-foreground">
        Educational demonstration only. No real purchases or payments are
        processed.
      </p>
    </section>
  );
}
