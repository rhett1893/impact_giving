import {
  getApprovedOrganizations,
  serverApiFetch,
} from "@/lib/server-api";

import type {
  OrganizationDirectoryFilters as DirectoryFilters,
  OrganizationTag,
  OrganizationType,
} from "@/lib/api";

import OrganizationCard from "@/components/organizations/OrganizationCard";
import OrganizationDirectoryFilters from "@/components/organizations/OrganizationDirectoryFilters";

type SearchParams = {
  search?: string;
  city?: string;
  state?: string;
  organization_type?: string;
  tag?: string;
};

type Props = {
  searchParams: Promise<SearchParams>;
};

export default async function OrganizationsPage({
  searchParams,
}: Props) {
  const params = await searchParams;

  const filters: DirectoryFilters = {
    search: params.search,
    city: params.city,
    state: params.state,
    organization_type:
      params.organization_type as OrganizationType | undefined,
    tag: params.tag,
  };

  const [organizations, tagsResponse] = await Promise.all([
    getApprovedOrganizations(filters),
    serverApiFetch("/tags"),
  ]);

  if (!tagsResponse.ok) {
    throw new Error("Unable to load organization tags.");
  }

  const tags: OrganizationTag[] = await tagsResponse.json();

  const hasFilters = Object.values(filters).some(
    (value) => value?.trim(),
  );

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

        <OrganizationDirectoryFilters tags={tags} />

        <p className="mt-8 text-sm text-muted-foreground">
          {organizations.length}{" "}
          {organizations.length === 1
            ? "organization"
            : "organizations"}{" "}
          found
        </p>

        {organizations.length === 0 ? (
          <div className="mt-5 rounded-lg border border-border bg-surface p-8 text-center">
            <h2 className="text-lg font-semibold">
              {hasFilters
                ? "No matching organizations"
                : "No organizations available yet"}
            </h2>

            <p className="mt-2 text-sm text-muted-foreground">
              {hasFilters
                ? "Try changing or clearing your search filters."
                : "Approved organizations will appear here as they become available."}
            </p>
          </div>
        ) : (
          <div className="mt-5 grid w-full grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
            {organizations.map((organization) => (
              <OrganizationCard
                key={organization.id}
                organization={organization}
              />
            ))}
          </div>
        )}
      </div>
    </main>
  );
}