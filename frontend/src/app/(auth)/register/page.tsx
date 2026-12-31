import Link from "next/link";

export default function RegisterPage() {
  return (
    <section className="w-full max-w-md space-y-6">
      <div className="space-y-2">
        <h1 className="text-3xl font-semibold tracking-tight">
          Create an account
        </h1>
        <p className="text-sm text-muted-foreground">
          Registration functionality will be implemented in the authentication phase.
        </p>
      </div>

      <div className="rounded-lg border border-border bg-card p-5 text-sm text-muted-foreground">
        Account registration is not yet enabled.
      </div>

      <p className="text-sm text-muted-foreground">
        Already registered?{" "}
        <Link
          href="/login"
          className="font-medium text-foreground underline underline-offset-4"
        >
          Sign in
        </Link>
      </p>
    </section>
  );
}
