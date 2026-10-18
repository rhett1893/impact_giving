
import Link from "next/link";

export default function OrganizationNotFound() {
  return (
    <main className="flex flex-1 flex-col items-center justify-center bg-background px-6 py-20 text-center text-foreground">
      <h1 className="text-3xl font-bold">
        Organization Not Found
      </h1>

      <p className="mt-4 max-w-md text-muted-foreground">
        This organization may not exist or may no longer
        be available in the public directory.
      </p>

      <Link
        href="/organizations"
        className="mt-8 rounded-md bg-primary px-6 py-3 text-sm font-semibold text-white transition hover:bg-primary-hover"
      >
        Browse Organizations
      </Link>
    </main>
  );
}
