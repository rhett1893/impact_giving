"use client";

import { use, useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";

import OrganizationForm from "@/components/organizations/OrganizationForm";
import { getAdminOrganization,
    updateAdminOrganization,
    type OrganizationCreateRequest,
    type OrganizationResponse,
    type OrganizationUpdateRequest,
 } from "@/lib/api";

 type EditOrganizationPageProps = {
    params: Promise<{ id: string }>;
 };

export default function EditOrganizationPage({ params }: EditOrganizationPageProps) {
    const { id } = use(params);
    const router = useRouter();

    const [organization, setOrganization] = useState<OrganizationResponse | null>(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);
    
    useEffect(() => {
        let cancelled = false;
        async function loadOrganization() {
            try {
                const data = await getAdminOrganization(id);
                if  (!cancelled) {
                    setOrganization(data);
                }
            } catch (err) {
                if (!cancelled) {
                    setError(
                        err instanceof Error 
                            ? err.message 
                            : "Unable to load organization.",
                    );
                }
            } finally {
                if (!cancelled) {
                    setLoading(false);
                }
            }
        }
        loadOrganization();
        return () => {
            cancelled = true;
        };
    }, [id]);

    async function handleUpdate(data: OrganizationCreateRequest) {
        if (!initialValues) {
            throw new Error("Organization data is unavailable.");
        }
        const changes: OrganizationUpdateRequest = {};

        const fields = [
            "name",
            "description",
            "mission",
            "website_url",
            "logo_url",
            "city",
            "state",
            "country",
            "organization_type",
        ] as const;

        for (const field of fields) {
            if (data[field] !== initialValues[field]) {
                Object.assign(changes, { [field]: data[field] });
            }
        }

        const originalTagIds = initialValues.tag_ids ?? [];
        const updatedTagIds = data.tag_ids ?? [];

        const tagsChanged =
            originalTagIds.length !== updatedTagIds.length ||
            originalTagIds.some((id) => !updatedTagIds.includes(id));

        if (tagsChanged) {
            changes.tag_ids = updatedTagIds;
        }
        
        if (Object.keys(changes).length === 0) {
            router.push("/admin/organizations");
            return;
        }

        await updateAdminOrganization(id, changes);
        router.push("/admin/organizations");
    }

    const initialValues: OrganizationCreateRequest | null = organization
        ? {
              name: organization.name,
              description: organization.description ?? "",
              mission: organization.mission ?? "",
              website_url: organization.website_url ?? "",
              logo_url: organization.logo_url ?? "",
              city: organization.city ?? "",
              state: organization.state ?? "",
              country: organization.country,
              organization_type: organization.organization_type,
              tag_ids: organization.tags.map((tag) => tag.id),
          }
        : null;

        return (
                <main className="bg-background px-6 py-8 text-foreground">
                    <div className="mx-auto max-w-3xl">
                        <Link
                        href="/admin/organizations"
                        className="text-sm text-primary hover:underline"
                        >
                        ← Back to organizations
                        </Link>

                        <h1 className="mt-6 text-3xl font-bold tracking-tight">
                        Edit Organization
                        </h1>

                        {loading ? (
                        <p className="mt-6 text-muted-foreground">
                            Loading organization...
                        </p>
                        ) : error ? (
                        <p role="alert" className="mt-6 text-red-600">
                            {error}
                        </p>
                        ) : initialValues ? (
                        <>
                            <p className="mt-3 text-muted-foreground">
                            Update details for {organization?.name}.
                            </p>

                            <OrganizationForm
                            initialValues={initialValues}
                            onSubmit={handleUpdate}
                            submitLabel="Save Changes"
                            />
                        </>
                        ) : (
                        <p className="mt-6">Organization not found.</p>
                        )}
                    </div>
                    </main>
        );
    }

