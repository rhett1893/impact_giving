

type MetricCardProps = {
    title: string;
    value: string | number;
}

export default function MetricCard({ title, value }: MetricCardProps) {
    return (
        <div className="rounded-lg border border-border bg-surface p-6 shadow-sm">
            <h2 className="text-sm font-medium text-muted-foreground">
                {title}
            </h2>
            <p className="mt-2 text-3xl font-semibold text-foreground">
                {value}
            </p>
        </div>
    );
}