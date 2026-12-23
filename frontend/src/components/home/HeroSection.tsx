import Link from "next/link";

import OpenHouse from "@/components/art/OpenHouse";
import { AREAS, HOURS, PHONE_DISPLAY, PHONE_HREF, SINCE } from "@/lib/company";

/**
 * The opening: what the company does, for whom, and the house from its logo with
 * the front wall off (see components/art/OpenHouse.tsx for the idea).
 *
 * The stock photograph that used to sit behind the headline is gone. It could
 * have belonged to any electrician; the picture here cannot. Photographs of the
 * kinds of work are further down, in the carousel and on /services and /gallery.
 *
 * Still true from earlier versions, so nobody restores them: no load-shedding
 * widget (it would call the visitor's own machine), and no "instant quote" (a
 * person answers the form).
 *
 * "SANS 10142 certified" and "Fully insured" left the opening. The first is a
 * wiring code, not something a company is certified to; the site now says work is
 * done to it. Both claims are on the owner's list to confirm.
 */
export default function HeroSection() {
  return (
    <section className="field-dark overflow-hidden" aria-labelledby="hero-title">
      <div className="wrap grid items-center gap-10 pb-12 pt-10 sm:pt-14 lg:grid-cols-[minmax(0,6fr)_minmax(0,7fr)] lg:gap-6 lg:pb-16 lg:pt-16">
        <div>
          <h1 id="hero-title" className="max-w-[15ch] font-display text-display">
            We keep your cold room cold and your power on.
          </h1>
          <p className="mt-6 max-w-[54ch] text-body text-soft">
            We install and repair cold rooms, refrigeration, wiring, distribution boards and air
            conditioning for shops, offices, homes and industrial sites across {AREAS}. We have been
            doing it since {SINCE}.
          </p>

          {/* Phoning comes first: it is what most people want, and the only
              action that works at once. */}
          <div className="mt-8 flex flex-col gap-3 sm:flex-row">
            <a href={PHONE_HREF} className="btn-primary">
              Phone {PHONE_DISPLAY}
            </a>
            <Link href="/inquire" className="btn-outline">
              Ask for a quote
            </Link>
          </div>
          <p className="mt-6 max-w-[46ch] text-body font-medium text-fg">
            You see the quote before any work starts.
          </p>
          <p className="mt-1 text-small text-soft">{HOURS}</p>
        </div>

        <div className="house-open -mx-3 sm:mx-0 lg:-mr-8">
          <OpenHouse className="h-auto w-full" />
        </div>
      </div>
    </section>
  );
}
