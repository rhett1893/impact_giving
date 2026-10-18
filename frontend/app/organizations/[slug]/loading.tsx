export default function OrganizationDetailLoading() {
  return (
    <main className="flex flex-1 flex-col bg-background px-6 py-12 text-foreground">
      <div className="mx-auto w-full max-w-4xl animate-pulse">
        <div className="h-4 w-40 rounded bg-surface-muted" />
        <div className="mt-10 h-10 w-3/4 rounded bg-surface-muted" />
        <div className="mt-5 h-5 w-1/2 rounded bg-surface-muted" />
        <div className="mt-12 h-48 rounded-lg bg-surface-muted" />
      </div>
    </main>
  );
}