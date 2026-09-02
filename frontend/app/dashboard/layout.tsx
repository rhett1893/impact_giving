import Link from "next/link";
import  type { ReactNode } from "react";

export default function DashboardLayout({
    children,
}: {
    children: ReactNode;
}) {
    return (
        <div className="flex flex-1">
            <aside className="hidden w-64 border-r px-4 py-6 md:block">
                <nav className="space-y-2">
                    <Link
                        href="/dashboard"    
                        className="block rounded-md px-3 py-2 hover:bg-gray-100"
                    >
                        Dashboard
                    </Link>

                    <Link
                        href="/profile"
                        className="black rounded-md px-3 py-2 hover:bg-gray-100"
                    >
                        Profile
                    </Link>
                </nav>
            </aside>
            <div className="min-w-0 flex-1">
                {children}
            </div>
        </div>
    );
}