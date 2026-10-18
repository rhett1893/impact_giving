"use client";
import Link from "next/link";
import { useRouter } from "next/navigation";
import OrganizationForm from "@/components/organizations/OrganizationForm";
import {
    createAdminOrganization,
    type OrganizationCreateRequest,
} from "@/lib/api";

const initialValues: OrganizationCreateRequest = {
    name: "",
    description: "",
    mission: "",
    website_url: "",
    logo_url: "",
    city: "",
    state: "",
    country: "United States",
    organization_type: "nonprofit",
    tag_ids: [],
};

export default function NewOrganizationPage() {
    const router = useRouter();

    async function handleCreate(data: OrganizationCreateRequest) {
        await createAdminOrganization(data);
        router.push("/admin/organizations");
    }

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
            Create Organization
          </h1>

          <p className="mt-3 text-muted-foreground">
            Add a new organization to Impact Giving.
            New organizations start in pending status.
          </p>

          <OrganizationForm
            initialValues={initialValues}
            onSubmit={handleCreate}
            submitLabel="Create Organization"
          />
        </div>
      </main>
    );
}