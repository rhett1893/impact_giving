"use client";

import { FormEvent, useState } from "react";
import { registerUser } from "@/lib/api";

export default function RegisterForm() {
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [error, setError] = useState<string | null>(null);
    const [success, setSuccess] = useState(false);
    const [submitting, setSubmitting] = useState(false);

    async function handleSubmit(event: FormEvent<HTMLFormElement>) {
        event.preventDefault();

        setError(null);
        setSuccess(false);
        setSubmitting(true);

        try {
            await registerUser({
                email,
                password,
            });

            setSuccess(true);
        } catch (error) {
            setError(
                error instanceof Error
                    ? error.message
                    : "Unable to create account.",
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
                    className="mt-2 w-full rounded-md border border-border bg-background px-3 py-2 text-foreground"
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
                    minLength={8}
                    autoComplete="new-password"
                    value={password}
                    onChange={(event) => setPassword(event.target.value)}
                    className="mt-2 w-full rounded-md border border-border bg-background px-3 py-2 text-foreground"
                />
            </div>

            {error && (
                <p className="text-sm text-red-600">
                    {error}
                </p>
            )}

            {success && (
                <p className="text-sm text-green-700">
                    Account created successfully.
                </p>
            )}

            <button
                type="submit"
                disabled={submitting}
                className="w-full rounded-md bg-primary px-4 py-2 font-medium text-white transition hover:bg-primary-hover disabled:opacity-50"
            >
                {submitting ? "Creating account..." : "Create account"}
            </button>
        </form>
    );
}