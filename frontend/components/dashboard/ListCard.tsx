type ListCardProps = {
    title: string;
    items: string[];
    emptyMessage: string;
};

export default function ListCard({ title, items, emptyMessage }: ListCardProps) {
    return (
        <section className="rounded-lg border p-6">
            <h2 className="text-lg font-semibold">
                {title}
            </h2>
            
            {items.length === 0 ? (
                <p className="mt-4 text-sm text-gray-600">
                    {emptyMessage}
                </p>
            ) : (
                <ul className="mt-4 space-y-2">
                    {items.map((item, index) => (
                        <li key={index}>
                            {item}
                        </li>
                    ))}
                </ul>
            )}
        </section>
    );
}