import type { ReactNode } from "react";
import RequireAuth from "@/components/auth/RequireAuth";
import DashboardNav from "@/components/dashboard/DashboardNav";

export default function AuthenticatedLayout({
    children,
}: {
    children: ReactNode;
}) {
    return (
        <RequireAuth>
            <div className="flex flex-1 flex-col md:flex-row">
                <aside className="hidden w-64 border-r border-nav-border bg-nav-background px-4 py-6 text-nav-foreground md:block">
                    <DashboardNav />
                </aside>

                <div className="border-b border-nav-border bg-nav-background px-6 py-3 text-nav-foreground md:hidden">
                    <DashboardNav mobile />
                </div>

                <div className="min-w-0 flex-1">
                    {children}
                </div>
            </div>
        </RequireAuth>
    );
}