import Link from "next/link";

import { AREAS, SINCE } from "@/lib/company";

/**
 * About — company history and credentials.
 *
 * SOURCE: the live ramsatelec.com "About" section, as previously replicated in
 * this file. The facts are kept; the wording is plainer.
 *
 * Removed, with reasons:
 *   - "AI · Powered quoting" stat. The public site does not quote by AI; the
 *     enquiry form sends the request to a person.
 *   - "8 service zones" stat. It was a count of the area list below, shown twice.
 *   - "Exceeding national safety regulations". "Exceeding" is unmeasurable;
 *     "to" the regulations is the claim that can be checked.
 *   - The stock photograph of an electrician. It implied work the company may
 *     not have done, and it was the heaviest element in the section.
 *
 * Now the page's one brand-coloured section, because what the company promises is
 * the thing it most wants remembered. Each line below was already on the site:
 * this file's own pillars, ProcessSection, or lib/services.ts. The three-box
 * "facts" panel repeated the same words and is gone.
 *
 * The area list and "Master licensed" are the company's own claims from its
 * live site and are kept as they were stated.
 */

const SERVICE_AREAS = [
  "Sandton",
  "Midrand",
  "Centurion",
  "Pretoria East",
  "Soweto",
  "Mokopane",
  "Bela-Bela",
];

const PROMISES = [
  "You see the quote before any work starts.",
  "Every installation is done to the national safety regulations, SANS 10142, and tested before we hand it over.",
  "You get a certificate of compliance where one applies.",
  "Emergency call-outs are available every day of the year.",
  "We are master licensed and fully insured, and we document the work.",
];

export default function AboutSection() {
  return (
    <section id="about" className="field-brand scroll-mt-16" aria-labelledby="about-title">
      <div className="wrap sect grid gap-12 lg:grid-cols-[minmax(0,6fr)_minmax(0,6fr)] lg:gap-20">
        <div>
          <h2 id="about-title" className="max-w-[15ch] font-display text-heading">
            What you can hold us to
          </h2>
          <p className="mt-6 max-w-[56ch] text-body font-medium">
            Rams @Elec has installed and repaired refrigeration and electrical systems across {AREAS}{" "}
            since {SINCE}, for shops, warehouses, offices, homes and industrial sites.
          </p>
          <p className="mt-4 max-w-[56ch] text-body font-medium">
            We are based in Polokwane Mankweng and send teams to {SERVICE_AREAS.slice(0, -1).join(", ")}{" "}
            and {SERVICE_AREAS[SERVICE_AREAS.length - 1]}.
          </p>
          <Link href="/gallery" className="btn-outline mt-8">
            See the work we do
          </Link>
        </div>

        <ul className="border-b border-line">
          {PROMISES.map((promise) => (
            <li key={promise} className="flex gap-4 border-t border-line py-5">
              <svg aria-hidden="true" viewBox="0 0 24 24" className="mt-0.5 h-6 w-6 flex-shrink-0 text-tick">
                <path d="M4 12.5 9.5 18 20 6.5" fill="none" stroke="currentColor" strokeWidth="3.2" strokeLinecap="round" strokeLinejoin="round" />
              </svg>
              <span className="font-display text-title">{promise}</span>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
