import RegisterForm from "@/components/auth/RegisterForm";

export default function RegisterPage() {
    return (
        <main className="flex min-h-screen items-center justify-center px-6">
            <div className="w-full max-w-md">
                <h1 className="text-3xl font-semibold">
                    Create your Impact Giving account
                </h1>

                <p className="mt-2 text-sm text-gray-600">
                    Start tracking the impact of your giving.
                </p>
                
                <div className="mt-8">
                    <RegisterForm />
                </div>
            </div>
        </main>

    );
}