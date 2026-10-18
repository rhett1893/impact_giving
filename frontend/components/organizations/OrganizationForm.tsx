
"use client";

import { useEffect, useState, type FormEvent } from "react";

import {
  getOrganizationTags,
  type OrganizationCreateRequest,
  type OrganizationTag,
  type OrganizationType,
} from "@/lib/api";

type OrganizationFormProps = {
  initialValues: OrganizationCreateRequest;
  onSubmit: (data: OrganizationCreateRequest) => Promise<void>;
  submitLabel: string;
};

const organizationTypes: {
  value: OrganizationType;
  label: string;
}[] = [
  { value: "nonprofit", label: "Nonprofit" },
  { value: "foundation", label: "Foundation" },
  { value: "community_organization", label: "Community Organization" },
  { value: "religious_organization", label: "Religious Organization" },
  { value: "government_program", label: "Government Program" },
  { value: "other", label: "Other" },
];

export default function OrganizationForm({
  initialValues,
  onSubmit,
  submitLabel,
}: OrganizationFormProps) {
  const [form, setForm] =
    useState<OrganizationCreateRequest>(initialValues);

  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [availableTags, setAvailableTags] = useState<OrganizationTag[]>([]);
  const [tagsLoading, setTagsLoading] = useState(true);
  const [tagsError, setTagsError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;

    async function loadTags() {
      try {
        const tags = await getOrganizationTags();

        if (!cancelled) {
          setAvailableTags(tags);
        }
      } catch (err) {
        if (!cancelled) {
          setTagsError(
            err instanceof Error
              ? err.message
              : "Unable to load organization tags.",
          );
        }
      } finally {
        if (!cancelled) {
          setTagsLoading(false);
        }
      }
    }

    void loadTags();

    return () => {
      cancelled = true;
    };
  }, []);

  function updateField<K extends keyof OrganizationCreateRequest>(
    field: K,
    value: OrganizationCreateRequest[K],
  ) {
    setForm((current) => ({
      ...current,
      [field]: value,
    }));
  }

  function toggleTag(tagId: string) {
    setForm((current) => {
      const selectedTags = current.tag_ids ?? [];

      const updatedTags = selectedTags.includes(tagId)
        ? selectedTags.filter((id) => id !== tagId)
        : [...selectedTags, tagId];

      return {
        ...current,
        tag_ids: updatedTags,
      };
    });
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (saving) return;

    setSaving(true);
    setError(null);

    try {
      await onSubmit({
        ...form,
        name: form.name.trim(),
      });
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to save organization.",
      );
    } finally {
      setSaving(false);
    }
  }

  const inputClassName =
    "w-full rounded-md border border-border bg-background px-3 py-2";

  return (
    <form
      onSubmit={(event) => void handleSubmit(event)}
      className="mt-8 space-y-6 rounded-lg border border-border bg-surface p-6"
    >
      <div>
        <label htmlFor="name" className="mb-2 block text-sm font-medium">
          Organization Name *
        </label>
        <input
          id="name"
          required
          value={form.name}
          onChange={(event) => updateField("name", event.target.value)}
          className={inputClassName}
        />
      </div>

      <div>
        <label
          htmlFor="organization_type"
          className="mb-2 block text-sm font-medium"
        >
          Organization Type
        </label>
        <select
          id="organization_type"
          value={form.organization_type}
          onChange={(event) =>
            updateField(
              "organization_type",
              event.target.value as OrganizationType,
            )
          }
          className={inputClassName}
        >
          {organizationTypes.map((type) => (
            <option key={type.value} value={type.value}>
              {type.label}
            </option>
          ))}
        </select>
      </div>

      <fieldset className="space-y-3">
        <legend className="text-sm font-medium">
          Organization Causes
        </legend>

        <p className="text-sm text-muted-foreground">
          Select the causes this organization supports.
        </p>

        {tagsLoading ? (
          <p className="text-sm text-muted-foreground">
            Loading causes...
          </p>
        ) : tagsError ? (
          <p role="alert" className="text-sm text-red-600">
            {tagsError}
          </p>
        ) : availableTags.length === 0 ? (
          <p className="text-sm text-muted-foreground">
            No cause tags are available.
          </p>
        ) : (
          <div className="grid gap-3 sm:grid-cols-2">
            {availableTags.map((tag) => (
              <label
                key={tag.id}
                className="flex cursor-pointer items-center gap-3 rounded-md border border-border p-3 hover:bg-surface-muted"
              >
                <input
                  type="checkbox"
                  checked={(form.tag_ids ?? []).includes(tag.id)}
                  onChange={() => toggleTag(tag.id)}
                  className="h-4 w-4 accent-primary"
                />

                <span className="text-sm">{tag.name}</span>
              </label>
            ))}
          </div>
        )}
      </fieldset>

      {(["mission", "description"] as const).map((field) => (
        <div key={field}>
          <label
            htmlFor={field}
            className="mb-2 block text-sm font-medium capitalize"
          >
            {field}
          </label>
          <textarea
            id={field}
            rows={field === "mission" ? 3 : 4}
            value={form[field] ?? ""}
            onChange={(event) => updateField(field, event.target.value)}
            className={inputClassName}
          />
        </div>
      ))}

      <div className="grid gap-4 sm:grid-cols-2">
        {(["city", "state"] as const).map((field) => (
          <div key={field}>
            <label
              htmlFor={field}
              className="mb-2 block text-sm font-medium capitalize"
            >
              {field}
            </label>
            <input
              id={field}
              value={form[field] ?? ""}
              onChange={(event) => updateField(field, event.target.value)}
              className={inputClassName}
            />
          </div>
        ))}
      </div>

      <div>
        <label htmlFor="country" className="mb-2 block text-sm font-medium">
          Country
        </label>
        <input
          id="country"
          required
          value={form.country ?? ""}
          onChange={(event) => updateField("country", event.target.value)}
          className={inputClassName}
        />
      </div>

      {(["website_url", "logo_url"] as const).map((field) => (
        <div key={field}>
          <label
            htmlFor={field}
            className="mb-2 block text-sm font-medium"
          >
            {field === "website_url" ? "Website URL" : "Logo URL"}
          </label>
          <input
            id={field}
            type="url"
            value={form[field] ?? ""}
            onChange={(event) => {
              event.currentTarget.setCustomValidity("");
              updateField(field, event.currentTarget.value);
            }}
            onInvalid={(event) => {
              event.currentTarget.setCustomValidity(
                "Please enter a complete URL starting with https:// (for example, https://example.org).",
              );
            }}
            className={inputClassName}
          />
        </div>
      ))}

      {error && (
        <p role="alert" className="text-sm text-red-600">
          {error}
        </p>
      )}

      <button
        type="submit"
        disabled={saving || tagsLoading || tagsError !== null}
        className="rounded-md bg-primary px-5 py-2 font-semibold text-white transition hover:opacity-80 disabled:cursor-not-allowed disabled:opacity-50"
      >
        {saving ? "Saving..." : submitLabel}
      </button>
    </form>
  );
}
