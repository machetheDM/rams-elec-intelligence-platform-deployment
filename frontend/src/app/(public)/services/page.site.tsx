import Link from "next/link";

import Machine from "@/components/art/Machine";
import CallBand from "@/components/layout/CallBand";
import PageHead from "@/components/layout/PageHead";
import { CUSTOMERS } from "@/lib/customers";
import { SERVICE_PICTURES } from "@/lib/equipment";
import { SERVICE_GROUPS } from "@/lib/services";
import { shareAs } from "@/lib/share";

/**
 * Services: all six, then the same work sorted by who asks for it. Each service has its own
 * page with the detail (./[service]).
 *
 * Every machine puts itself together as the page is scrolled. This page is where people
 * see that best, and they missed it at once when the machines stood still here (29 December
 * 2026), so the build fails if one is gone (scripts/build-site.mjs).
 *
 * REMOVED ON PURPOSE, and not to be restored without a source: twelve price ranges and
 * response times ("1 hour", "Same day") with no rate card behind them, and a process that
 * described AI quoting the public site does not do.
 */
export const metadata = {
  title: "Services",
  description:
    "Cold rooms and refrigeration, electrical installations and certificates of compliance, air conditioning, backup power, commercial kitchen equipment and emergency call-outs.",
  alternates: { canonical: "/services" },
  ...shareAs("services", "What Rams @Elec does, and who for"),
};

export default function ServicesPage() {
  return (
    <>
      <PageHead title="What we do, and who we do it for" trail={[{ name: "Services", href: "/services" }]}>
        <p>
          Refrigeration and electrical work under one roof, from a home’s distribution board to an
          industrial chiller. Every job is quoted in writing before work starts.
        </p>
      </PageHead>

      <section className="field-light" aria-label="Our services">
        <ul className="wrap grid gap-6 py-16 sm:grid-cols-2 lg:gap-8 lg:py-24">
          {SERVICE_GROUPS.map((group) => (
            // The id: until December 2026 every service was a part of this page, and links to it are out there.
            <li key={group.id} id={group.id} className="flex scroll-mt-28">
              <Link href={`/services/${group.id}`} className="surface card-link flex w-full flex-col">
                <div className="pane build-panel m-3 h-[300px] p-5 [--tall:260px] lg:h-[400px] lg:[--tall:350px]">
                  <Machine art={SERVICE_PICTURES.get(group.id)?.art ?? "bakkie"} half />
                </div>
                <span className="flex flex-1 flex-col px-7 pb-7 pt-3">
                  <strong className="font-display text-title">{group.title}</strong>
                  <span className="mt-2 text-body text-soft">{group.summary}</span>
                  <span className="link mt-auto self-start pt-5">What it includes</span>
                </span>
              </Link>
            </li>
          ))}
        </ul>
      </section>

      <section className="field-dark field-turn" aria-labelledby="who-title">
        <div className="wrap sect">
          <div className="opening">
            <h2 id="who-title" className="max-w-[17ch] font-display text-heading">
              Start from what you look after
            </h2>
            <p className="max-w-[35rem] text-body text-soft">
              The same six services, put in the order each kind of customer asks for them.
            </p>
          </div>
          <ul className="mt-12 grid gap-x-10 gap-y-12 sm:grid-cols-2 lg:grid-cols-3">
            {CUSTOMERS.map((customer) => (
              <li key={customer.id} className="border-t-2 border-accent pt-5">
                <h3 className="font-display text-title">{customer.title}</h3>
                <ul className="mt-3">
                  {customer.needs.map((need) => (
                    <li key={need.what} className="border-b border-line">
                      <Link
                        href={`/services/${need.service}`}
                        className="block py-3 text-body text-soft underline-offset-4 hover:text-fg hover:underline"
                      >
                        {need.what}
                      </Link>
                    </li>
                  ))}
                </ul>
              </li>
            ))}
          </ul>
        </div>
      </section>

      <CallBand title="Not sure which one you need?" words="Describe the problem and we will tell you what it needs." />
    </>
  );
}
