import Link from "next/link";

const features = [
  {
    number: "01",
    title: "Know every field",
    description:
      "Keep crops, fields, and planting schedules in one clear view. Plan the season with confidence.",
    icon: (
      <svg viewBox="0 0 24 24" fill="none" aria-hidden="true">
        <path d="M4 20V8l8-4 8 4v12M4 12h16M8 10v2m4-2v2m4-2v2M8 16v4m4-4v4m4-4v4" />
      </svg>
    ),
  },
  {
    number: "02",
    title: "Stay on top of operations",
    description:
      "Track livestock, inventory, irrigation, and daily activities without losing sight of the big picture.",
    icon: (
      <svg viewBox="0 0 24 24" fill="none" aria-hidden="true">
        <path d="M12 21s-7-4.4-7-11V5l7-3 7 3v5c0 6.6-7 11-7 11Z" />
        <path d="M9 12h6m-3-3v6" />
      </svg>
    ),
  },
  {
    number: "03",
    title: "Make every number count",
    description:
      "Understand farm costs, income, and reports so your next decision is backed by real information.",
    icon: (
      <svg viewBox="0 0 24 24" fill="none" aria-hidden="true">
        <path d="M4 19V5m0 14h17M8 15l4-4 3 2 5-6" />
        <path d="M16 7h4v4" />
      </svg>
    ),
  },
];

function BrandMark() {
  return (
    <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#214c35] text-[#d8ef93]">
      <svg
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        strokeWidth="1.7"
        className="h-6 w-6"
        aria-hidden="true"
      >
        <path strokeLinecap="round" strokeLinejoin="round" d="M12 21V11" />
        <path
          strokeLinecap="round"
          strokeLinejoin="round"
          d="M12 15c-3.8 0-6.5-2.7-6.5-6.5C9.3 8.5 12 11.2 12 15Z"
        />
        <path
          strokeLinecap="round"
          strokeLinejoin="round"
          d="M12 12c0-3.8 2.7-6.5 6.5-6.5C18.5 9.3 15.8 12 12 12Z"
        />
      </svg>
    </span>
  );
}

export default function Home() {
  return (
    <main className="overflow-hidden bg-[#faf9f5] text-[#1d3024]">
      <header className="mx-auto flex w-full max-w-7xl items-center justify-between px-5 py-5 sm:px-8 lg:px-12">
        <Link href="/" className="flex items-center gap-3" aria-label="AgriCore home">
          <BrandMark />
          <span className="text-xl font-semibold tracking-[-0.04em]">
            agri<span className="text-[#668447]">core</span>
          </span>
        </Link>

        <nav
          aria-label="Main navigation"
          className="hidden items-center gap-9 text-sm font-medium text-[#68746a] md:flex"
        >
          <Link className="transition hover:text-[#214c35]" href="#features">
            Platform
          </Link>
          <Link className="transition hover:text-[#214c35]" href="#about">
            Why AgriCore
          </Link>
        </nav>

        <div className="flex items-center gap-3">
          <Link
            href="/login"
            className="hidden rounded-full px-4 py-2.5 text-sm font-semibold text-[#214c35] transition hover:bg-[#eff1e8] sm:inline-flex"
          >
            Sign in
          </Link>
          <Link
            href="/register"
            className="inline-flex items-center gap-2 rounded-full bg-[#214c35] px-5 py-3 text-sm font-semibold text-white shadow-sm transition hover:bg-[#173c2a] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#214c35]"
          >
            Get started
            <svg
              viewBox="0 0 20 20"
              fill="none"
              className="h-4 w-4"
              aria-hidden="true"
            >
              <path
                d="M4 10h12m-5-5 5 5-5 5"
                stroke="currentColor"
                strokeWidth="1.7"
                strokeLinecap="round"
                strokeLinejoin="round"
              />
            </svg>
          </Link>
        </div>
      </header>

      <section className="mx-auto grid w-full max-w-7xl items-center gap-12 px-5 pb-16 pt-9 sm:px-8 md:pb-24 md:pt-14 lg:grid-cols-[0.94fr_1.06fr] lg:gap-16 lg:px-12 lg:pb-28">
        <div className="max-w-xl">
          <div className="mb-7 inline-flex items-center gap-2 rounded-full border border-[#dfe5d6] bg-white/80 px-3.5 py-2 text-xs font-semibold tracking-[0.08em] text-[#526c3c]">
            <span className="h-2 w-2 rounded-full bg-[#84a84c]" />
            YOUR FARM, IN A BETTER RHYTHM
          </div>

          <h1 className="text-[clamp(3.35rem,7vw,5.7rem)] font-medium leading-[0.99] tracking-[-0.075em] text-[#203629]">
            Good farming
            <br />
            starts with
            <br />
            <span className="font-serif font-normal italic text-[#708e4d]">
              a clear view.
            </span>
          </h1>

          <p className="mt-7 max-w-lg text-base leading-7 text-[#6b756b] sm:text-lg sm:leading-8">
            A calmer way to run your farm. Bring your fields, crops, livestock,
            and finances together in one place—and make room for what matters
            most.
          </p>

          <div className="mt-9 flex flex-col gap-3 sm:flex-row">
            <Link
              href="/register"
              className="inline-flex min-h-14 items-center justify-center gap-3 rounded-full bg-[#214c35] px-7 text-sm font-semibold text-white shadow-[0_12px_30px_-14px_rgba(33,76,53,0.65)] transition hover:-translate-y-0.5 hover:bg-[#173c2a] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#214c35]"
            >
              Start managing your farm
              <svg
                viewBox="0 0 20 20"
                fill="none"
                className="h-4 w-4"
                aria-hidden="true"
              >
                <path
                  d="M4 10h12m-5-5 5 5-5 5"
                  stroke="currentColor"
                  strokeWidth="1.7"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />
              </svg>
            </Link>
            <Link
              href="/login"
              className="inline-flex min-h-14 items-center justify-center rounded-full border border-[#dce2d7] px-7 text-sm font-semibold text-[#344b38] transition hover:border-[#9eaf93] hover:bg-white"
            >
              I already have an account
            </Link>
          </div>

          <div className="mt-10 flex items-center gap-3 text-sm text-[#737e72]">
            <div className="flex -space-x-2" aria-hidden="true">
              <span className="flex h-8 w-8 items-center justify-center rounded-full border-2 border-[#faf9f5] bg-[#d5dfbf] text-[10px] font-bold text-[#425b36]">
                JM
              </span>
              <span className="flex h-8 w-8 items-center justify-center rounded-full border-2 border-[#faf9f5] bg-[#e8d2b8] text-[10px] font-bold text-[#765b38]">
                AK
              </span>
              <span className="flex h-8 w-8 items-center justify-center rounded-full border-2 border-[#faf9f5] bg-[#d2dfd8] text-[10px] font-bold text-[#37594a]">
                LW
              </span>
            </div>
            <span>
              Built for the people who
              <br className="sm:hidden" /> grow our future.
            </span>
          </div>
        </div>

        <div className="relative mx-auto w-full max-w-[620px] lg:mx-0">
          <div className="absolute -right-7 -top-7 h-36 w-36 rounded-full bg-[#e5ebd6] blur-3xl sm:-right-10 sm:-top-10" />
          <div
            role="img"
            aria-label="Sunlit green fields stretching across a farm"
            className="relative min-h-[390px] overflow-hidden rounded-[2rem] bg-[#536b42] bg-cover bg-center shadow-[0_30px_75px_-35px_rgba(39,59,39,0.45)] sm:min-h-[500px]"
            style={{
              backgroundImage:
                "linear-gradient(180deg, rgba(22, 43, 29, 0.02) 35%, rgba(22, 43, 29, 0.48) 100%), url('https://images.unsplash.com/photo-1500382017468-9049fed747ef?auto=format&fit=crop&w=1400&q=85')",
            }}
          >
            <div className="absolute left-5 top-5 flex items-center gap-2 rounded-full border border-white/30 bg-white/90 px-3.5 py-2 text-xs font-semibold text-[#344b38] shadow-sm backdrop-blur sm:left-7 sm:top-7">
              <span className="h-2 w-2 rounded-full bg-[#80a84b]" />
              A clearer view of your farm
            </div>

            <div className="absolute bottom-6 left-6 right-6 flex items-end justify-between text-white sm:bottom-8 sm:left-8 sm:right-8">
              <div>
                <p className="text-xs font-medium uppercase tracking-[0.16em] text-white/75">
                  Grow with intention
                </p>
                <p className="mt-2 text-2xl font-medium tracking-[-0.04em] sm:text-3xl">
                  Better days start here.
                </p>
              </div>
              <span className="mb-1 hidden h-11 w-11 items-center justify-center rounded-full border border-white/50 bg-white/10 backdrop-blur sm:flex">
                <svg
                  viewBox="0 0 24 24"
                  fill="none"
                  className="h-5 w-5"
                  aria-hidden="true"
                >
                  <path
                    d="M7 17 17 7M7 7h10v10"
                    stroke="currentColor"
                    strokeWidth="1.7"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                  />
                </svg>
              </span>
            </div>
          </div>
           {/* Think about removing this container  */}
          <div className="relative mx-4 -mt-7 rounded-2xl border border-[#e6e9df] bg-white p-4 shadow-[0_16px_45px_-24px_rgba(32,54,41,0.28)] sm:absolute sm:-right-8 sm:-top-8 sm:mx-0 sm:mt-0 sm:w-[260px] sm:p-5">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs font-medium text-[#7b8578]">
                  Everything, in season
                </p>
                <p className="mt-1 text-sm font-semibold text-[#283c2d]">
                  Your farm at a glance
                </p>
              </div>
              <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-[#f0f3e8] text-[#668447]">
                <svg
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="1.6"
                  className="h-5 w-5"
                  aria-hidden="true"
                >
                  <path d="M4 20V9l8-5 8 5v11M4 13h16M9 11v2m6-2v2M9 17v3m6-3v3" />
                </svg>
              </span>
            </div>
            <div className="mt-4 flex gap-2">
              <span className="rounded-full bg-[#eff3e8] px-3 py-1.5 text-[11px] font-medium text-[#597441]">
                Fields
              </span>
              <span className="rounded-full bg-[#f5efe5] px-3 py-1.5 text-[11px] font-medium text-[#8a7049]">
                Crops
              </span>
              <span className="rounded-full bg-[#eaf1ed] px-3 py-1.5 text-[11px] font-medium text-[#557665]">
                Finances
              </span>
            </div>
          </div>
        </div>
      </section>

      <section
        id="features"
        className="bg-[#f0f1e9] px-5 py-20 sm:px-8 sm:py-24 lg:px-12"
      >
        <div className="mx-auto max-w-7xl">
          <div className="flex flex-col justify-between gap-5 md:flex-row md:items-end">
            <div>
              <p className="text-xs font-semibold uppercase tracking-[0.18em] text-[#71864f]">
                Made for the whole farm
              </p>
              <h2 className="mt-4 max-w-xl text-3xl font-medium leading-tight tracking-[-0.055em] text-[#203629] sm:text-5xl">
                Less juggling.
                <br className="hidden sm:block" /> More growing.
              </h2>
            </div>
            <p className="max-w-md text-sm leading-7 text-[#6d786c] sm:text-base">
              From the first seed to the final sale, the details that keep your
              farm moving belong together.
            </p>
          </div>

          <div className="mt-12 grid gap-4 md:grid-cols-3">
            {features.map((feature) => (
              <article
                key={feature.number}
                className="rounded-[1.5rem] border border-[#e2e6dc] bg-[#faf9f5] p-6 sm:p-8"
              >
                <div className="flex items-center justify-between">
                  <span className="flex h-12 w-12 items-center justify-center rounded-2xl bg-[#e9efdf] text-[#577440]">
                    <span className="h-6 w-6 [&>svg]:h-full [&>svg]:w-full [&>svg]:stroke-current [&>svg]:stroke-[1.6] [&>svg]:[stroke-linecap:round] [&>svg]:[stroke-linejoin:round]">
                      {feature.icon}
                    </span>
                  </span>
                  <span className="text-xs font-medium tracking-[0.14em] text-[#9aa292]">
                    {feature.number}
                  </span>
                </div>
                <h3 className="mt-7 text-xl font-semibold tracking-[-0.035em] text-[#263b2c]">
                  {feature.title}
                </h3>
                <p className="mt-3 text-sm leading-6 text-[#707b6e]">
                  {feature.description}
                </p>
              </article>
            ))}
          </div>
        </div>
      </section>

      <section
        id="about"
        className="mx-auto flex w-full max-w-7xl flex-col gap-8 px-5 py-16 sm:px-8 sm:py-20 md:flex-row md:items-center md:justify-between lg:px-12"
      >
        <div className="max-w-2xl">
          <p className="text-xs font-semibold uppercase tracking-[0.18em] text-[#71864f]">
            A little more breathing room
          </p>
          <h2 className="mt-4 text-3xl font-medium leading-tight tracking-[-0.055em] text-[#203629] sm:text-4xl">
            Your farm is a lot of moving parts.
            <span className="text-[#71864f]"> Let’s bring them together.</span>
          </h2>
          <p className="mt-4 max-w-xl text-sm leading-7 text-[#6d786c] sm:text-base">
            AgriCore gives you one practical place to organize everyday farm
            work, so you can spend less time searching for updates and more
            time moving forward.
          </p>
        </div>
        <Link
          href="/register"
          className="inline-flex min-h-14 shrink-0 items-center justify-center gap-3 self-start rounded-full bg-[#d7eb9b] px-7 text-sm font-semibold text-[#26402b] transition hover:bg-[#cbe487] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#71864f] md:self-center"
        >
          Create your free account
          <svg
            viewBox="0 0 20 20"
            fill="none"
            className="h-4 w-4"
            aria-hidden="true"
          >
            <path
              d="M4 10h12m-5-5 5 5-5 5"
              stroke="currentColor"
              strokeWidth="1.7"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>
        </Link>
      </section>

      <footer className="border-t border-[#e6e8df] px-5 py-7 sm:px-8 lg:px-12">
        <div className="mx-auto flex max-w-7xl flex-col gap-4 text-xs text-[#7b8579] sm:flex-row sm:items-center sm:justify-between">
          <Link href="/" className="flex items-center gap-2.5 font-semibold text-[#40563d]">
            <BrandMark />
            <span className="text-sm tracking-[-0.03em]">
              agri<span className="text-[#71864f]">core</span>
            </span>
          </Link>
          <p>Thoughtful tools for the work that feeds us.</p>
          <div className="flex gap-5 font-medium">
            <Link className="transition hover:text-[#214c35]" href="/login">
              Sign in
            </Link>
            <Link className="transition hover:text-[#214c35]" href="/register">
              Create account
            </Link>
          </div>
        </div>
      </footer>
    </main>
  );
}
