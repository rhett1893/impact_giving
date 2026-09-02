"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/components/auth/AuthProvider";

export default function DashboardPage() {
    const { user, loading } = useAuth();
    const router = useRouter();

    useEffect(() => {
        if (!loading && user == null) {
            router.replace("/login");
        }
    }, [loading, user, router]);

    if (loading) {
        return (
            <main className="flex flex-1 items-center justify-center px-6">
                <p className="text-sm text-gray-600">
                    Loading dashboard...
                </p>
            </main>
        );
    }

    if (user == null) {
        return null;
    }

    return (
        <main className="flex-1 px-6 py-8">
            <div className="mx-auto max-w-7xl">
                <h1 className="text-3xl font-semibold">
                    Welcome to Impact Giving
                </h1>
                <p className="mt-2 text-grey-600">
                    Signed in as {user.email}
                </p>
            </div>
        </main>
    );
}