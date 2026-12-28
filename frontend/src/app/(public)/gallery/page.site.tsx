import Image from "next/image";

import CallBand from "@/components/layout/CallBand";
import PageHead from "@/components/layout/PageHead";
import { shareAs } from "@/lib/share";
import { WORK } from "@/lib/work";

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
  ...shareAs("gallery", "The work Rams @Elec does"),
};

/** The first two are shown larger, so the page is not one grid of equal boxes. */
const LARGE = 2;

export default function WorkPage() {
  return (
    <>
      <PageHead title="The work we do" trail={[{ name: "The work we do", href: "/gallery" }]}>
        <p>
          Refrigeration, electrical, air conditioning and backup power, for homes, shops, offices and
          industrial sites.
        </p>
        <p className="mt-4">
          <span className="font-semibold text-fg">About these photos:</span> they are stock images
          showing the kind of work, not photos of our own jobs. We are adding photographs of our work.
        </p>
      </PageHead>

      <section className="field-light" aria-label="Kinds of work">
        <ul className="wrap grid gap-x-6 gap-y-10 py-16 sm:grid-cols-2 lg:grid-cols-6 lg:py-24">
          {WORK.map((item, i) => (
            <li key={item.title} className={i < LARGE ? "lg:col-span-3" : "lg:col-span-2"}>
              <div className={`surface relative overflow-hidden ${i < LARGE ? "aspect-[4/3] lg:aspect-[16/10]" : "aspect-[4/3]"}`}>
                <Image
                  src={item.photo.src}
                  alt={item.photo.alt}
                  fill
                  sizes={
                    i < LARGE
                      ? "(min-width: 640px) 50vw, 100vw"
                      : "(min-width: 1024px) 33vw, (min-width: 640px) 50vw, 100vw"
                  }
                  className="object-cover"
                />
              </div>
              <h2 className="mt-5 font-display text-title">{item.title}</h2>
              <p className="mt-1.5 max-w-[35rem] text-body text-soft">{item.description}</p>
            </li>
          ))}
        </ul>
      </section>

      <CallBand title="Have a job like one of these?" words="Tell us about it and we will quote it." />
    </>
  );
}
