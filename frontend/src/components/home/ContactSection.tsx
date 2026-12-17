import Link from "next/link";

import {
  ADDRESS_LINES,
  EMAIL,
  EMAIL_HREF,
  HOURS_LINES,
  PHONE_DISPLAY,
  PHONE_HREF,
} from "@/lib/company";

/**
 * Contact — anchored by id="contact" for the nav.
 *
 * Every value comes from lib/company.ts. The address and hours used to be typed
 * in here and again in the Footer; the Footer and this file agreed with each
 * other but not with company.ts, which had dropped the weekend hours.
 *
 * Removed: a grey "map placeholder" box (a map that is not there), "Our
 * standalone inquiry portal is now live" (it is not live), and "Replies within
 * 24 hours" (a promise nothing in the repository records the company making).
 */
export default function ContactSection() {
  return (
    <section id="contact" className="bg-industrial-900/40">
      <div className="mx-auto grid max-w-6xl gap-12 px-4 py-20 sm:px-6 lg:grid-cols-12 lg:gap-16 lg:px-8 lg:py-28">
        <div className="lg:col-span-5">
          <h2 className="font-display text-3xl font-bold tracking-tight text-white sm:text-4xl">
            Get in touch
          </h2>
          <p className="mt-4 text-lg leading-relaxed text-industrial-300">
            Phone for anything urgent. For everything else, phone or send an enquiry and we will
            come back to you.
          </p>
          <div className="mt-8 flex flex-col gap-3 sm:flex-row">
            <a href={PHONE_HREF} className="btn-primary">
              Phone {PHONE_DISPLAY}
            </a>
            <Link href="/inquire" className="btn-outline">
              Send an enquiry
            </Link>
          </div>
        </div>

        <dl className="grid gap-8 sm:grid-cols-2 lg:col-span-7">
          <div>
            <dt className="text-sm font-semibold uppercase tracking-wider text-industrial-400">
              Phone
            </dt>
            <dd className="mt-2">
              <a href={PHONE_HREF} className="text-lg font-semibold text-white hover:text-brand-400">
                {PHONE_DISPLAY}
              </a>
              <p className="mt-1 text-industrial-400">Emergencies 24/7</p>
            </dd>
          </div>

          <div>
            <dt className="text-sm font-semibold uppercase tracking-wider text-industrial-400">
              Email
            </dt>
            <dd className="mt-2">
              <a
                href={EMAIL_HREF}
                className="break-all text-lg font-semibold text-white hover:text-brand-400"
              >
                {EMAIL}
              </a>
            </dd>
          </div>

          <div>
            <dt className="text-sm font-semibold uppercase tracking-wider text-industrial-400">
              Address
            </dt>
            <dd className="mt-2 text-industrial-200">
              <address className="not-italic leading-relaxed">
                {ADDRESS_LINES.map((line) => (
                  <span key={line} className="block">
                    {line}
                  </span>
                ))}
              </address>
            </dd>
          </div>

          <div>
            <dt className="text-sm font-semibold uppercase tracking-wider text-industrial-400">
              Hours
            </dt>
            <dd className="mt-2">
              <ul className="space-y-1 text-industrial-200">
                {HOURS_LINES.map((line) => (
                  <li key={line.days} className="flex justify-between gap-4 sm:block">
                    <span className="text-industrial-400">{line.days}</span>{" "}
                    <span>{line.time}</span>
                  </li>
                ))}
              </ul>
            </dd>
          </div>
        </dl>
      </div>
    </section>
  );
}
