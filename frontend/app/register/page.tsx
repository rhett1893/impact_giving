import RegisterForm from "@/components/auth/RegisterForm";

export default function RegisterPage() {
    return (
        <main className="flex min-h-screen items-center justify-center bg-background px-6 py-12">
            <div className="w-full max-w-md rounded-xl border border-border bg-surface p-8 shadow-sm">
                <h1 className="text-3xl font-semibold text-foreground">
                    Create your Impact Giving account
                </h1>

                <p className="mt-2 text-sm text-muted-foreground">
                    Start tracking the impact of your giving.
                </p>
                
                <div className="mt-8">
                    <RegisterForm />
                </div>
            </div>
        </main>
    );
}