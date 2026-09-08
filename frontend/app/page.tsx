import Link from "next/link";

export default function Home() {
  return (
    <main className="flex flex-1 flex-col bg-background text-foreground">
      <section className="flex min-h-[calc(80vh-4rem)] items-center justify-center bg-hero-surface px-6 py-20">
        <div className="mx-auto max-w-4xl text-center">
          <p className="mb-4 text-sm font-semibold uppercase tracking-[0.2em] text-primary">
            Giving with measurable impact
          </p>

          <h1 className="text-4xl font-bold tracking-tight text-foreground sm:text-5xl md:text-6xl">
            Connect with your community
            <span className="block text-primary"> make a difference.</span>
          </h1>

          <p className="mx-auto mt-6 max-w-2xl text-lg leading-8 text-muted-foreground">
          Impact Giving connects community members with organizations that provide measurable impact.
          </p>

          <div className="mt-10 flex flex-col items-center justify-center gap-4 sm:flex-row">
            <Link
              href="/register"
              className="rounded-md bg-primary px-6 py-3 text-sm font-semibold text-white transition hover:bg-primary-hover"
          >Create an Impact</Link>

          <Link
              href="/login"
              className="rounded-md border border-border bg-surface px-6 py-3 text-sm font-semibold text-foreground transition hover:bg-surface-muted"
          >Login</Link>
          </div>
        </div>
      </section>

      <section className="border-t border-nav-border bg-contrast-surface px-6 py-20 text-contrast-foreground">
        <div className="mx-auto max-w-5xl">
          <div className="text-center">
            <h2 className="text-3xl font-semibold tracking-tight">
              Measure the value of your giving
            </h2>

            <p className="mx-auto mt-4 max-w-2xl text-nav-muted">
              Discover organizations, support causes you care about, and understand the impact your donations are helping create.
            </p>
          </div>

          <div className="mt-12 grid gap-8 md:grid-cols-3">
            <div className="rounded-lg border border-nav-border bg-nav-background p-6">
              <h3 className="text-lg font-semibold text-nav-foreground">
                Discover
              </h3>

              <p className="mt-3 text-sm leading-6 text-nav-muted">
                Find charitable organizations and causes aligned with the issues you care about.
              </p>
            </div>

            <div className="rounded-lg border border-nav-border bg-nav-background p-6">
              <h3 className="text-lg font-semibold text-nav-foreground">
                Give
              </h3>

              <p className="mt-3 text-sm leading-6 text-nav-muted">
                Support organizations through a platform designed around meaningful, informed giving.
              </p>
            </div>
            
            <div className="rounded-lg border border-nav-border bg-nav-background p-6">
              <h3 className="text-lg font-semibold text-nav-foreground">
                See the Impact
              </h3>

              <p className="mt-3 text-sm leading-6 text-nav-muted">
                Track the outcomes connected to your contributions and see how your support makes a difference.
              </p>
            </div>
          </div>
        </div>
      </section>
    </main>
  );
}