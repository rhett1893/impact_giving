import Link from "next/link";
import ProfileDropDown from "@/components/auth/ProfileDropdown";

export default function Header() {
    return (
        <header className="border-b border-nav-border bg-nav-background text-nav-foreground">
            <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
                <Link
                    href="/"
                    className="text-lg font-semibold transition hover:text-primary"
                >
                    Impact Giving
                </Link>

                <ProfileDropDown />
            </div>
        </header>
    );
}