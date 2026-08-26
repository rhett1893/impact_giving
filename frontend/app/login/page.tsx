import LoginForm from "@/components/auth/LoginForm";
import AuthStatus from "@/components/auth/AuthStatus";

// export default function LoginPage() {
//     return (
//         <main className="flex min-h-screen items-center justify-center px-6">
//             <div className="w-full max-w-md">
//                 <h1 className="text-3xl font-semibold">
//                     Log in to Impact Giving
//                 </h1>

//                 <p className="mt-2 text-sm text-gray-600">
//                     Access your account and impact dashboard.
//                 </p>

//                 <div className="mt-8">
//                     <AuthStatus />
//                 </div>

//                 <div className="mt-8">
//                     <LoginForm />
//                 </div>
//             </div>
//         </main>
//     );
// }

export default function LoginPage() {
    return (
        <main className="flex min-h-screen items-center justify-center px-6">
            <div className="w-full max-w-md">
                <h1 className="text-3xl font-semibold">
                    Log in to Impact Giving
                </h1>

                <p className="mt-2 text-sm text-gray-600">
                    Access your account and impact dashboard.
                </p>

                <div className="mt-8">
                </div>

                <div className="mt-8">
                    <LoginForm />
                </div>
            </div>
        </main>
    );
}