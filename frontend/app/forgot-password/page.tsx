import Link from "next/link";

export default function ForgotPasswordPage() {
    return (
        <main className="flex min-h-screen items-center justify-center px-6">
            <div className="w-full max-w-md">
                <h1 className="text-3xl font-semibold">
                    Forgot your password?
                </h1>

                <p className="mt-4 text-sm text-gray-600">
                    Password recovery is not availible yet.
                    This feature will be added in a future update.
                </p>

                <Link
                    href="/login"
                    className="mt-6 inline-block text-sm underline"
                >
                    Return to login
                </Link>
            </div>
        </main>
    );
}