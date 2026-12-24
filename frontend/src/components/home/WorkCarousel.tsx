"use client";

import Image from "next/image";
import Link from "next/link";
import { useCallback, useEffect, useState } from "react";

import { WORK } from "@/lib/work";

const INTERVAL_MS = 5000;

/**
 * Auto-sliding photo carousel of the kinds of work the company does.
 *
 * Accessibility is not optional here, because auto-moving content is one of
 * the few things WCAG treats as a hard failure (2.2.2 Pause, Stop, Hide):
 *  - a visible Pause / Play button
 *  - pauses while the pointer is over it or keyboard focus is inside it
 *  - does not auto-advance at all for visitors who set "reduce motion"
 *  - each slide is labelled "n of N"; only the visible one is exposed to
 *    assistive technology
 *
 * Slides cross-fade rather than slide sideways: no layout work per frame and
 * nothing for the eye to track. The frame has a fixed aspect ratio, so the
 * carousel causes no layout shift. Photos load as they are about to be shown.
 *
 * Every slide is rendered and toggled by `i === active` rather than looked up
 * with `WORK[active]` — a computed index trips eslint-plugin-security's
 * detect-object-injection, and CI fails on any warning.
 *
 * Photos are representative stock (lib/photos.ts) until the company's own
 * replace them; the caption says so while they are.
 */
export default function WorkCarousel() {
  const count = WORK.length;
  const [active, setActive] = useState(0);
  const [playing, setPlaying] = useState(true);
  const [hovered, setHovered] = useState(false);
  const [focused, setFocused] = useState(false);
  const [reducedMotion, setReducedMotion] = useState(false);

  useEffect(() => {
    const query = window.matchMedia("(prefers-reduced-motion: reduce)");
    const update = () => setReducedMotion(query.matches);
    update();
    query.addEventListener("change", update);
    return () => query.removeEventListener("change", update);
  }, []);

  // Load only what is needed: the slide on screen and the one after it, plus
  // any already shown. Eleven full-width photos at once would cost a phone
  // ~1 MB for a section it may scroll straight past.
  const [mounted, setMounted] = useState<Set<number>>(() => new Set([0, 1]));
  useEffect(() => {
    setMounted((prev) => {
      const next = (active + 1) % count;
      if (prev.has(active) && prev.has(next)) return prev;
      return new Set([...prev, active, next]);
    });
  }, [active, count]);

  const go = useCallback((delta: number) => setActive((i) => (i + delta + count) % count), [count]);

  const running = playing && !hovered && !focused && !reducedMotion;
  useEffect(() => {
    if (!running) return;
    const timer = window.setInterval(() => go(1), INTERVAL_MS);
    return () => window.clearInterval(timer);
  }, [running, go]);

  const anyStock = WORK.some((item) => item.photo.representative);

  return (
    <section className="border-b border-industrial-800" aria-labelledby="work-carousel-title">
      <div className="mx-auto max-w-6xl px-4 py-20 sm:px-6 lg:px-8 lg:py-28">
        <div className="flex flex-col justify-between gap-6 sm:flex-row sm:items-end">
          <div className="max-w-2xl">
            <h2
              id="work-carousel-title"
              className="font-display text-3xl font-bold tracking-tight text-white sm:text-4xl"
            >
              See the work
            </h2>
            <p className="mt-4 text-lg leading-relaxed text-industrial-300">
              Cold rooms, boards, air conditioning and backup power.
            </p>
          </div>
          <Link
            href="/gallery"
            className="inline-flex flex-shrink-0 items-center gap-2 font-semibold text-brand-400 hover:text-brand-300"
          >
            All the work we do
            <span aria-hidden="true">→</span>
          </Link>
        </div>

        <div
          className="mt-10"
          role="region"
          aria-roledescription="carousel"
          aria-label="Kinds of work we do"
          onMouseEnter={() => setHovered(true)}
          onMouseLeave={() => setHovered(false)}
          onFocus={() => setFocused(true)}
          onBlur={(e) => {
            if (!e.currentTarget.contains(e.relatedTarget as Node | null)) setFocused(false);
          }}
        >
          {/* Phones: photo, then caption and controls underneath on a solid
              panel — overlaid on a 343x258 photo they covered nearly all of it.
              Wider screens: caption and controls overlay the photo's foot. */}
          <div className="relative overflow-hidden rounded-2xl border border-industrial-800 bg-industrial-900">
            <div className="relative aspect-[4/3] sm:aspect-[16/9] lg:aspect-[21/9]">
              {WORK.map((item, i) => {
                const visible = i === active;
                return (
                  <figure
                    key={item.title}
                    role="group"
                    aria-roledescription="slide"
                    aria-label={`${i + 1} of ${count}: ${item.title}`}
                    aria-hidden={!visible}
                    className={`absolute inset-0 m-0 transition-opacity duration-700 ease-out motion-reduce:transition-none ${
                      visible ? "opacity-100" : "pointer-events-none opacity-0"
                    }`}
                  >
                    {mounted.has(i) && (
                      <Image
                        src={item.photo.src}
                        alt={item.photo.alt}
                        fill
                        sizes="(min-width: 1152px) 1152px, 100vw"
                        className="object-cover"
                      />
                    )}
                  </figure>
                );
              })}
            </div>

            <div className="sm:absolute sm:inset-x-0 sm:bottom-0 sm:bg-gradient-to-t sm:from-industrial-950 sm:via-industrial-950/85 sm:to-transparent sm:pt-20">
              {/* Every caption is rendered; only the active one is shown.
                  Same reason as the slides: no WORK[active] lookup. */}
              {WORK.map((item, i) => (
                <div
                  key={item.title}
                  hidden={i !== active}
                  className="px-5 pt-5 sm:px-8 sm:pt-0"
                >
                  <p className="text-sm font-medium text-brand-400">{item.kind}</p>
                  <p className="mt-1 font-display text-xl font-bold text-white sm:text-2xl">
                    {item.title}
                  </p>
                  <p className="mt-1 max-w-xl text-sm leading-relaxed text-industrial-300 sm:text-base">
                    {item.description}
                  </p>
                </div>
              ))}

              <div className="flex items-center justify-between gap-3 px-5 pb-5 pt-4 sm:px-8 sm:pb-6">
                <p className="text-sm tabular-nums text-industrial-400 sm:hidden" aria-hidden="true">
                  {active + 1} / {count}
                </p>
                <div className="hidden items-center gap-1.5 sm:flex">
                  {WORK.map((item, i) => (
                    <button
                      key={item.title}
                      type="button"
                      onClick={() => setActive(i)}
                      aria-label={`Show ${i + 1} of ${count}: ${item.title}`}
                      aria-current={i === active ? "true" : undefined}
                      className={`h-2 rounded-full transition-all ${
                        i === active ? "w-6 bg-brand-400" : "w-2 bg-industrial-400/60 hover:bg-industrial-300"
                      }`}
                    />
                  ))}
                </div>
                <div className="flex items-center gap-2">
                  <CarouselButton label="Previous photo" onClick={() => go(-1)}>
                    <path d="M15 18l-6-6 6-6" />
                  </CarouselButton>
                  {!reducedMotion && (
                    <CarouselButton
                      label={playing ? "Pause slideshow" : "Play slideshow"}
                      onClick={() => setPlaying((p) => !p)}
                    >
                      {playing ? <path d="M9 6v12M15 6v12" /> : <path d="M8 5l11 7-11 7z" />}
                    </CarouselButton>
                  )}
                  <CarouselButton label="Next photo" onClick={() => go(1)}>
                    <path d="M9 18l6-6-6-6" />
                  </CarouselButton>
                </div>
              </div>
            </div>
          </div>

          {anyStock && (
            <p className="mt-3 text-xs text-industrial-500">
              Representative stock photos showing the kind of work, not our own jobs.
            </p>
          )}
        </div>
      </div>
    </section>
  );
}

function CarouselButton({
  label,
  onClick,
  children,
}: {
  label: string;
  onClick: () => void;
  children: React.ReactNode;
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      aria-label={label}
      className="grid h-10 w-10 place-items-center rounded-full border border-industrial-600 bg-industrial-950/70 text-white transition-colors hover:border-brand-400 hover:text-brand-400 focus-visible:outline focus-visible:outline-2 focus-visible:outline-brand-400"
    >
      <svg
        viewBox="0 0 24 24"
        className="h-5 w-5"
        fill="none"
        stroke="currentColor"
        strokeWidth="2"
        strokeLinecap="round"
        strokeLinejoin="round"
        aria-hidden="true"
      >
        {children}
      </svg>
    </button>
  );
}
