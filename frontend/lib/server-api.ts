import "server-only";

const API_BASE_URL = process.env.API_INTERNAL_URL ?? "http://localhost:8000";

export async function serverApiFetch(
    path: string,
    init?: RequestInit,
): Promise<Response> {
    return fetch(`${API_BASE_URL}${path}`, {
        ...init,
        cache: "no-store",
    });
}

import type { OrganizationResponse } from "./api";

export async function getApprovedOrganizations(): Promise<OrganizationResponse[]> {
    const response = await serverApiFetch("/organizations");
    if (!response.ok) {
        throw new Error("Unable to load organizations.");
    }
    return response.json();
}

export async function getApprovedOrganizationBySlug(
  slug: string,
): Promise<OrganizationResponse | null> {
  const response = await serverApiFetch(
    `/organizations/${encodeURIComponent(slug)}`,
  );

  if (response.status === 404) {
    return null;
  }

  if (!response.ok) {
    throw new Error("Unable to load organization.");
  }

  return response.json();
}