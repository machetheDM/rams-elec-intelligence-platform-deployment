import type { ReactNode } from "react";
import Link from "next/link";

import Art from "@/components/art/Art";
import { SERVICE_PICTURES } from "@/lib/equipment";
import { SERVICE_GROUPS } from "@/lib/services";

/**
 * Home page services: three get a large picture and a paragraph, the other three a row.
 *
 * Not three equal cards: cold rooms lead the headline, so that card is the large one.
 *
 * Titles and summaries come from lib/services.ts, the same source /services uses.
 */
const DRAWN: ReadonlyArray<{ id: string; art: ReactNode }> = [
  { id: "refrigeration", art: <Art name="chiller" className="mx-auto h-auto w-full max-w-[620px]" /> },
  { id: "electrical", art: <Art name="board" className="mx-auto h-auto w-full max-w-[280px]" /> },
  { id: "hvac", art: <Art name="aircon" className="mx-auto h-auto w-full max-w-[280px]" /> },
];

export default function ServicesOverview() {
  const cards = DRAWN.flatMap(({ id, art }) => {
    const group = SERVICE_GROUPS.find((g) => g.id === id);
    return group ? [{ group, art }] : [];
  });

  return (
    <section id="services" className="field-light" aria-labelledby="services-title">
      <div className="wrap sect">
        <div className="opening">
          <h2 id="services-title" className="max-w-[17ch] font-display text-heading">
            What we install, and what we fix
          </h2>
          <p className="max-w-[35rem] text-body text-soft">
            We do refrigeration and electrical work under one roof. When a cold room stops, you make one
            phone call, whether the fault is in the unit or in the wiring.
          </p>
        </div>

        <div className="mt-12 grid gap-6 lg:grid-cols-12 lg:grid-rows-2">
          {cards.map(({ group, art }, i) => (
            <Link
              key={group.id}
              href={`/services/${group.id}`}
              className={`surface card-link grid overflow-hidden ${
                i === 0
                  ? "lg:col-span-7 lg:row-span-2 lg:grid-rows-[1fr_auto]"
                  : "sm:grid-cols-[minmax(0,9fr)_minmax(0,10fr)] sm:items-center lg:col-span-5"
              }`}
            >
              <div className={`pane m-3 grid place-items-center ${i === 0 ? "p-6 lg:p-10" : "p-4 sm:p-2 sm:self-stretch"}`}>
                {art}
              </div>
              <div className={i === 0 ? "px-7 pb-8 pt-3" : "px-7 pb-7 pt-2 sm:py-6 sm:pl-3 sm:pr-7"}>
                <h3 className="font-display text-title">{group.title}</h3>
                <p className="mt-2 max-w-[37.5rem] text-body text-soft">{group.summary}</p>
                <span className="link mt-4 inline-block">What it includes</span>
              </div>
            </Link>
          ))}
        </div>

        <ul className="mt-6 grid gap-6 lg:grid-cols-3">
          {SERVICE_GROUPS.filter((group) => !DRAWN.some(({ id }) => id === group.id)).map((group) => (
            <li key={group.id} className="flex">
              <Link href={`/services/${group.id}`} className="surface card-link flex w-full items-center gap-4 p-3 pr-6">
                <span className="pane grid h-[104px] w-[104px] shrink-0 place-items-center p-2">
                  <Art name={`small/${SERVICE_PICTURES.get(group.id)?.art}`} className="h-[84px] w-[84px] object-contain" />
                </span>
                <span>
                  <strong className="font-display text-title">{group.title}</strong>
                  <span className="mt-1 block text-small text-soft">{group.short}</span>
                </span>
              </Link>
            </li>
          ))}
        </ul>
        <p className="mt-10 text-body">
          <Link href="/services" className="link">
            All services, and who we do them for
          </Link>
        </p>
      </div>
    </section>
  );
}
