import Link from "next/link";

import CookieSettings from "@/components/consent/CookieSettings";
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

import Logo from "./Logo";

/**
 * Site footer: the whole site on one screen, the way in for anyone who scrolled past it.
 *
 * Every contact value comes from lib/company.ts and every service from lib/services.ts.
 *
 * Still true from earlier versions, so nobody restores them: no "free" quote (nothing
 * records that quotes are free), no "Powered by AI", and no social links or registration
 * numbers until the owner supplies them.
 */
const COMPANY = [
  { href: "/gallery", label: "The work we do" },
  { href: "/areas", label: "Where we work" },
  { href: "/#how-it-works", label: "How a job goes" },
  { href: "/questions", label: "Questions and answers" },
  { href: "/#about", label: "About us" },
];
const SMALL_PRINT = [
  { href: "/privacy", label: "Privacy and cookies" },
  { href: "/terms", label: "Terms of use" },
  { href: "/accessibility", label: "Accessibility" },
];
const LINK = "inline-block py-[9px] text-body text-soft underline-offset-4 hover:text-fg hover:underline";

export default function Footer() {
  const year = new Date().getFullYear();

  return (
    <footer className="field-dark field-turn">
      <div className="wrap pb-28 pt-16 lg:pb-10">
        <div className="grid gap-x-10 gap-y-10 sm:grid-cols-2 lg:grid-cols-[minmax(0,4fr)_minmax(0,3fr)_minmax(0,2.4fr)_minmax(0,3fr)]">
          <div>
            <Link href="/" className="inline-flex min-h-11 items-center" aria-label="Rams @Elec — home">
              <Logo className="h-11 w-auto" />
            </Link>
            <p className="mt-5 max-w-[23rem] text-body text-soft">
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
                  <Link href={`/services/${group.id}`} className={LINK}>
                    {group.title}
                  </Link>
                </li>
              ))}
            </ul>
          </nav>

          <nav aria-label="Company">
            <h2 className="font-display text-title">Company</h2>
            <ul className="mt-3">
              {COMPANY.map((link) => (
                <li key={link.href}>
                  <Link href={link.href} className={LINK}>
                    {link.label}
                  </Link>
                </li>
              ))}
            </ul>
          </nav>

          <div>
            <h2 className="font-display text-title">Contact</h2>
            <ul className="mt-3 text-body text-soft">
              <li>
                <a href={PHONE_HREF} className={LINK}>
                  {PHONE_DISPLAY}
                </a>
              </li>
              <li>
                <a href={EMAIL_HREF} className={LINK}>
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

        <div className="mt-12 flex flex-col gap-x-10 gap-y-4 border-t border-line pt-6 text-fine text-soft lg:flex-row lg:items-center lg:justify-between">
          <ul className="flex flex-wrap gap-x-6 gap-y-1">
            {SMALL_PRINT.map((link) => (
              <li key={link.href}>
                <Link href={link.href} className="inline-block py-2.5 underline-offset-4 hover:text-fg hover:underline">
                  {link.label}
                </Link>
              </li>
            ))}
            <li>
              <CookieSettings className="inline-block py-2.5 underline-offset-4 hover:text-fg hover:underline" />
            </li>
          </ul>
          <a href="#top" className="link self-start py-2.5 lg:self-auto">
            Back to the top
          </a>
        </div>
        <div className="mt-2 flex flex-col gap-x-10 gap-y-1 text-fine text-soft sm:flex-row sm:justify-between">
          <span>© {year} Rams @Elec</span>
          {/* Shown only while a photo on the site is a stock stand-in (lib/photos.ts). */}
          {HAS_REPRESENTATIVE_PHOTOS && <span>Photos on this site are representative stock images.</span>}
        </div>
      </div>
    </footer>
  );
}
