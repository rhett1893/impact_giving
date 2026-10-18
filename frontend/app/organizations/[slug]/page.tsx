
import Link from "next/link";
import { notFound } from "next/navigation";
import { getApprovedOrganizationBySlug } from "@/lib/server-api";

type OrganizationDetailPageProps = {
  params: Promise<{ slug: string }>;
};

export default async function OrganizationDetailPage({
  params,
}: OrganizationDetailPageProps) {
  const { slug } = await params;
  const organization = await getApprovedOrganizationBySlug(slug);

  if (!organization) {
    notFound();
  }

  const location = [
    organization.city,
    organization.state,
    organization.country,
  ]
    .filter(Boolean)
    .join(", ");

  const organizationType = organization.organization_type
    .split("_")
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(" ");

  return (
    <main className="flex flex-1 flex-col bg-background px-6 py-12 text-foreground">
      <div className="mx-auto w-full max-w-4xl">
        <Link
          href="/organizations"
          className="text-sm font-medium text-primary hover:underline"
        >
          ← Back to organizations
        </Link>

        <header className="mt-8">
          <h1 className="text-3xl font-bold tracking-tight sm:text-4xl">
            {organization.name}
          </h1>

          {location && (
            <p className="mt-3 text-muted-foreground">
              {location}
            </p>
          )}

          <p className="mt-3 text-sm text-muted-foreground">
            {organizationType}
          </p>
        </header>

        {organization.tags.length > 0 && (
          <div className="mt-6 flex flex-wrap gap-2">
            {organization.tags.map((tag) => (
              <span
                key={tag.id}
                className="rounded-full border border-border bg-surface-muted px-3 py-1 text-xs"
              >
                {tag.name}
              </span>
            ))}
          </div>
        )}

        <div className="mt-10 space-y-8">
          {organization.mission && (
            <section className="rounded-lg border border-border bg-surface p-6">
              <h2 className="text-xl font-semibold">
                Our Mission
              </h2>
              <p className="mt-4 leading-7 text-muted-foreground">
                {organization.mission}
              </p>
            </section>
          )}

          {organization.description && (
            <section className="rounded-lg border border-border bg-surface p-6">
              <h2 className="text-xl font-semibold">
                About This Organization
              </h2>
              <p className="mt-4 leading-7 text-muted-foreground">
                {organization.description}
              </p>
            </section>
          )}

          {organization.website_url && (
            <section>
              <a
                href={organization.website_url}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex rounded-md bg-primary px-5 py-3 text-sm font-semibold text-white transition hover:bg-primary-hover"
              >
                Visit Organization Website ↗
              </a>
            </section>
          )}
        </div>
      </div>
    </main>
  );
}
