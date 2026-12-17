import Image from "next/image";
import Link from "next/link";

import {
  AREAS,
  HOURS,
  HOURS_LINES,
  PHONE_DISPLAY,
  PHONE_HREF,
  SINCE,
  WHAT_WE_DO,
} from "@/lib/company";
import { PHOTOS } from "@/lib/photos";
import { SERVICE_GROUPS } from "@/lib/services";

/**
 * Landing hero — presentational only.
 *
 * WHAT CHANGED, AND WHY
 *
 * The previous hero led with "Engineering Reliability." over a pull-quote and a
 * line about "AI-assisted quoting... and a 24/7 emergency task force". Three
 * problems, in order of seriousness:
 *
 *  1. It mounted LoadSheddingWidget, which fetches
 *     NEXT_PUBLIC_LOADSHEDDING_API_URL || "http://localhost:8002" straight from
 *     the browser. In the deployed static export that env var is unset, so
 *     every visitor's browser would have called THEIR OWN machine; and the
 *     server's CSP allows connect-src 'self' and the Manager API only, so even
 *     a correct URL would be blocked. The widget could only ever have shown an
 *     error. It is gone from the public build.
 *  2. "Get an Instant Quote" is no longer true. The form sends an enquiry a
 *     person answers.
 *  3. A visitor on a phone had to scroll past a badge, a headline, a
 *     pull-quote and a paragraph before reaching either call to action. Most
 *     arrive on a phone, on mobile data, wanting the number.
 *
 * The background photograph is back, for a reason the owner put well: a trades
 * site with no pictures reads as generated and convinces nobody. It is a
 * representative stock image from lib/photos.ts — viewed by eye, unlike the old
 * one — served at the width each screen needs through src/lib/image-loader.ts,
 * so it no longer costs a phone a 1920px download. It is decorative (alt=""),
 * and the footer discloses that photos are stock until real ones are added.
 *
 * LAYOUT PATTERNS borrowed from a reference site the owner pointed to: one
 * phrase of the headline in the accent colour, a tick-mark trust row under the
 * actions, and a strong panel on the right on desktop. The reference sells
 * templates, so nothing was copied — no code, images or text. Its frosted-glass
 * panels and heavy animation were left out: the brief rules both out.
 *
 * The right-hand panel is information, not decoration — phone, hours, areas and
 * services, all from lib/company.ts and lib/services.ts. It shows from the lg
 * breakpoint; on a phone the sticky call button does that job.
 *
 * "Since 2011" is the company's own claim, from its live site's copy.
 */

const CREDENTIALS = ["SANS 10142 certified", "Fully insured", "Emergency call-outs 24/7"];

function Tick() {
  return (
    <svg
      aria-hidden="true"
      className="h-4 w-4 flex-shrink-0 text-brand-400"
      viewBox="0 0 20 20"
      fill="currentColor"
    >
      <path
        fillRule="evenodd"
        d="M16.704 5.29a1 1 0 0 1 .006 1.414l-7.25 7.3a1 1 0 0 1-1.42.003L3.29 9.26a1 1 0 1 1 1.42-1.408l4.04 4.075 6.54-6.585a1 1 0 0 1 1.414-.006Z"
        clipRule="evenodd"
      />
    </svg>
  );
}

export default function HeroSection() {
  return (
    <section className="relative overflow-hidden border-b border-industrial-800">
      {/* Background photograph. Representative stock (lib/photos.ts) until the
          company's own photos are added; disclosed in the footer. The overlay is
          heavy on purpose: every line of text sits on charcoal, so gold and white
          keep their contrast whatever the photo does underneath. */}
      <div className="absolute inset-0" aria-hidden="true">
        <Image
          src={PHOTOS.distributionBoard.src}
          alt=""
          fill
          priority
          sizes="100vw"
          className="object-cover"
        />
        <div className="absolute inset-0 bg-gradient-to-b from-industrial-950/85 via-industrial-950/90 to-industrial-950 lg:bg-gradient-to-r lg:from-industrial-950 lg:via-industrial-950/90 lg:to-industrial-950/55" />
      </div>

      {/* Padding, not min-h-screen: at 375x812 both actions sit above the fold. */}
      <div className="relative mx-auto grid w-full max-w-6xl items-center gap-12 px-4 pb-14 pt-28 sm:px-6 sm:pb-20 sm:pt-32 lg:grid-cols-12 lg:gap-16 lg:px-8 lg:pb-24">
        <div className="lg:col-span-7">
          <p className="text-sm font-medium text-brand-400">
            Electrical &amp; refrigeration contractors · {AREAS}
          </p>

          <h1 className="mt-4 font-display text-4xl font-extrabold leading-[1.05] tracking-tight text-white sm:text-5xl lg:text-6xl">
            Cold rooms and electrical work,{" "}
            <span className="text-brand-400">done properly.</span>
          </h1>

          <p className="mt-5 max-w-xl text-lg leading-relaxed text-industrial-300">
            {WHAT_WE_DO} Working across {AREAS} since {SINCE}.
          </p>

          {/* Phoning comes first: it is what most people want, and the only
              action that works instantly. */}
          <div className="mt-8 flex flex-col gap-3 sm:flex-row sm:items-center">
            <a href={PHONE_HREF} className="btn-primary text-base">
              Phone {PHONE_DISPLAY}
            </a>
            <Link href="/inquire" className="btn-outline text-base">
              Request a quote
            </Link>
          </div>

          <p className="mt-4 text-sm text-industrial-400 lg:hidden">{HOURS}</p>

          <ul className="mt-8 flex flex-wrap gap-x-6 gap-y-3 text-sm text-industrial-300">
            {CREDENTIALS.map((item) => (
              <li key={item} className="flex items-center gap-2">
                <Tick />
                {item}
              </li>
            ))}
          </ul>
        </div>

        <aside
          aria-label="Contact and services at a glance"
          className="hidden rounded-2xl border border-industrial-800 border-t-brand-500 bg-industrial-900 p-7 shadow-2xl shadow-black/40 lg:col-span-5 lg:block lg:border-t-2"
        >
          <p className="text-sm font-semibold uppercase tracking-wider text-industrial-400">
            Need someone?
          </p>
          <a
            href={PHONE_HREF}
            className="mt-2 block font-display text-3xl font-extrabold tracking-tight text-white hover:text-brand-400"
          >
            {PHONE_DISPLAY}
          </a>

          <dl className="mt-6 space-y-2 border-t border-industrial-800 pt-5 text-sm">
            {HOURS_LINES.map((line) => (
              <div key={line.days} className="flex justify-between gap-4">
                <dt className="text-industrial-400">{line.days}</dt>
                <dd className="text-right text-industrial-100">{line.time}</dd>
              </div>
            ))}
          </dl>

          <div className="mt-6 border-t border-industrial-800 pt-5">
            <p className="text-sm font-semibold uppercase tracking-wider text-industrial-400">
              What we do
            </p>
            <ul className="mt-3 space-y-2">
              {SERVICE_GROUPS.map((group) => (
                <li key={group.id}>
                  <Link
                    href={`/services#${group.id}`}
                    className="group flex items-center justify-between text-industrial-200 hover:text-white"
                  >
                    {group.title}
                    <span aria-hidden="true" className="text-industrial-600 group-hover:text-brand-400">
                      →
                    </span>
                  </Link>
                </li>
              ))}
            </ul>
          </div>
        </aside>
      </div>
    </section>
  );
}
