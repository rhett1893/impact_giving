"use client";

import { useRouter, useSearchParams } from "next/navigation";
import { useState } from "react";

import type {
  OrganizationDirectoryFilters as DirectoryFilters,
  OrganizationTag,
  OrganizationType,
} from "@/lib/api";

type Props = {
  tags: OrganizationTag[];
};

const organizationTypes: {
  value: OrganizationType;
  label: string;
}[] = [
  { value: "nonprofit", label: "Nonprofit" },
  { value: "foundation", label: "Foundation" },
  {
    value: "community_organization",
    label: "Community Organization",
  },
  {
    value: "religious_organization",
    label: "Religious Organization",
  },
  {
    value: "government_program",
    label: "Government Program",
  },
  { value: "other", label: "Other" },
];

export default function OrganizationDirectoryFilters({
  tags,
}: Props) {
  const router = useRouter();
  const searchParams = useSearchParams();

  const [filters, setFilters] = useState<DirectoryFilters>({
    search: searchParams.get("search") ?? "",
    city: searchParams.get("city") ?? "",
    state: searchParams.get("state") ?? "",
    organization_type:
      (searchParams.get("organization_type") as OrganizationType) ||
      undefined,
    tag: searchParams.get("tag") ?? "",
  });

  function updateFilter(
    key: keyof DirectoryFilters,
    value: string,
  ) {
    setFilters((current) => ({
      ...current,
      [key]: value,
    }));
  }

  function applyFilters(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();

    const params = new URLSearchParams();

    for (const [key, value] of Object.entries(filters)) {
      if (value?.trim()) {
        params.set(key, value.trim());
      }
    }

    const query = params.toString();

    router.push(query ? `/organizations?${query}` : "/organizations");
  }

  function clearFilters() {
    setFilters({
      search: "",
      city: "",
      state: "",
      organization_type: undefined,
      tag: "",
    });

    router.push("/organizations");
  }

  const inputClass =
    "w-full rounded-lg border border-border bg-background px-3 py-2 text-foreground";

  return (
    <form
      onSubmit={applyFilters}
      className="mt-8 rounded-xl border border-border bg-surface p-5"
    >
      <div>
        <label
          htmlFor="organization-search"
          className="mb-2 block text-sm font-medium"
        >
          Search organizations
        </label>

        <input
          id="organization-search"
          type="search"
          maxLength={100}
          value={filters.search ?? ""}
          onChange={(event) =>
            updateFilter("search", event.target.value)
          }
          placeholder="Search by name, mission, or description"
          className={inputClass}
        />
      </div>

      <div className="mt-4 grid gap-4 md:grid-cols-2">
        <div>
          <label
            htmlFor="organization-city"
            className="mb-2 block text-sm font-medium"
          >
            City
          </label>

          <input
            id="organization-city"
            value={filters.city ?? ""}
            maxLength={100}
            onChange={(event) =>
              updateFilter("city", event.target.value)
            }
            placeholder="e.g. Denver"
            className={inputClass}
          />
        </div>

        <div>
          <label
            htmlFor="organization-state"
            className="mb-2 block text-sm font-medium"
          >
            State
          </label>

          <input
            id="organization-state"
            value={filters.state ?? ""}
            maxLength={100}
            onChange={(event) =>
              updateFilter("state", event.target.value)
            }
            placeholder="e.g. Colorado"
            className={inputClass}
          />
        </div>

        <div>
          <label
            htmlFor="organization-type"
            className="mb-2 block text-sm font-medium"
          >
            Organization type
          </label>

          <select
            id="organization-type"
            value={filters.organization_type ?? ""}
            onChange={(event) =>
              updateFilter(
                "organization_type",
                event.target.value,
              )
            }
            className={inputClass}
          >
            <option value="">All types</option>

            {organizationTypes.map((type) => (
              <option key={type.value} value={type.value}>
                {type.label}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label
            htmlFor="organization-tag"
            className="mb-2 block text-sm font-medium"
          >
            Cause
          </label>

          <select
            id="organization-tag"
            value={filters.tag ?? ""}
            onChange={(event) =>
              updateFilter("tag", event.target.value)
            }
            className={inputClass}
          >
            <option value="">All causes</option>

            {tags.map((tag) => (
              <option key={tag.id} value={tag.slug}>
                {tag.name}
              </option>
            ))}
          </select>
        </div>
      </div>

      <div className="mt-5 flex justify-end gap-3">
        <button
          type="button"
          onClick={clearFilters}
          className="rounded-lg border border-border px-4 py-2 text-sm font-medium hover:bg-background"
        >
          Clear filters
        </button>

        <button
          type="submit"
          className="rounded-lg bg-blue-600 px-5 py-2 text-sm font-medium text-white hover:bg-blue-700"
        >
          Search
        </button>
      </div>
    </form>
  );
}