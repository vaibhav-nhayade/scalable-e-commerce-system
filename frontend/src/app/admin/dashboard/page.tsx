export default function AdminDashboardPage() {
  return (
    <section className="space-y-4">
      <div>
        <p className="text-sm text-muted-foreground">
          Administration
        </p>

        <h1 className="mt-1 text-3xl font-semibold tracking-tight">
          Dashboard
        </h1>
      </div>

      <div className="rounded-xl border border-border bg-card p-6">
        <h2 className="font-medium">
          Admin dashboard foundation
        </h2>

        <p className="mt-2 text-sm leading-relaxed text-muted-foreground">
          Analytics, inventory, orders and customer management will be
          implemented in the admin dashboard phase.
        </p>
      </div>
    </section>
  );
}
