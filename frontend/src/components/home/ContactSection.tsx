import Link from "next/link";

import OpenNow from "@/components/layout/OpenNow";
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
    <section id="contact" className="field-light scroll-mt-16" aria-labelledby="contact-title">
      <div className="wrap sect grid gap-12 lg:grid-cols-[minmax(0,7fr)_minmax(0,5fr)] lg:gap-20">
        <div>
          <h2 id="contact-title" className="max-w-[17ch] font-display text-heading">
            Tell us what has stopped working
          </h2>
          <p className="mt-5 max-w-[35rem] text-body text-soft">
            Phone for anything urgent. For everything else, phone or send an enquiry and we will come
            back to you.
          </p>
          <a
            href={PHONE_HREF}
            className="mt-8 inline-block whitespace-nowrap py-2 font-display text-[clamp(32px,5.4vw,68px)] font-[680] leading-none tracking-[-0.04em] text-fg underline decoration-[color:var(--brand)] decoration-[5px] underline-offset-[10px] hover:decoration-[9px]"
          >
            {PHONE_DISPLAY}
          </a>
          <div className="mt-9">
            <Link href="/inquire" className="btn-primary">
              Ask for a quote
            </Link>
            <a href="/rams-elec.vcf" download className="link ml-6 inline-block py-3 text-body">
              Save our number
            </a>
          </div>
        </div>

        <dl className="surface self-start p-7 text-body sm:p-8">
          <div>
            <dt className="flex flex-wrap items-baseline justify-between gap-x-4 font-semibold">
              Hours <OpenNow instead="" className="text-small font-medium text-soft" />
            </dt>
            <dd className="mt-1">
              <ul className="text-soft">
                {HOURS_LINES.map((line) => (
                  <li key={line.days} className="flex justify-between gap-4">
                    <span>{line.days}</span> <span className="text-right">{line.time}</span>
                  </li>
                ))}
              </ul>
            </dd>
          </div>
          <div className="mt-5 border-t border-line pt-5">
            <dt className="font-semibold">Email</dt>
            <dd className="mt-1">
              <a href={EMAIL_HREF} className="link inline-block py-2.5">
                {EMAIL}
              </a>
            </dd>
          </div>
          <div className="mt-5 border-t border-line pt-5">
            <dt className="font-semibold">Address</dt>
            <dd className="mt-1 text-soft">
              <address className="not-italic">
                {ADDRESS_LINES.map((line) => (
                  <span key={line} className="block">
                    {line}
                  </span>
                ))}
              </address>
            </dd>
          </div>
        </dl>
      </div>
    </section>
  );
}
