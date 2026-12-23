import type { ReactNode } from "react";
import Link from "next/link";

import { AirScene, BoardScene, ColdRoomScene } from "@/components/art/Scenes";
import { SERVICE_GROUPS } from "@/lib/services";

/**
 * Home page services: three get a drawing and a paragraph, the rest one sentence.
 *
 * Not three equal cards. Cold rooms are the thing the fewest other firms do
 * alongside electrical work, so that card is the large one.
 *
 * Titles and summaries come from lib/services.ts, the same source /services uses.
 */
const DRAWN: ReadonlyArray<{ id: string; art: ReactNode }> = [
  { id: "refrigeration", art: <ColdRoomScene className="mx-auto h-auto w-full max-w-[460px]" /> },
  { id: "electrical", art: <BoardScene className="mx-auto h-auto w-full max-w-[280px]" /> },
  { id: "hvac", art: <AirScene className="mx-auto h-auto w-full max-w-[280px]" /> },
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
          <p className="max-w-[52ch] text-body text-soft">
            We do refrigeration and electrical work under one roof. When a cold room stops, you make one
            phone call, whether the fault is in the unit or in the wiring.
          </p>
        </div>

        <div className="mt-12 grid gap-6 lg:grid-cols-12 lg:grid-rows-2">
          {cards.map(({ group, art }, i) => (
            <Link
              key={group.id}
              href={`/services#${group.id}`}
              className={`surface group grid overflow-hidden ${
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
                <p className="mt-2 max-w-[56ch] text-body text-soft">{group.summary}</p>
                <span className="link mt-4 inline-block">What it includes</span>
              </div>
            </Link>
          ))}
        </div>

        <p className="mt-10 max-w-[66ch] text-body text-soft">
          We also install generators and changeover switches, and come out for breakdowns.{" "}
          <Link href="/services" className="link">
            See every service in full
          </Link>
        </p>
      </div>
    </section>
  );
}
