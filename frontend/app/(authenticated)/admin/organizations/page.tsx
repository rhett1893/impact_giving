
"use client";

import { useEffect, useState } from "react";
import {
  changeAdminOrganizationStatus,
  getAdminOrganizations,
  type AdminOrganizationAction,
  type OrganizationResponse,
} from "@/lib/api";
import Link from "next/link";

export default function AdminOrganizationsPage() {
  const [organizations, setOrganizations] = useState<
    OrganizationResponse[]
  >([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [updatingId, setUpdatingId] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);

  const [updatingAction, setUpdatingAction] =
    useState<AdminOrganizationAction | null>(null);

  async function handleStatusChange(
    organizationId: string,
    action: AdminOrganizationAction,
  ) {
    setUpdatingId(organizationId);
    setUpdatingAction(action);
    setActionError(null);

    try {
      const updatedOrganization =
        await changeAdminOrganizationStatus(organizationId, action);

      setOrganizations((current) =>
        current.map((organization) =>
          organization.id === updatedOrganization.id
            ? updatedOrganization
            : organization,
        ),
      );
    } catch (err) {
      setActionError(
        err instanceof Error
          ? err.message
          : `Unable to ${action} organization.`,
      );
    } finally {
      setUpdatingId(null);
      setUpdatingAction(null);
    }
  }

  useEffect(() => {
    async function loadOrganizations() {
      try {
        const data = await getAdminOrganizations();
        setOrganizations(data);
      } catch (err) {
        setError(
          err instanceof Error
            ? err.message
            : "Unable to load organizations.",
        );
      } finally {
        setLoading(false);
      }
    }

    void loadOrganizations();
  }, []);

  const actionLabels: Record<AdminOrganizationAction, string> = {
    approve: "Approve",
    reject: "Reject",
    suspend: "Suspend",
  };

  const loadingLabels: Record<AdminOrganizationAction, string> = {
    approve: "Approving...",
    reject: "Rejecting...",
    suspend: "Suspending...",
  };
  
  return (
    <main className="flex-1 bg-background px-6 py-8 text-foreground">
      <div className="mx-auto max-w-6xl">

        <div className="flex flex-wrap items-center justify-between gap-4">
          <h1 className="text-3xl font-bold tracking-tight">
            Manage Organizations
          </h1>

          <Link
            href="/admin/organizations/new"
            className="rounded-md bg-primary px-5 py-2 text-sm font-semibold text-white transition hover:opacity-80"
          >
            + Create Organization
          </Link>
        </div>

        <p className="mt-3 text-muted-foreground">
          Review and manage organizations registered with Impact Giving.
        </p>

        {loading ? (
          <p className="mt-8 text-muted-foreground">
            Loading organizations...
          </p>
        ) : error ? (
          <p role="alert" className="mt-8 text-red-600">
            {error}
          </p>
        ) : organizations.length === 0 ? (
          <p className="mt-8 text-muted-foreground">
            No organizations have been created yet.
          </p>
        ) : (
          <div className="mt-8">
            {actionError && (
              <p role="alert" className="mb-4 text-sm text-red-600">
                {actionError}
              </p>
            )}

            <div className="overflow-x-auto rounded-lg border border-border bg-surface">
              <table className="w-full text-left text-sm">
                <thead className="border-b border-border bg-surface-muted">
                  <tr>
                    <th className="px-5 py-4 font-semibold">
                      Organization
                    </th>
                    <th className="px-5 py-4 font-semibold">
                      Location
                    </th>
                    <th className="px-5 py-4 font-semibold">
                      Type
                    </th>
                    <th className="px-5 py-4 font-semibold">
                      Status
                    </th>
                    <th className="px-5 py-4 font-semibold">
                      Actions
                    </th>
                  </tr>
                </thead>

                <tbody>
                  {organizations.map((organization) => (
                    <tr
                      key={organization.id}
                      className="border-b border-border last:border-b-0"
                    >
                      <td className="px-5 py-4 font-medium">
                        {organization.name}
                      </td>

                      <td className="px-5 py-4">
                        {[organization.city, organization.state]
                          .filter(Boolean)
                          .join(", ") || "—"}
                      </td>

                      <td className="px-5 py-4 capitalize">
                        {organization.organization_type.replaceAll(
                          "_",
                          " ",
                        )}
                      </td>

                      <td className="px-5 py-4">
                        <span className="rounded-full border border-border bg-surface-muted px-3 py-1 text-xs font-medium capitalize">
                          {organization.status}
                        </span>
                      </td>
                      <td className="px-5 py-4">
                        <div className="flex flex-wrap items-centergap-2">
                          {(
                            organization.status === "pending"
                              ? (["approve", "reject"] as const)
                              : organization.status === "approved"
                                ? (["suspend"] as const)
                                : organization.status === "suspended"
                                  ? (["approve"] as const)
                                  : []
                          ).map((action) => (
                            <button
                              key={action}
                              type="button"
                              onClick={() =>
                                void handleStatusChange(organization.id, action)
                              }
                              disabled={updatingId !== null}
                              className={
                                action === "approve"
                                  ? "rounded-md bg-primary px-4 py-2 text-xs font-semibold text-white transition hover:opacity-80 disabled:cursor-not-allowed disabled:opacity-50"
                                  : "rounded-md border border-border bg-surface px-4 py-2 text-xs font-semibold capitalize transition hover:bg-surface-muted disabled:cursor-not-allowed disabled:opacity-50"
                              }
                            >
                              {updatingId === organization.id &&
                                updatingAction === action
                                  ? loadingLabels[action]
                                  : actionLabels[action]}
                            </button>
                          ))}
                          <Link
                            href={`/admin/organizations/${organization.id}/edit`}
                            className="ml-auto rounded-md border border-border bg-surface px-4 py-2 text-xs font-semibold transition hover:bg-surface-muted"
                          >
                            Edit
                          </Link>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>
    </main>
  );
}
