import Link from "next/link";

import Art from "@/components/art/Art";
import CallBand from "@/components/layout/CallBand";
import PageHead from "@/components/layout/PageHead";
import { CUSTOMERS } from "@/lib/customers";
import { SERVICE_PICTURES } from "@/lib/equipment";
import { SERVICE_GROUPS } from "@/lib/services";
import { shareAs } from "@/lib/share";

/**
 * Services: all six side by side, then the same work sorted by who asks for it. Each
 * service has its own page with the detail (./[service]).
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
        <ul className="wrap grid gap-6 py-16 sm:grid-cols-2 lg:grid-cols-3 lg:py-24">
          {SERVICE_GROUPS.map((group) => (
            <li key={group.id} className="flex">
              <Link href={`/services/${group.id}`} className="surface card-link flex w-full flex-col">
                <span className="pane m-3 grid h-[220px] place-items-center p-5">
                  <Art name={SERVICE_PICTURES.get(group.id)?.art ?? "bakkie"} className="h-[180px] w-auto max-w-full object-contain" />
                </span>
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
