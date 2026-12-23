import Link from "next/link";

import Logo from "./Logo";
import {
  ADDRESS_LINES,
  AREAS,
  EMAIL,
  EMAIL_HREF,
  HOURS_LINES,
  PHONE_DISPLAY,
  PHONE_HREF,
  SINCE,
} from "@/lib/company";
import { HAS_REPRESENTATIVE_PHOTOS } from "@/lib/photos";
import { SERVICE_GROUPS } from "@/lib/services";

/**
 * Site footer.
 *
 * Every contact value comes from lib/company.ts and every service from
 * lib/services.ts. The address and hours used to be typed in here.
 *
 * Removed, with reasons:
 *   - "Get Free Quote". Nothing in the repository records that quotes are free;
 *     it is now "Request a quote".
 *   - "Powered by AI Intelligence Platform". The public site has no AI feature.
 *   - "Electrical Grid Management", a service the company does not list.
 */
export default function Footer() {
  const year = new Date().getFullYear();

  return (
    <footer className="field-dark field-turn">
      <div className="wrap pb-28 pt-16 lg:pb-10">
        <div className="grid gap-x-10 gap-y-10 sm:grid-cols-2 lg:grid-cols-[minmax(0,5fr)_minmax(0,4fr)_minmax(0,3fr)]">
          <div>
            <Link href="/" className="inline-flex min-h-11 items-center" aria-label="Rams @Elec — home">
              <Logo className="h-11 w-auto" />
            </Link>
            <p className="mt-5 max-w-[34ch] text-body text-soft">
              Electrical and refrigeration contractors in {AREAS}, since {SINCE}.
            </p>
            <Link href="/inquire" className="btn-outline mt-6">
              Ask for a quote
            </Link>
          </div>

          <nav aria-label="Services">
            <h2 className="font-display text-title">Services</h2>
            <ul className="mt-3">
              {SERVICE_GROUPS.map((group) => (
                <li key={group.id}>
                  <Link
                    href={`/services#${group.id}`}
                    className="inline-block py-2.5 text-body text-soft underline-offset-4 hover:text-fg hover:underline"
                  >
                    {group.title}
                  </Link>
                </li>
              ))}
            </ul>
          </nav>

          <div>
            <h2 className="font-display text-title">Contact</h2>
            <ul className="mt-3 text-body text-soft">
              <li>
                <a href={PHONE_HREF} className="inline-block py-2.5 underline-offset-4 hover:text-fg hover:underline">
                  {PHONE_DISPLAY}
                </a>
              </li>
              <li>
                <a
                  href={EMAIL_HREF}
                  className="inline-block break-all py-2.5 underline-offset-4 hover:text-fg hover:underline"
                >
                  {EMAIL}
                </a>
              </li>
              <li className="py-2">
                <address className="not-italic">
                  {ADDRESS_LINES.map((line) => (
                    <span key={line} className="block">
                      {line}
                    </span>
                  ))}
                </address>
              </li>
              {HOURS_LINES.map((line) => (
                <li key={line.days}>
                  {line.days}: {line.time}
                </li>
              ))}
            </ul>
          </div>
        </div>

        <div className="mt-12 flex flex-col gap-2 border-t border-line pt-6 text-fine text-soft sm:flex-row sm:justify-between">
          <span>© {year} Rams @Elec</span>
          {/* Shown only while any photo on the site is a stock stand-in
              (lib/photos.ts). It disappears by itself once real photos replace
              them — no one has to remember to remove it. */}
          {HAS_REPRESENTATIVE_PHOTOS && (
            <span>Photos on this site are representative stock images.</span>
          )}
        </div>
      </div>
    </footer>
  );
}
