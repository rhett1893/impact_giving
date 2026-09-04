"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";

import { useAuth } from "@/components/auth/AuthProvider";
import { getProfile, ProfileResponse } from "@/lib/api";

export default function ProfilePage() {
    const { user, loading } = useAuth();
    const router = useRouter();
    const [ profile, setProfile ] = useState<ProfileResponse | null >(null);
    const [ profileLoading, setProfileLoading ] = useState(true);
    const [ error, setError ] = useState<string | null>(null);

    useEffect(() => {
        if (loading) {
            return;
        }
        
        if (user == null) {
            router.replace("/login");
            return;
        }

        async function loadProfile() {
            try {
                setError(null);
                const profileData = await getProfile();
                setProfile(profileData);
            } catch (err) {
                setError(
                    err instanceof Error ? err.message : "Unable to load profile."
                );
            } finally {
                setProfileLoading(false);
            }
        }

        void loadProfile();
    }, [loading, user, router]);

    if (loading || profileLoading) {
        return (
            <main className="flex-1 px-6 py-8">
                <div className="mx-auto max-w-4xl">
                    <p>Loading profile...</p>
                </div>
            </main>
        );
    }

    if (user == null) {
        return null;
    }

    if (error != null) {
        return (
            <main className="flex-1 px-6 py-8">
                <div className="mx-auto max-w-4xl">
                    <p>{error}</p>
                </div>
            </main>

        );
    }

    if (profile == null) {
        return null;
    }

    return (
        <main className="flex-1 px-6 py-8">
            <div className="mx-auto max-w-4xl">
                <h1 className="text-3xl font-semibold">
                    Your Profile
                </h1>
                <div className="mt-8 space-y-4">
                    <p>
                        <strong>First name:</strong>{" "}
                        {profile.first_name ?? "Not provided"}
                    </p>
                    <p>
                        <strong>Last name:</strong>{" "}
                        {profile.last_name ?? "Not provided"}
                    </p>
                    <p>
                        <strong>Display name:</strong>{" "}
                        {profile.display_name ?? "Not provided"}
                    </p>
                    <p>
                        <strong>Bio:</strong>{" "}
                        {profile.bio ?? "Not provided"}
                    </p>
                    <p>
                        <strong>Location:</strong>{" "}
                        {profile.location ?? "Not provided"}
                    </p>
                </div>
            </div>
        </main>
    );
}