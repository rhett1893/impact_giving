import LoginForm from "@/components/auth/LoginForm";
import Link from "next/link";

export default function LoginPage() {
    return (
        <main className="flex min-h-screen items-center justify-center px-6 py-12 bg-background">
            <div className="w-full max-w-md rounded-xl border border-border bg-surface p-8 shadow-sm">
                <h1 className="text-3xl font-semibold text-foreground">
                    Log in to Impact Giving
                </h1>

                <p className="mt-2 text-sm text-muted-foreground">
                    Access your account and impact dashboard.
                </p>

                <div className="mt-8">
                </div>

                <div className="mt-8">
                    <LoginForm />
                </div>

                <div className="mt-6 border-t border-border pt-6 text-center">
                    <p className="text-sm text-muted-foreground">
                        Don&apos;t have an account?{" "}
                        <Link
                            href="/register"
                            className="font-medium text-primary hover:underline"
                        >
                            Create one now
                        </Link>
                    </p>
                </div>
            </div>
        </main>
    );
}