import Link from "next/link";

import { SERVICE_GROUPS } from "@/lib/services";

/**
 * Home page services — a list, not a bento grid.
 *
 * Replaces ServicesBento. A bento grid of icon tiles is one of the clearest
 * "generated template" layouts, and it carried claims nothing in the repository
 * supports ("one-hour response on critical failures", "dedicated task force").
 *
 * The content comes from lib/services.ts, the same source /services renders, so
 * the two pages cannot drift apart.
 */
export default function ServicesOverview() {
  return (
    <section id="services" className="border-b border-industrial-800">
      <div className="mx-auto grid max-w-6xl gap-12 px-4 py-20 sm:px-6 lg:grid-cols-12 lg:gap-16 lg:px-8 lg:py-28">
        <div className="lg:col-span-4">
          <div className="lg:sticky lg:top-28">
            <h2 className="font-display text-3xl font-bold tracking-tight text-white sm:text-4xl">
              What we do
            </h2>
            <p className="mt-4 text-lg leading-relaxed text-industrial-300">
              Five kinds of work, for homes, shops, offices and industrial sites.
            </p>
            <Link
              href="/services"
              className="mt-6 inline-flex items-center gap-2 font-semibold text-brand-400 hover:text-brand-300"
            >
              All services in detail
              <span aria-hidden="true">→</span>
            </Link>
          </div>
        </div>

        <ul className="divide-y divide-industrial-800 border-y border-industrial-800 lg:col-span-8">
          {SERVICE_GROUPS.map((group) => (
            <li key={group.id}>
              <Link
                href={`/services#${group.id}`}
                className="group grid gap-2 py-7 sm:grid-cols-[1fr_auto] sm:items-baseline sm:gap-8"
              >
                <div>
                  <h3 className="font-display text-xl font-bold text-white transition-colors group-hover:text-brand-400">
                    {group.title}
                  </h3>
                  <p className="mt-2 max-w-xl leading-relaxed text-industrial-400">
                    {group.summary}
                  </p>
                </div>
                <span
                  aria-hidden="true"
                  className="hidden text-xl text-industrial-600 transition-colors group-hover:text-brand-400 sm:block"
                >
                  →
                </span>
              </Link>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
