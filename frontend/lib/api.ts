const API_BASE_URL =
    process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export type UserResponse = {
    id: string;
    email: string;
    role: "user" | "admin";
    status: "active" | "suspended" | "deactivated";
};

export type RegisterRequest = {
    email: string;
    password: string;
};

export type LoginRequest = {
    email: string;
    password: string;
};

export type TokenResponse = {
    access_token: string;
    token_type: "bearer";
};

export type ProfileResponse = {
    user_id: string;
    first_name: string | null;
    last_name: string | null;
    display_name: string | null;
    bio: string | null;
    location: string | null;
};

export type ProfileUpdateRequest = {
    first_name?: string | null;
    last_name?: string | null;
    display_name?: string | null;
    bio?: string | null;
    location?: string | null;
};

export type DashboardResponse = {
    email: string;
    display_name: string | null;
    donation_total: number;
    impact_score: number;
    recent_activity: string[];
    upcoming_events: string[];
    favorite_charities: string[];
};

export type OrganizationStatus =
  | "pending"
  | "approved"
  | "rejected"
  | "suspended";

export type OrganizationType =
  | "nonprofit"
  | "foundation"
  | "community_organization"
  | "religious_organization"
  | "government_program"
  | "other";

export type OrganizationTag = {
  id: string;
  name: string;
  slug: string;
};

export type OrganizationResponse = {
  id: string;
  name: string;
  slug: string;
  description: string | null;
  mission: string | null;
  website_url: string | null;
  logo_url: string | null;
  city: string | null;
  state: string | null;
  country: string;
  organization_type: OrganizationType;
  status: OrganizationStatus;
  tags: OrganizationTag[];
  approved_at: string | null;
  approved_by_user_id: string | null;
  created_at: string;
  updated_at: string;
};

export type AdminOrganizationAction = 
    | "approve"
    | "reject"
    | "suspend";

export type OrganizationCreateRequest = {
    name: string;
    description?: string | null;
    mission?: string | null;
    website_url?: string | null;
    logo_url?: string | null;
    city?: string | null;
    state?: string | null;
    country?: string;
    organization_type?: OrganizationType;
    tag_ids?: string[];
};

export type OrganizationUpdateRequest = 
    Partial<OrganizationCreateRequest>;

export type OrganizationDirectoryFilters = {
  search?: string;
  city?: string;
  state?: string;
  organization_type?: OrganizationType;
  tag?: string;
};

export async function registerUser(
    data: RegisterRequest,
): Promise<UserResponse> {
    const response = await fetch(`${API_BASE_URL}/auth/register`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify(data)
    });

    if (!response.ok) {
        const body = await response.json().catch(() => null);
        throw new Error(
            body?.detail ?? "Unable to create account.",
        );
    }
    
    return response.json();
}


export async function loginUser(
    data: LoginRequest,
): Promise<UserResponse> {
    const response = await fetch(`${API_BASE_URL}/auth/login`, {
        method: "POST",
        headers: {
            "Content-Type" : "application/json",
        },
        credentials: "include",
        body: JSON.stringify(data),
    });

    if (!response.ok) {
        const body = await response.json().catch(() => null);

        throw new Error(
            body?.detail ?? "Unable to log in.",
        );
    }

    return response.json();
}


export async function getCurrentUser(): Promise<UserResponse> {
    const response = await fetch(`${API_BASE_URL}/auth/me`, {
        credentials: "include",
    });

    if (!response.ok) {
        const body = await response.json().catch(() => null);

        throw new Error(
            body?.detail ?? "Unable to load current user.",
        );
    }

    return response.json();
}


export async function logoutUser(): Promise<void>{
    const response = await fetch(`${API_BASE_URL}/auth/logout`, {
        method : "POST",
        credentials : "include",
    });

    if (!response.ok){
        throw new Error("Unable to log out.");
    }
}


export async function getProfile(): Promise<ProfileResponse> {
    const response = await fetch(`${API_BASE_URL}/profile`, {
        credentials: "include",
    });
    if (!response.ok) {
        const body = await response.json().catch(() => null);

        throw new Error(
            body?.detail ?? "Unable to load profile.",
        );
    }

    return response.json();
}

export async function updateProfile(
    data: ProfileUpdateRequest,
): Promise<ProfileResponse> {
    const response = await fetch(`${API_BASE_URL}/profile`, {
        method: "PATCH",
        headers: {
            "Content-Type": "application/json",
        },
        credentials: "include",
        body: JSON.stringify(data),
    });

    if (!response.ok) {
        const body = await response.json().catch(() => null);

        throw new Error(
            body?.detail ?? "Unable to update profile.",
        );
    }

    return response.json();
}

export async function getDashboard(): Promise<DashboardResponse> {
    const response = await fetch(`${API_BASE_URL}/dashboard`, {
        credentials: "include",
    });

    if (!response.ok) {
        const body = await response.json().catch(() => null);
        
        throw new Error(
            body?.detail ?? "Unable to load dashboard.",
        );
    }

    return response.json();
}

export async function getAdminOrganizations(): Promise<
  OrganizationResponse[]
> {
  const response = await fetch(
    `${API_BASE_URL}/admin/organizations`,
    {
      credentials: "include",
      cache: "no-store",
    },
  );

  if (!response.ok) {
    throw new Error("Unable to load admin organizations.");
  }

  return response.json();
}

export async function changeAdminOrganizationStatus(
  organizationId: string,
  action: AdminOrganizationAction,
): Promise<OrganizationResponse> {
  const response = await fetch(
    `${API_BASE_URL}/admin/organizations/${organizationId}/${action}`,
    {
      method: "POST",
      credentials: "include",
    },
  );

  if (!response.ok) {
    const body = await response.json().catch(() => null);

    throw new Error(
        typeof body?.detail === "string"
            ? body.detail
            : `Unable to ${action} organization.`,
    );
  }

  return response.json();
}

export async function createAdminOrganization(
    data: OrganizationCreateRequest,
): Promise<OrganizationResponse> {
    const response = await fetch(`${API_BASE_URL}/admin/organizations`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        credentials: "include",
        body: JSON.stringify(data),
    });

    if (!response.ok) {
        const body = await response.json().catch(() => null);

        throw new Error(
            typeof body?.detail === "string"
                ? body.detail
                : "Unable to create organization.",
        );
    }

    return response.json();
}

export async function updateAdminOrganization(
    organizationId: string,
    data: OrganizationUpdateRequest,
): Promise<OrganizationResponse> {
    const response = await fetch(`${API_BASE_URL}/admin/organizations/${organizationId}`, {
        method: "PATCH",
        headers: {
            "Content-Type": "application/json",
        },
        credentials: "include",
        body: JSON.stringify(data),
    });

    if (!response.ok) {
        const body = await response.json().catch(() => null);

        throw new Error(
            typeof body?.detail === "string"
                ? body.detail
                : "Unable to update organization.",
        );
    }

    return response.json();
}

export async function getAdminOrganization(
  organizationId: string,
): Promise<OrganizationResponse> {
  const response = await fetch(
    `${API_BASE_URL}/admin/organizations/${organizationId}`,
    {
      credentials: "include",
      cache: "no-store",
    },
  );

  if (!response.ok) {
    throw new Error("Unable to load organization.");
  }

  return response.json();
}

export async function getOrganizationTags(): Promise<OrganizationTag[]> {
  const response = await fetch(`${API_BASE_URL}/tags`, {
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error("Unable to load organization tags.");
  }

  return response.json();
}

export async function getOrganizations(
  filters: OrganizationDirectoryFilters = {},
): Promise<OrganizationResponse[]> {
  const params = new URLSearchParams();

  for (const [key, value] of Object.entries(filters)) {
    if (value?.trim()) {
      params.set(key, value.trim());
    }
  }

  const queryString = params.toString();

  const url = queryString
    ? `${API_BASE_URL}/organizations?${queryString}`
    : `${API_BASE_URL}/organizations`;

  const response = await fetch(url, {
    cache: "no-store",
  });

  if (!response.ok) {
    const body = await response.json().catch(() => null);

    throw new Error(
      typeof body?.detail === "string"
        ? body.detail
        : "Unable to load organizations.",
    );
  }

  return response.json();
}