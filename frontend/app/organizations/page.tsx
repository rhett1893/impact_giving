import { getApprovedOrganizations } from "@/lib/server-api";

export default async function OrganizationsPage() {
  const organizations = await getApprovedOrganizations();

  return (
    <main className="flex flex-1 flex-col bg-background px-6 py-12 text-foreground">
      <div className="mx-auto w-full max-w-6xl">
        <h1 className="text-3xl font-bold tracking-tight">
          Discover Organizations
        </h1>

        <p className="mt-3 text-muted-foreground">
          Explore charitable organizations making a difference
          in their communities.
        </p>

        {organizations.length === 0 ? (
          <div className="mt-10 rounded-lg border border-border bg-surface p-8 text-center">
            <h2 className="text-lg font-semibold">
              No organizations available yet
            </h2>

            <p className="mt-2 text-sm text-muted-foreground">
              Approved organizations will appear here as they
              become available.
            </p>
          </div>
        ) : (
          <div className="mt-10 grid gap-6 md:grid-cols-2 lg:grid-cols-3">
            {organizations.map((organization) => (
              <article
                key={organization.id}
                className="rounded-lg border border-border bg-surface p-6"
              >
                <h2 className="text-xl font-semibold">
                  {organization.name}
                </h2>

                <p className="mt-2 text-sm text-muted-foreground">
                  {[organization.city, organization.state]
                    .filter(Boolean)
                    .join(", ")}
                </p>

                <p className="mt-4 text-sm leading-6">
                  {organization.description ??
                    "No description available."}
                </p>
              </article>
            ))}
          </div>
        )}
      </div>
    </main>
  );
}