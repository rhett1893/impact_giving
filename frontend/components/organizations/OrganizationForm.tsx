
"use client";

import { useState, type FormEvent } from "react";

import {
  type OrganizationCreateRequest,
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

  function updateField<K extends keyof OrganizationCreateRequest>(
    field: K,
    value: OrganizationCreateRequest[K],
  ) {
    setForm((current) => ({
      ...current,
      [field]: value,
    }));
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
        disabled={saving}
        className="rounded-md bg-primary px-5 py-2 font-semibold text-white transition hover:opacity-80 disabled:cursor-not-allowed disabled:opacity-50"
      >
        {saving ? "Saving..." : submitLabel}
      </button>
    </form>
  );
}
