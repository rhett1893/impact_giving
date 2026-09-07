

type MetricCardProps = {
    title: string;
    value: string | number;
}

export default function MetricCard({ title, value }: MetricCardProps) {
    return (
        <div className="rounded-lg border p-6">
            <h2 className="text-sm font-medium text-gray-600">{title}</h2>
            <p className="mt-2 text-3xl font-semibold">{value}</p>
        </div>
    );
}