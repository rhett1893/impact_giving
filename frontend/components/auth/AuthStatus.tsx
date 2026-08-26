"use client";

import { useAuth } from "@/components/auth/AuthProvider";

export default function AuthStatus() {
    const { user, loading } = useAuth();

    if (loading) {
        return <p>Checking authentication...</p>;
    }

    if (user == null){
        return <p>Not logged in.</p>;
    }

    return <p>Authenticated as {user.email}</p>;
}   