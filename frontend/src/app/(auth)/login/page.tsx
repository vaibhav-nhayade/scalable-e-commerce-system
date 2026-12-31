import Link from "next/link";

export default function LoginPage() {
  return (
    <section className="w-full max-w-md space-y-6">
      <div className="space-y-2">
        <h1 className="text-3xl font-semibold tracking-tight">
          Welcome back
        </h1>
        <p className="text-sm text-muted-foreground">
          Sign-in functionality will be implemented in the authentication phase.
        </p>
      </div>

      <div className="rounded-lg border border-border bg-card p-5 text-sm text-muted-foreground">
        Authentication is not yet enabled.
      </div>

      <p className="text-sm text-muted-foreground">
        New to Commerce-Forward?{" "}
        <Link
          href="/register"
          className="font-medium text-foreground underline underline-offset-4"
        >
          Create an account
        </Link>
      </p>
    </section>
  );
}
