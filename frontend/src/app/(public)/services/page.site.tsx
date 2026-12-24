import Image from "next/image";
import Link from "next/link";

import { PHONE_DISPLAY, PHONE_HREF } from "@/lib/company";
import { SERVICE_PHOTOS } from "@/lib/photos";
import { SERVICE_GROUPS } from "@/lib/services";

/**
 * Services — rendered from lib/services.ts, the same source as the home page.
 *
 * WHAT WAS REMOVED, AND WHY
 *
 *  - Twelve price ranges ("R3,500 – R15,000") and response times ("1 hour",
 *    "Same day"). No source note, no rate card anywhere in the repository.
 *    Published prices on a commercial site are a representation to consumers;
 *    they are not restored without a source. See lib/services.ts.
 *  - "All pricing is indicative — get an exact quote via our AI-powered inquiry
 *    form." The public form is not AI-powered; it sends the enquiry to a person.
 *  - A four-step "Smart Inquiry → Rapid Deployment" process describing AI
 *    triage and technician matching the public build does not run.
 *  - Three feature cards in blue and amber. ui-direction.md allows one accent,
 *    the company's gold; blue and amber were a second and third.
 *  - A hot-linked 1920px stock photograph behind the heading, served at full
 *    size to every screen.
 *
 * Each service now has a photograph again — representative stock from
 * lib/photos.ts, viewed by eye, sized per screen by src/lib/image-loader.ts.
 */

export const metadata = {
  title: "Services",
  description:
    "Cold rooms and refrigeration, electrical installations and certificates of compliance, air conditioning, backup power and emergency call-outs.",
  alternates: { canonical: "/services" },
};

export default function ServicesPage() {
  return (
    <>
      <header className="border-b border-industrial-800">
        <div className="mx-auto max-w-6xl px-4 pb-12 pt-28 sm:px-6 sm:pt-32 lg:px-8">
          <h1 className="font-display text-4xl font-extrabold tracking-tight text-white sm:text-5xl">
            Services
          </h1>
          <p className="mt-5 max-w-2xl text-lg leading-relaxed text-industrial-300">
            What we do, what each job includes, and how it runs. Every job is quoted before work
            starts — request a quote, or phone us.
          </p>

          <nav aria-label="Services on this page" className="mt-8">
            <ul className="flex flex-wrap gap-2">
              {SERVICE_GROUPS.map((group) => (
                <li key={group.id}>
                  <a
                    href={`#${group.id}`}
                    className="inline-flex rounded-full border border-industrial-700 px-4 py-2 text-sm text-industrial-200 transition-colors hover:border-industrial-500 hover:text-white"
                  >
                    {group.title}
                  </a>
                </li>
              ))}
            </ul>
          </nav>
        </div>
      </header>

      {SERVICE_GROUPS.map((group) => (
        <section
          key={group.id}
          id={group.id}
          aria-labelledby={`${group.id}-title`}
          className="scroll-mt-24 border-b border-industrial-800"
        >
          <div className="mx-auto grid max-w-6xl gap-10 px-4 py-16 sm:px-6 lg:grid-cols-12 lg:gap-16 lg:px-8 lg:py-20">
            <div className="lg:col-span-5">
              {(() => {
                const photo = SERVICE_PHOTOS.get(group.id);
                return photo ? (
                  <div className="relative mb-6 aspect-[4/3] overflow-hidden rounded-xl border border-industrial-800 bg-industrial-800">
                    <Image
                      src={photo.src}
                      alt={photo.alt}
                      fill
                      sizes="(min-width: 1024px) 40vw, 100vw"
                      className="object-cover"
                    />
                  </div>
                ) : null;
              })()}
              <h2
                id={`${group.id}-title`}
                className="font-display text-2xl font-bold tracking-tight text-white sm:text-3xl"
              >
                {group.title}
              </h2>
              <p className="mt-4 text-lg leading-relaxed text-industrial-300">{group.summary}</p>
              <div className="mt-6">
                {group.id === "emergency" ? (
                  <a href={PHONE_HREF} className="btn-primary">
                    Phone {PHONE_DISPLAY}
                  </a>
                ) : (
                  <Link href="/inquire" className="btn-outline">
                    Request a quote
                  </Link>
                )}
              </div>
            </div>

            <div className="grid gap-10 sm:grid-cols-2 lg:col-span-7">
              <div>
                <h3 className="text-sm font-semibold uppercase tracking-wider text-industrial-400">
                  What it includes
                </h3>
                <ul className="mt-4 space-y-3">
                  {group.includes.map((item) => (
                    <li key={item} className="flex gap-3 text-industrial-200">
                      <span
                        aria-hidden="true"
                        className="mt-2.5 h-1.5 w-1.5 flex-shrink-0 rounded-full bg-brand-500"
                      />
                      {item}
                    </li>
                  ))}
                </ul>
              </div>

              <div>
                <h3 className="text-sm font-semibold uppercase tracking-wider text-industrial-400">
                  How it runs
                </h3>
                <ol className="mt-4 space-y-3">
                  {group.howItRuns.map((step, index) => (
                    <li key={step} className="flex gap-3 text-industrial-200">
                      <span className="w-5 flex-shrink-0 font-display font-bold tabular-nums text-brand-400">
                        {index + 1}
                      </span>
                      {step}
                    </li>
                  ))}
                </ol>
              </div>
            </div>
          </div>
        </section>
      ))}

      <section className="bg-industrial-900/40">
        <div className="mx-auto flex max-w-6xl flex-col gap-6 px-4 py-16 sm:px-6 md:flex-row md:items-center md:justify-between lg:px-8">
          <div>
            <h2 className="font-display text-2xl font-bold text-white">Not sure which service?</h2>
            <p className="mt-2 text-industrial-300">
              Describe the problem and we will tell you what it needs.
            </p>
          </div>
          <div className="flex flex-col gap-3 sm:flex-row">
            <a href={PHONE_HREF} className="btn-primary">
              Phone {PHONE_DISPLAY}
            </a>
            <Link href="/inquire" className="btn-outline">
              Send an enquiry
            </Link>
          </div>
        </div>
      </section>
    </>
  );
}
