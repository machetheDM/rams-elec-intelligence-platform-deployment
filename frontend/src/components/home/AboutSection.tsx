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

const FACTS = [
  { label: "Working since", value: String(SINCE) },
  { label: "Standard", value: "SANS 10142" },
  { label: "Emergencies", value: "24/7" },
];

const PILLARS = [
  { title: "SANS compliant", body: "Every installation is done to the national safety regulations." },
  { title: "Local teams", body: `Teams based across ${AREAS}.` },
  { title: "Emergency call-outs", body: "Available 24/7, every day of the year." },
  { title: "Master licensed", body: "Fully insured, with the work documented." },
];

export default function AboutSection() {
  return (
    <section id="about" className="border-b border-industrial-800">
      <div className="mx-auto grid max-w-6xl gap-12 px-4 py-20 sm:px-6 lg:grid-cols-12 lg:gap-16 lg:px-8 lg:py-28">
        <div className="lg:col-span-7">
          <h2 className="font-display text-3xl font-bold tracking-tight text-white sm:text-4xl">
            About Rams @Elec
          </h2>
          <p className="mt-5 text-lg leading-relaxed text-industrial-300">
            We have installed and repaired refrigeration and electrical systems across {AREAS}{" "}
            since {SINCE} — for shops, warehouses, offices, homes and industrial sites.
          </p>
          <p className="mt-4 leading-relaxed text-industrial-400">
            We are based in Polokwane Mankweng and send teams to {SERVICE_AREAS.slice(0, -1).join(", ")}{" "}
            and {SERVICE_AREAS[SERVICE_AREAS.length - 1]}.
          </p>

          <dl className="mt-10 grid gap-x-8 gap-y-6 sm:grid-cols-2">
            {PILLARS.map((pillar) => (
              <div key={pillar.title} className="border-l-2 border-brand-500 pl-4">
                <dt className="font-semibold text-white">{pillar.title}</dt>
                <dd className="mt-1 text-industrial-400">{pillar.body}</dd>
              </div>
            ))}
          </dl>

          <div className="mt-10 flex flex-wrap gap-3">
            <Link href="/gallery" className="btn-outline text-sm">
              See the work we do
            </Link>
            <Link href="/inquire" className="btn-primary text-sm">
              Request a quote
            </Link>
          </div>
        </div>

        <dl className="grid content-start gap-px self-start overflow-hidden rounded-xl border border-industrial-800 bg-industrial-800 lg:col-span-5">
          {FACTS.map((fact) => (
            <div key={fact.label} className="bg-industrial-900 px-6 py-6">
              <dt className="text-sm text-industrial-400">{fact.label}</dt>
              <dd className="mt-1 font-display text-3xl font-extrabold tabular-nums tracking-tight text-white">
                {fact.value}
              </dd>
            </div>
          ))}
        </dl>
      </div>
    </section>
  );
}
