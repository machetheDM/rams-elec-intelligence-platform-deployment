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
    <footer className="border-t border-industrial-800 bg-industrial-950">
      <div className="mx-auto max-w-6xl px-4 py-14 sm:px-6 lg:px-8">
        <div className="grid gap-10 sm:grid-cols-2 lg:grid-cols-4">
          <div>
            <Link href="/" className="inline-flex" aria-label="Rams @Elec — home">
              <Logo className="h-9 w-auto" />
            </Link>
            <p className="mt-4 text-sm leading-relaxed text-industrial-400">
              Electrical and refrigeration contractors in {AREAS}, since {SINCE}.
            </p>
          </div>

          <div>
            <h2 className="text-sm font-semibold uppercase tracking-wider text-white">Services</h2>
            <ul className="mt-4 space-y-2.5">
              {SERVICE_GROUPS.map((group) => (
                <li key={group.id}>
                  <Link
                    href={`/services#${group.id}`}
                    className="text-sm text-industrial-400 transition-colors hover:text-white"
                  >
                    {group.title}
                  </Link>
                </li>
              ))}
            </ul>
          </div>

          <div>
            <h2 className="text-sm font-semibold uppercase tracking-wider text-white">Contact</h2>
            <ul className="mt-4 space-y-2.5 text-sm text-industrial-400">
              <li>
                <a href={PHONE_HREF} className="transition-colors hover:text-white">
                  {PHONE_DISPLAY}
                </a>
              </li>
              <li>
                <a href={EMAIL_HREF} className="break-all transition-colors hover:text-white">
                  {EMAIL}
                </a>
              </li>
              <li>
                <address className="not-italic">
                  {ADDRESS_LINES.map((line) => (
                    <span key={line} className="block">
                      {line}
                    </span>
                  ))}
                </address>
              </li>
            </ul>
          </div>

          <div>
            <h2 className="text-sm font-semibold uppercase tracking-wider text-white">Hours</h2>
            <ul className="mt-4 space-y-2.5 text-sm text-industrial-400">
              {HOURS_LINES.map((line) => (
                <li key={line.days}>
                  <span className="text-industrial-300">{line.days}</span> · {line.time}
                </li>
              ))}
            </ul>
            <Link href="/inquire" className="btn-primary mt-6 w-full !py-2.5 text-sm">
              Request a quote
            </Link>
          </div>
        </div>

        <div className="mt-12 flex flex-col gap-2 border-t border-industrial-800 pt-6 text-xs text-industrial-500 sm:flex-row sm:justify-between">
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
