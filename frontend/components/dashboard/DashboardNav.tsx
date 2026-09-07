"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

type DashboardNavProps = {
    mobile?: boolean;
};

export default function DashboardNav({ mobile = false }: DashboardNavProps) {
    const pathname = usePathname();

    const links = [
        { href: "/dashboard", label: "Dashboard" },
        { href: "/profile", label: "Profile" },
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
                                ? "rounded-md bg-blue-100 px-3 py-2 text-sm font-semibold text-blue-800"
                                : "rounded-md px-3 py-2 text-sm font-medium text-gray-700 hover:bg-gray-100 hover:text-gray-900"
                            : active
                                ? "block rounded-md bg-blue-100 px-3 py-2 font-medium text-blue-800"
                                : "block rounded-md px-3 py-2 text-gray-700 hover:bg-gray-100 hover:text-gray-900"
                        }
                    >
                        {link.label}
                    </Link>
                );
            })}
        </nav>
    );
}