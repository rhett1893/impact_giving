"use client";

import { FormEvent, useState } from "react";
import { loginUser } from "@/lib/api";
import { useAuth } from "@/components/auth/AuthProvider";
import Link from "next/link";

export default function LoginForm() {
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [error, setError] = useState<string | null>(null);
    const [message, setMessage] = useState<string | null>(null);
    const [submitting, setSubmitting] = useState(false);
    const { refreshUser } = useAuth();

    async function handleSubmit(event: FormEvent<HTMLFormElement>) {
        event.preventDefault();

        setError(null);
        setMessage(null);
        setSubmitting(true);

        try {
            // // Version 1 - no cookies
            // const tokenResponse = await loginUser({
            //     email,
            //     password,
            // });

            // const user = await getCurrentUser(
            //     tokenResponse.access_token,
            // );

            // // Version 2 - with cookies but not handled in frontend
            // await loginUser({
            //     email,
            //     password,
            // });

            // const user = await getCurrentUser();

            // setMessage(`Logged in as ${user.email}`);

            // // Version 3 - with cookies and supported by frontend
            const user = await loginUser({
                email,
                password,
            });

            await refreshUser();

            setMessage(`Logged in as ${user.email}`);

        } catch (error) {
            setError(
                error instanceof Error
                    ? error.message
                    : "Unable to log in.",
            );
        } finally {
            setSubmitting(false);
        }
    }

    return (
        <form
            onSubmit={handleSubmit}
            className="w-full max-w-md space-y-6"
        >
            <div>
                <label
                    htmlFor="email"
                    className="block text-sm font-medium"
                >
                    Email
                </label>

                <input
                    id="email"
                    type="email"
                    required
                    autoComplete="email"
                    value={email}
                    onChange={(event) => setEmail(event.target.value)}
                    className="mt-2 w-full rounded-md border px-3 py-2"
                />
            </div>

            <div>
                <label
                    htmlFor="password"
                    className="block text-sm font-medium"
                >
                    Password
                </label>

                <input
                    id="password"
                    type="password"
                    required
                    autoComplete="current-password"
                    value={password}
                    onChange={(event) => setPassword(event.target.value)}
                    className="mt-2 w-full rounded-md border px-3 py-2"
                />

                <div className="mt-2 text-right">
                    <Link 
                        href="/forgot-password"
                        className="text-sm underline"
                    >
                        Forgot password?
                    </Link>
                </div>
            </div>

            {error && (
                <p className="text-sm text-red-600">
                    {error}
                </p>
            )}

            {message && (
                <p className="text-sm text-green-700">
                    {message}
                </p>
            )}

            <button
                type="submit"
                disabled={submitting}
                className="w-full rounded-md bg-black px-4 py-2 text-white disabled:opacity-50"
            >
                {submitting ? "Logging in..." : "Log in"}
            </button>

        </form>
    );
}