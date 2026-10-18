import Link from "next/link";
import type { OrganizationResponse } from "@/lib/api";

type OrganizationCardProps = {
  organization: OrganizationResponse;
};

export default function OrganizationCard({
  organization,
}: OrganizationCardProps) {
  const location = [
    organization.city,
    organization.state,
  ]
    .filter(Boolean)
    .join(", ");

  return (
    <article className="flex h-full min-w-0 flex-col rounded-lg border border-border bg-surface p-6">
      <h2 className="text-xl font-semibold">
        <Link
          href={`/organizations/${organization.slug}`}
          className="transition hover:text-primary"
        >
          {organization.name}
        </Link>
      </h2>

      {location && (
        <p className="mt-2 text-sm text-muted-foreground">
          {location}
        </p>
      )}

      <p className="mt-4 flex-1 text-sm leading-6">
        {organization.description ??
          "No description available."}
      </p>

      {organization.tags.length > 0 && (
        <div className="mt-5 flex flex-wrap gap-2">
          {organization.tags.map((tag) => (
            <span
              key={tag.id}
              className="rounded-full border border-border bg-surface-muted px-3 py-1 text-xs text-muted-foreground"
            >
              {tag.name}
            </span>
          ))}
        </div>
      )}

      <Link
        href={`/organizations/${organization.slug}`}
        className="mt-6 text-sm font-semibold text-primary hover:underline"
      >
        View organization →
      </Link>
    </article>
  );
}