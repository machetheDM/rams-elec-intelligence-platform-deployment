import Image from "next/image";
import Link from "next/link";

import { PHONE_DISPLAY, PHONE_HREF } from "@/lib/company";

/**
 * The work we do — kinds of job, with representative photographs.
 *
 * NOT IN THE PUBLIC BUILD. Named page.tsx, not page.site.tsx, so `npm run
 * build:site` does not publish it (see next.config.ts). It stays in the private
 * app so the work is not lost.
 *
 * Why: every photograph was checked by eye on 2026-12-17, and five of the eight
 * hot-linked Unsplash images were wrong or gone —
 *   photo-1504192010706  "cold rooms"        -> a solar eclipse
 *   photo-1558618666     "chiller rooms"     -> 404, removed from Unsplash
 *   photo-1581092160607  "commercial wiring" -> people in a workshop
 *   photo-1555664424     "compliance"        -> 404, removed from Unsplash
 *   photo-1513828583688  "generators"       -> an industrial pump, not a generator
 * A hot-linked image can change or vanish under a live site with no warning,
 * and the original alt text described pictures that are no longer there.
 *
 * TO PUBLISH: replace the images with photographs of the company's own jobs,
 * stored in public/ (not hot-linked), with alt text written by someone who has
 * looked at each one; then rename this file back to page.site.tsx and restore
 * the Navbar link.
 * *
 * WHY THIS PAGE WAS REBUILT
 *
 * It used to be a "Project Portfolio" of nine specific completed jobs, each
 * with a town, a client type, sizes, equipment brands and outcomes:
 *   "60kVA Cummins genset ... for a medical practice", Bela-Bela
 *   "restored power within 90 minutes", Polokwane
 *   "complete rewiring of a 2,000m² warehouse", Pretoria East
 * The source comment admitted the PHOTOGRAPHS were stock. Nothing anywhere in
 * the repository recorded that the JOBS happened. Read by a visitor, they were
 * case studies; unsourced, they were fabricated records. CLAUDE.md already
 * refuses invented testimonials under the Consumer Protection Act, and invented
 * case studies are the same thing with more detail. It closed with "Impressed
 * by our work?" under photographs of other people's work.
 *
 * Now each card is a KIND of work the company lists (lib/services.ts), with no
 * town, no client, no figure and no outcome — and the page says plainly, above
 * the photographs, that they are stock. When the company supplies photographs
 * of its own jobs, real projects can return here with their details.
 *
 * Also removed: four category colours (blue, amber, emerald, red). The brand
 * allows one accent.
 *
 * A server component: the old client-side category filter is gone, so the page
 * ships no JavaScript of its own.
 */

export const metadata = {
  title: "The work we do",
  description:
    "Cold rooms, electrical installations and compliance, air conditioning, backup power and emergency repairs.",
  alternates: { canonical: "/gallery" },
};

interface WorkType {
  title: string;
  kind: string;
  description: string;
  image: string;
  imageAlt: string;
}

// Unsplash photographs, free under the Unsplash License. Representative only.
// Alt text is the original author's, who chose and saw the images — not rewritten blind.
const WORK: WorkType[] = [
  {
    title: "Walk-in cold rooms and freezers",
    kind: "Refrigeration",
    description: "Insulated rooms built and fitted with refrigeration, sized to what is stored.",
    image: "https://images.unsplash.com/photo-1504192010706-dd7f569ee2be?auto=format&fit=crop&w=800&q=70",
    imageAlt: "Commercial cold storage facility interior",
  },
  {
    title: "Chiller rooms for food storage",
    kind: "Refrigeration",
    description: "Cool rooms for produce and fresh stock, kept at a steady temperature.",
    image: "https://images.unsplash.com/photo-1558618666-fcd25c85f82e?auto=format&fit=crop&w=800&q=70",
    imageAlt: "Commercial refrigeration storage shelving",
  },
  {
    title: "Distribution board upgrades",
    kind: "Electrical",
    description: "Old fuse boxes replaced with modern boards, breakers and earth leakage protection.",
    image: "https://images.unsplash.com/photo-1621905251189-08b45d6a269e?auto=format&fit=crop&w=800&q=70",
    imageAlt: "Industrial electrical distribution panel with circuit breakers",
  },
  {
    title: "Commercial wiring and lighting",
    kind: "Electrical",
    description: "New wiring, lighting and power circuits for shops, offices and warehouses.",
    image: "https://images.unsplash.com/photo-1581092160607-ee22621dd758?auto=format&fit=crop&w=800&q=70",
    imageAlt: "Industrial warehouse with electrical installations",
  },
  {
    title: "Compliance inspections and CoC",
    kind: "Electrical",
    description: "Installations inspected and tested to SANS 10142, with a certificate of compliance where it applies.",
    image: "https://images.unsplash.com/photo-1555664424-58f6a2b33024?auto=format&fit=crop&w=800&q=70",
    imageAlt: "Residential electrical panel and wiring inspection",
  },
  {
    title: "Air conditioning",
    kind: "Air conditioning",
    description: "Split, multi-split and ducted units installed, serviced and repaired.",
    image: "https://images.unsplash.com/photo-1575806980027-9e8310a6e4ab?auto=format&fit=crop&w=800&q=70",
    imageAlt: "Commercial air conditioning units on a building exterior",
  },
  {
    title: "Generators and changeover",
    kind: "Backup power",
    description: "Generators installed with a changeover switch, so power returns when the grid goes down.",
    image: "https://images.unsplash.com/photo-1513828583688-c52646db42da?auto=format&fit=crop&w=800&q=70",
    imageAlt: "Industrial diesel generator for backup power",
  },
  {
    title: "Emergency repairs",
    kind: "Emergency",
    description: "Power failures, tripping boards and cold room breakdowns, made safe and repaired.",
    image: "https://images.unsplash.com/photo-1621905252507-b35492cc74b4?auto=format&fit=crop&w=800&q=70",
    imageAlt: "Electrical repair work",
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
            The kinds of job we take on, for homes, shops, offices and industrial sites.
          </p>
          <p className="mt-6 max-w-2xl rounded-lg border border-industrial-800 bg-industrial-900 px-4 py-3 text-sm text-industrial-300">
            <span className="font-semibold text-white">About these photos:</span> they are stock
            images that show the kind of work, not photos of our own jobs. We will replace them with
            photographs of our work.
          </p>
        </div>
      </header>

      <section className="border-b border-industrial-800">
        <ul className="mx-auto grid max-w-6xl gap-6 px-4 py-14 sm:grid-cols-2 sm:px-6 lg:grid-cols-3 lg:px-8">
          {WORK.map((item) => (
            <li
              key={item.title}
              className="overflow-hidden rounded-xl border border-industrial-800 bg-industrial-900"
            >
              <div className="relative aspect-[4/3] bg-industrial-800">
                <Image
                  src={item.image}
                  alt={item.imageAlt}
                  fill
                  sizes="(min-width: 1024px) 33vw, (min-width: 640px) 50vw, 100vw"
                  className="object-cover"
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
