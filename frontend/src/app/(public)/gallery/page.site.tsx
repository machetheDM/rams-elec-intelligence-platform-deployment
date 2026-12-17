import Image from "next/image";
import Link from "next/link";

import { PHONE_DISPLAY, PHONE_HREF } from "@/lib/company";
import { PHOTOS, type Photo } from "@/lib/photos";

/**
 * The work we do — kinds of job, with photographs.
 *
 * HISTORY, so nobody restores what was removed:
 *
 *  1. This was a "Project Portfolio" of nine specific completed jobs — towns,
 *     client types, sizes, equipment brands ("60kVA Cummins genset"), outcomes
 *     ("restored power within 90 minutes"). Nothing recorded that any of those
 *     jobs happened: fabricated case studies, the same class as the invented
 *     testimonials CLAUDE.md already refuses.
 *  2. Its eight hot-linked Unsplash IDs did not match their captions — a solar
 *     eclipse for "cold rooms", a pump for "generators", two 404s. The page was
 *     briefly taken out of the public build.
 *  3. It is back because the owner made the right point: customers want to see
 *     the work. Each card is now a KIND of work (no town, client, figure or
 *     outcome), with a photograph from lib/photos.ts that was viewed by eye.
 *
 * The page says plainly, above the photographs, that they are stock. When the
 * company supplies photographs of its own jobs, swap them in lib/photos.ts —
 * and real projects, with their details, can come back here.
 */

export const metadata = {
  title: "The work we do",
  description:
    "Cold rooms and refrigeration, electrical installations and compliance, air conditioning, backup power and emergency repairs.",
  alternates: { canonical: "/gallery" },
};

interface WorkItem {
  title: string;
  kind: string;
  description: string;
  photo: Photo;
}

const WORK: WorkItem[] = [
  {
    title: "Refrigeration servicing",
    kind: "Refrigeration",
    description: "Units checked, gassed and repaired so they hold temperature.",
    photo: PHOTOS.unitServicing,
  },
  {
    title: "Cold storage",
    kind: "Refrigeration",
    description: "Cold rooms and freezers for stock that spoils when the temperature drifts.",
    photo: PHOTOS.coldStock,
  },
  {
    title: "Distribution boards",
    kind: "Electrical",
    description: "Old fuse boxes replaced with modern boards, breakers and earth leakage protection.",
    photo: PHOTOS.distributionBoard,
  },
  {
    title: "Inspection and testing",
    kind: "Electrical",
    description: "Installations tested to SANS 10142, with a certificate of compliance where it applies.",
    photo: PHOTOS.panelTesting,
  },
  {
    title: "Industrial panels",
    kind: "Electrical",
    description: "Control panels and wiring for commercial and industrial sites.",
    photo: PHOTOS.controlPanel,
  },
  {
    title: "Fault finding",
    kind: "Electrical",
    description: "Measuring and tracing faults before anything is replaced.",
    photo: PHOTOS.clampMeter,
  },
  {
    title: "Air conditioning",
    kind: "Air conditioning",
    description: "Split, multi-split and ducted units installed, serviced and repaired.",
    photo: PHOTOS.acUnits,
  },
  {
    title: "Multi-unit installations",
    kind: "Air conditioning",
    description: "Several units across one building, positioned and run neatly.",
    photo: PHOTOS.acFacade,
  },
  {
    title: "Generators and inverters",
    kind: "Backup power",
    description: "Backup power installed with changeover, so the lights stay on in load-shedding.",
    photo: PHOTOS.generatorInverters,
  },
  {
    title: "Industrial generators",
    kind: "Backup power",
    description: "Larger sets installed, serviced and load-tested.",
    photo: PHOTOS.industrialGenerator,
  },
  {
    title: "Emergency repairs",
    kind: "Emergency",
    description: "Power failures and dangerous faults made safe and repaired — phone us.",
    photo: PHOTOS.wireWork,
  },
];

export default function WorkPage() {
  return (
    <>
      <header className="border-b border-industrial-800">
        <div className="mx-auto max-w-6xl px-4 pb-10 pt-28 sm:px-6 sm:pt-32 lg:px-8">
          <h1 className="font-display text-4xl font-extrabold tracking-tight text-white sm:text-5xl">
            The work we do
          </h1>
          <p className="mt-5 max-w-2xl text-lg leading-relaxed text-industrial-300">
            Refrigeration, electrical, air conditioning and backup power — for homes, shops, offices
            and industrial sites.
          </p>
          <p className="mt-6 max-w-2xl rounded-lg border border-industrial-800 bg-industrial-900 px-4 py-3 text-sm text-industrial-300">
            <span className="font-semibold text-white">About these photos:</span> they are stock
            images showing the kind of work, not photos of our own jobs. We are adding photographs of
            our work.
          </p>
        </div>
      </header>

      <section className="border-b border-industrial-800">
        <ul className="mx-auto grid max-w-6xl gap-6 px-4 py-14 sm:grid-cols-2 sm:px-6 lg:grid-cols-3 lg:px-8">
          {WORK.map((item) => (
            <li
              key={item.title}
              className="group overflow-hidden rounded-xl border border-industrial-800 bg-industrial-900"
            >
              <div className="relative aspect-[4/3] overflow-hidden bg-industrial-800">
                <Image
                  src={item.photo.src}
                  alt={item.photo.alt}
                  fill
                  sizes="(min-width: 1024px) 33vw, (min-width: 640px) 50vw, 100vw"
                  className="object-cover transition-transform duration-500 group-hover:scale-[1.03]"
                />
              </div>
              <div className="p-5">
                <p className="text-sm font-medium text-brand-400">{item.kind}</p>
                <h2 className="mt-1 font-display text-lg font-bold text-white">{item.title}</h2>
                <p className="mt-2 leading-relaxed text-industrial-400">{item.description}</p>
              </div>
            </li>
          ))}
        </ul>
      </section>

      <section className="bg-industrial-900/40">
        <div className="mx-auto flex max-w-6xl flex-col gap-6 px-4 py-16 sm:px-6 md:flex-row md:items-center md:justify-between lg:px-8">
          <div>
            <h2 className="font-display text-2xl font-bold text-white">Have a job like one of these?</h2>
            <p className="mt-2 text-industrial-300">Tell us about it and we will quote it.</p>
          </div>
          <div className="flex flex-col gap-3 sm:flex-row">
            <Link href="/inquire" className="btn-primary">
              Request a quote
            </Link>
            <a href={PHONE_HREF} className="btn-outline">
              Phone {PHONE_DISPLAY}
            </a>
          </div>
        </div>
      </section>
    </>
  );
}
