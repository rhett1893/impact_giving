type ListCardProps = {
    title: string;
    items: string[];
    emptyMessage: string;
};

export default function ListCard({ title, items, emptyMessage }: ListCardProps) {
    return (
        <section className="rounded-lg border border-border bg-surface p-6 shadow-sm">
            <h2 className="text-lg font-semibold text-foreground">
                {title}
            </h2>
            
            {items.length === 0 ? (
                <p className="mt-4 text-sm text-muted-foreground">
                    {emptyMessage}
                </p>
            ) : (
                <ul className="mt-4 space-y-2 text-foreground">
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