"use client";

import type { ReactNode } from "react";
import { useAuth } from "@/components/auth/AuthProvider";
import { useRouter } from "next/navigation";
import { useEffect } from "react";

type RequireAuthProps = {
    children: ReactNode;
};

export default function RequireAuth({ children }: RequireAuthProps) {
    const { user, loading } = useAuth();
    const router = useRouter();

    useEffect(() => {
        if (!loading && user == null) {
            router.replace("/login");
        }
    }, [loading, user, router]);

    if (loading) {
        return (
            <main className="flex-1 px-6 py-8">
                <p>Loading...</p>
            </main>
        );
    }

    if (user == null) {
        return null;
    }
    
    return children;
}
        