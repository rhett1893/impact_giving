
"use client";

import type { ReactNode } from "react";
import { useAuth } from "@/components/auth/AuthProvider";

type RequireAdminProps = {
  children: ReactNode;
};

export default function RequireAdmin({
  children,
}: RequireAdminProps) {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <main className="flex-1 px-6 py-8">
        <p>Loading administrator access...</p>
      </main>
    );
  }

  if (user?.role !== "admin") {
    return (
      <main className="flex-1 px-6 py-8">
        <h1 className="text-2xl font-bold text-foreground">
          Access Denied
        </h1>

        <p className="mt-3 text-muted-foreground">
          You do not have permission to access this page.
        </p>
      </main>
    );
  }

  return children;
}
