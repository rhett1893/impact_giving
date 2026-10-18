"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useAuth } from "@/components/auth/AuthProvider";

type DashboardNavProps = {
    mobile?: boolean;
};

export default function DashboardNav({ mobile = false }: DashboardNavProps) {
    const pathname = usePathname();
    const { user } = useAuth();

    const links = [
        { href: "/dashboard", label: "Dashboard" },
        { href: "/profile", label: "Profile" },
        ...(user?.role === "admin"
            ? [{ href: "/admin/organizations", label: "Manage Organizations" }]
            : []),
    ];

    return (
        <nav className={mobile ? "flex gap-4" : "space-y-2"}>
            {links.map((link) => {
                const active = pathname === link.href;

                return (
                    <Link
                        key={link.href}
                        href={link.href}
                        className={
                            mobile
                                ? active
                                    ? "rounded-md bg-primary px-3 py-2 text-sm font-semibold text-white"
                                    : "rounded-md px-3 py-2 text-sm font-medium text-nav-muted transition hover:bg-nav-hover hover:text-nav-foreground"
                                : active
                                    ? "block rounded-md bg-primary px-3 py-2 font-medium text-white"
                                    : "block rounded-md px-3 py-2 text-nav-muted transition hover:bg-nav-hover hover:text-nav-foreground"
                        }
                    >
                        {link.label}
                    </Link>
                );
            })}
        </nav>
    );
}