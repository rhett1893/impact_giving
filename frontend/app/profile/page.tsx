"use client";

import { FormEvent, useEffect, useState } from "react";
import { useRouter } from "next/navigation";

import { useAuth } from "@/components/auth/AuthProvider";
import { getProfile, ProfileResponse, updateProfile } from "@/lib/api";

export default function ProfilePage() {
    const { user, loading } = useAuth();
    const router = useRouter();
    const [ profile, setProfile ] = useState<ProfileResponse | null >(null);
    const [ profileLoading, setProfileLoading ] = useState(true);
    const [ error, setError ] = useState<string | null>(null);

    const [ saving, setSaving ] = useState(false);
    const [ message, setMessage ] = useState<string | null>(null);

    const [ firstName, setFirstName ] = useState("");
    const [ lastName, setLastName ] = useState("");
    const [ displayName, setDisplayName ] = useState("");
    const [ bio, setBio ] = useState("");
    const [ location, setLocation ] = useState("");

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
                setFirstName(profileData.first_name ?? "");
                setLastName(profileData.last_name ?? "");
                setDisplayName(profileData.display_name ?? "");
                setLocation(profileData.location ?? "");
                setBio(profileData.bio ?? "");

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

    async function handleSubmit(event: FormEvent<HTMLFormElement>) {
        event.preventDefault();

        setSaving(true);
        setError(null);
        setMessage(null);

        try {
            const updatedProfile = await updateProfile({
                first_name: firstName || null,
                last_name: lastName || null,
                display_name: displayName || null,
                bio: bio || null,
                location: location || null,

            });
            
            setProfile(updatedProfile);
            setMessage("Profile updated.");
            
        } catch (err) {
            setError (
                err instanceof Error ? err.message : "Unable to update profile.",
            );

        } finally {
            setSaving(false);
        }
    }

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

    if (error != null && profile == null) {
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

                <form 
                    onSubmit={handleSubmit}
                    className="mt-8 space-y-6"
                >
                    <div>
                        <label
                            htmlFor="firstName"
                            className="block text-sm font-medium"
                        >
                            First name 
                        </label>

                        <input 
                            id="firstName"
                            type="text"
                            value={firstName}
                            onChange={(event) => setFirstName(event.target.value)}
                            className="mt-2 w-full rounded-md border px-3 py-2"
                        />
                    </div>

                    <div>
                        <label
                            htmlFor="lastName"
                            className="block text-sm font-medium"
                        >
                            Last name 
                        </label>

                        <input 
                            id="lastName"
                            type="text"
                            value={lastName}
                            onChange={(event) => setLastName(event.target.value)}
                            className="mt-2 w-full rounded-md border px-3 py-2"
                        />
                    </div>

                    <div>
                        <label
                            htmlFor="displayName"
                            className="block text-sm font-medium"
                        >
                            Display name 
                        </label>

                        <input 
                            id="displayName"
                            type="text"
                            value={displayName}
                            onChange={(event) => setDisplayName(event.target.value)}
                            className="mt-2 w-full rounded-md border px-3 py-2"
                        />
                    </div>

                    <div>
                        <label
                            htmlFor="bio"
                            className="block text-sm font-medium"
                        >
                            Bio 
                        </label>

                        <textarea 
                            id="bio"
                            value={bio}
                            onChange={(event) => setBio(event.target.value)}
                            rows={5}
                            className="mt-2 w-full rounded-md border px-3 py-2"
                        />
                    </div>

                    <div>
                        <label
                            htmlFor="location"
                            className="block text-sm font-medium"
                        >
                            Location 
                        </label>

                        <input 
                            id="location"
                            type="text"
                            value={location}
                            onChange={(event) => setLocation(event.target.value)}
                            className="mt-2 w-full rounded-md border px-3 py-2"
                        />
                    </div>

                    {error != null && (
                        <p className="text-sm text-red-600">
                            {error}
                        </p>
                    )}

                    {message != null && (
                        <p className="text-sm text-green-700">
                            {message}
                        </p>
                    )}

                    <button 
                        type="submit"
                        disabled={saving}
                        className="rounded-md border px-4 py-2 disabled:opacity-50"
                    >
                        {saving ? "Saving..." : "Save profile"}
                    </button>
                </form>                 
            </div>
        </main>
    );
}

