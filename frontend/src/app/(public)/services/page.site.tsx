import Image from "next/image";
import Link from "next/link";

import PageHead from "@/components/layout/PageHead";
import { shareAs } from "@/lib/share";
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
  ...shareAs("services", "What Rams @Elec does, and how each job runs"),
};

export default function ServicesPage() {
  return (
    <>
      <PageHead title="What we do, and how each job runs">
        <p>Every job is quoted before work starts. Ask for a quote, or phone us.</p>
        <nav aria-label="Services on this page" className="mt-5">
          <ul className="flex flex-wrap gap-x-7 gap-y-1">
            {SERVICE_GROUPS.map((group) => (
              <li key={group.id}>
                <a href={`#${group.id}`} className="link inline-block py-2.5">
                  {group.title}
                </a>
              </li>
            ))}
          </ul>
        </nav>
      </PageHead>

      {SERVICE_GROUPS.map((group, n) => {
        const photo = SERVICE_PHOTOS.get(group.id);
        const flipped = n % 2 === 1;
        return (
          <section
            key={group.id}
            id={group.id}
            aria-labelledby={`${group.id}-title`}
            className={`scroll-mt-16 ${flipped ? "field-dark" : "field-light"} ${n % 4 > 1 ? "field-turn" : ""}`}
          >
            <div className="wrap sect grid gap-10 lg:grid-cols-12 lg:gap-16">
              <div className={`lg:col-span-5 ${flipped ? "lg:order-2" : ""}`}>
                <h2 id={`${group.id}-title`} className="font-display text-heading">
                  {group.title}
                </h2>
                <p className="mt-5 max-w-[56ch] text-body text-soft">{group.summary}</p>
                <div className="mt-7">
                  {group.id === "emergency" ? (
                    <a href={PHONE_HREF} className="btn-primary">
                      Phone {PHONE_DISPLAY}
                    </a>
                  ) : (
                    <Link href="/inquire" className="btn-outline">
                      Ask for a quote
                    </Link>
                  )}
                </div>
                {photo && (
                  <div className="surface relative mt-10 aspect-[4/3] overflow-hidden">
                    <Image
                      src={photo.src}
                      alt={photo.alt}
                      fill
                      sizes="(min-width: 1024px) 40vw, 100vw"
                      className="object-cover"
                    />
                  </div>
                )}
              </div>

              <div className="lg:col-span-7">
                <h3 className="font-display text-title">What it includes</h3>
                <ul className="mt-3 border-b border-line">
                  {group.includes.map((item) => (
                    <li key={item} className="border-t border-line py-3.5 text-body">
                      {item}
                    </li>
                  ))}
                </ul>

                <div className="surface mt-10 p-7 sm:p-8">
                  <h3 className="font-display text-title">How it runs</h3>
                  <ol className="mt-4 space-y-4">
                    {group.howItRuns.map((step, index) => (
                      <li key={step} className="grid grid-cols-[28px_minmax(0,1fr)] text-body">
                        <span className="font-display font-[680] tabular-nums text-accent">{index + 1}</span>
                        <span className="text-soft">{step}</span>
                      </li>
                    ))}
                  </ol>
                </div>
              </div>
            </div>
          </section>
        );
      })}

      <section className="field-brand" aria-labelledby="unsure-title">
        <div className="wrap flex flex-col gap-8 py-16 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <h2 id="unsure-title" className="font-display text-heading">
              Not sure which one you need?
            </h2>
            <p className="mt-3 text-body font-medium">
              Describe the problem and we will tell you what it needs.
            </p>
          </div>
          <div className="flex flex-shrink-0 flex-col gap-3 sm:flex-row">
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
