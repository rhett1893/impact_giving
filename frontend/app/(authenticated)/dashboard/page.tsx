"use client";

import { useEffect, useState } from "react";
import { useAuth } from "@/components/auth/AuthProvider";
import { DashboardResponse, getDashboard } from "@/lib/api";
import MetricCard from "@/components/dashboard/MetricCard";
import ListCard from "@/components/dashboard/ListCard";


export default function DashboardPage() {
    const { user } = useAuth();

    const [dashboard, setDashboard] = useState<DashboardResponse | null>(null);
    const [dashboardLoading, setDashboardLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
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
    }, []);


    if (dashboardLoading) {
        return (
            <main className="flex-1 bg-background px-6 py-8 text-foreground">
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
            <main className="flex-1 bg-background px-6 py-8 text-foreground">
                <div className="mx-auto max-w-7xl">
                    <p className="text-sm text-red-600">{error}</p>
                </div>
            </main>
        );
    }

    if (dashboard == null) {
        return null;
    }

    const welcomeName = dashboard.display_name ?? dashboard.email;

    return (
        <main className="flex-1 bg-background px-6 py-8 text-foreground">
            <div className="mx-auto max-w-7xl">

                <h1 className="text-3xl font-semibold">
                    Welcome, {welcomeName}
                </h1>

                <p className="mt-2 text-sm text-muted-foreground">
                    Here&apos;s an overview of your giving activity.
                </p>
                
                <div className="mt-8 grid gap-6 md:grid-cols-2">
                    <MetricCard
                        title="Total Donations"
                        value={`$${dashboard.donation_total.toFixed(2)}`}
                    />
                    <MetricCard
                        title="Impact Score"
                        value={dashboard.impact_score}
                    />
                </div>

                <div className="mt-8 grid gap-6 lg:grid-cols-3">
                    <ListCard
                        title="Recent Activity"
                        items={dashboard.recent_activity}
                        emptyMessage="No recent activity."
                    />
                    <ListCard
                        title="Upcoming Events"
                        items={dashboard.upcoming_events}
                        emptyMessage="No upcoming events."
                    />
                    <ListCard
                        title="Favorite Charities"
                        items={dashboard.favorite_charities}
                        emptyMessage="No favorite charities."
                    />
                </div>
            </div>
        </main>
    );
}