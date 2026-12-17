import Image from "next/image";
import Link from "next/link";

import { SERVICE_PHOTOS } from "@/lib/photos";
import { SERVICE_GROUPS } from "@/lib/services";

/**
 * Home page services — photo cards.
 *
 * Replaces ServicesBento. A bento grid of icon tiles is one of the clearest
 * "generated template" layouts, and it carried claims nothing in the repository
 * supports ("one-hour response on critical failures", "dedicated task force").
 *
 * Each card carries a photograph because, as the owner put it, customers want
 * to see the work, not only read about it. The photographs are representative
 * stock from lib/photos.ts (each viewed by eye) until the company's own job
 * photos replace them there; the footer says so.
 *
 * Content comes from lib/services.ts, the same source /services renders.
 */
export default function ServicesOverview() {
  return (
    <section id="services" className="border-b border-industrial-800">
      <div className="mx-auto max-w-6xl px-4 py-20 sm:px-6 lg:px-8 lg:py-28">
        <div className="flex flex-col justify-between gap-6 sm:flex-row sm:items-end">
          <div className="max-w-2xl">
            <h2 className="font-display text-3xl font-bold tracking-tight text-white sm:text-4xl">
              What we do
            </h2>
            <p className="mt-4 text-lg leading-relaxed text-industrial-300">
              Five kinds of work, for homes, shops, offices and industrial sites.
            </p>
          </div>
          <Link
            href="/services"
            className="inline-flex flex-shrink-0 items-center gap-2 font-semibold text-brand-400 hover:text-brand-300"
          >
            All services in detail
            <span aria-hidden="true">→</span>
          </Link>
        </div>

        <ul className="mt-12 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {SERVICE_GROUPS.map((group) => {
            const photo = SERVICE_PHOTOS.get(group.id);
            return (
              <li key={group.id}>
                <Link
                  href={`/services#${group.id}`}
                  className="group flex h-full flex-col overflow-hidden rounded-xl border border-industrial-800 bg-industrial-900 transition-colors hover:border-industrial-600"
                >
                  {photo && (
                    <div className="relative aspect-[16/10] overflow-hidden bg-industrial-800">
                      <Image
                        src={photo.src}
                        alt={photo.alt}
                        fill
                        sizes="(min-width: 1024px) 33vw, (min-width: 640px) 50vw, 100vw"
                        className="object-cover transition-transform duration-500 group-hover:scale-[1.03]"
                      />
                    </div>
                  )}
                  <div className="flex flex-1 flex-col p-6">
                    <h3 className="font-display text-xl font-bold text-white transition-colors group-hover:text-brand-400">
                      {group.title}
                    </h3>
                    <p className="mt-2 flex-1 leading-relaxed text-industrial-400">{group.summary}</p>
                    <span className="mt-5 inline-flex items-center gap-2 text-sm font-semibold text-brand-400">
                      What it includes <span aria-hidden="true">→</span>
                    </span>
                  </div>
                </Link>
              </li>
            );
          })}
        </ul>
      </div>
    </section>
  );
}
