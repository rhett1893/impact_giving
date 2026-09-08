"use client";

import { useState } from "react";
import { useAuth } from "@/components/auth/AuthProvider";

export default function ProfileDropdown() {
    const { user, loading, logout } = useAuth();
    const [open, setOpen] = useState(false);
    const [loggingOut, setLoggingOut] = useState(false);

    if (loading || user == null){
        return null;
    }

    async function handleLogout() {
        setLoggingOut(true);

        try {
            await logout();
            setOpen(false);
        } finally {
            setLoggingOut(false);
        }
    }

    return (
        <div className="relative">
            <button 
                type="button"
                onClick={() => setOpen((value) => !value)}
                className="rounded-md border border-nav-border px-3 py-2 text-nav-foreground transition hover:bg-nav-hover"
            >
                {user.email}
            </button>

            {open && (
                <div className="absolute right-0 mt-2 w-64 rounded-md border border-border bg-surface p-4 text-foreground shadow-lg">
                    <p className="text-sm font-medium text-primary">
                        {user.email}
                    </p>

                    <p className="mt-1 text-xs text-muted-foreground">
                        {user.role}
                    </p>

                    <button 
                        type="button"
                        onClick={handleLogout}
                        disabled={loggingOut}
                        className="mt-4 w-full rounded-md bg-primary px-3 py-2 text-sm font-medium text-white transition hover:bg-primary-hover disabled:opacity-50"
                    >
                            {loggingOut ? "Logging out..." : "Log out"}
                    </button>
                </div>
            )}
        </div>
    );
}