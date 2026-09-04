"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/components/auth/AuthProvider";
import { DashboardResponse, getDashboard } from "@/lib/api";

export default function DashboardPage() {
    const { user, loading } = useAuth();
    const router = useRouter();

    const [dashboard, setDashboard] = useState<DashboardResponse | null>(null);
    const [dashboardLoading, setDashboardLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        if (loading){
            return;
        }

        if (user == null) {
            router.replace("/login");
            return;
        }

        async function loadDashboard() {
            try {
                setError(null);
                const dashboardData = await getDashboard();
                setDashboard(dashboardData);
            } 
            
            catch (err) {
                setError(
                    err instanceof Error ? err.message : "Unable to load dashboard.",
                );
            } 
            
            finally {
                setDashboardLoading(false);
            }
        }

        void loadDashboard();
    }, [loading, user, router]);


    if (loading || dashboardLoading) {
        return (
            <main className="flex-1 px-6 py-8">
                <div className="mx-auto max-w-7xl">
                    <p>Loading dashboard...</p>
                </div>
            </main>
        );
    }

    if (user == null) {
        return null;
    }

    if (error != null){
        return (
            <main className="flex-1 px-6 py-8">
                <div className="mx-auto max-w-7xl">
                    <p>{error}</p>
                </div>
            </main>
        );
    }

    if (dashboard == null) {
        return null;
    }

    const welcomeName = dashboard.display_name ?? dashboard.email;

    return (
        <main className="flex-1 px-6 py-8">
            <div className="mx-auto max-w-7xl">

                <h1 className="text-3xl font-semibold">
                    Welcome, {welcomeName}
                </h1>

                <p className="mt-2 text-sm text-gray-600">
                    Here&apos;s an overview of your giving activity.
                </p>

                <div className="mt-8 grid gap-6 md:grid-cols-2">
                    <div className="rounded-lg border p-6">
                        <h2 className="text-sm font-medium text-gray-600">
                            Donation Total
                        </h2>

                        <p className="mt-2 text-3xl font-semibold">
                            ${dashboard.donation_total.toFixed(2)}
                        </p>
                    </div>

                    <div className="rounded-lg border p-6">
                        <h2 className="text-sm font-medium text-gray-600">
                            Impact Score 
                        </h2>

                        <p className="mt-2 text-3xl font-semibold">
                            {dashboard.impact_score}
                        </p>
                    </div>
                </div>

                <div className="mt-8 grid gap-6 lg:grid-cols-3">
                    <section className="rounded-lg border p-6">
                        <h2 className="text-lg font-semibold">
                            Recent Activity
                        </h2>
                        
                        {dashboard.recent_activity.length === 0 ? (
                            <p className="mt-4 text-sm text-gray-600">
                                No recent activity.
                            </p>
                        ) : (
                            <ul className="mt-4 space-y-2">
                                {dashboard.recent_activity.map(
                                    (activity, index) => (
                                        <li key={index}>
                                            {activity}
                                        </li>
                                    ),
                                )}
                            </ul>
                        )}
                    </section>

                    <section className="rounded-lg border p-6">
                        <h2 className="text-lg font-semibold">
                            Upcoming Events
                        </h2>

                        {dashboard.upcoming_events.length === 0 ? (
                            <p className="mt-4 text-sm text-gray-600">
                                No upcoming events.
                            </p>
                        ) : (
                            <ul className="mt-4 space-y-2">
                                {dashboard.upcoming_events.map(
                                    (event, index) => (
                                        <li key={index}>
                                            {event}
                                        </li>
                                    ),
                                )}
                            </ul>
                        )}
                    </section>

                <section className="rounded-lg border p-6">
                    <h2 className="text-lg font-semibold">
                        Favorite Charities
                    </h2>

                    {dashboard.favorite_charities.length === 0 ? (
                        <p className="mt-4 text-sm text-gray-600">
                            No favorite charities yet.
                        </p>
                    ) : (
                        <ul className="mt-4 space-y-2">
                            {dashboard.favorite_charities.map(
                                (charity, index) => (
                                    <li key={index}>
                                        {charity}
                                    </li>
                                ),
                            )}
                        </ul>
                    )}
                </section>
            </div>
        </div>
        </main>
    );
}