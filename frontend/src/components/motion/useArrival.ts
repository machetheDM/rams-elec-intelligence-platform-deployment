"use client";

import { type RefObject, useEffect } from "react";

import { fetchParts } from "./BuildPicture";

/** Things side by side go one after another: one at the right edge starts this much later, in ms. */
const WAVE = 450;
/** How long a scene waits for its pictures before it starts anyway. */
const PATIENCE = 3500;
/** Further along than this when the page opens, and there is nothing left to scroll for. */
const PLAIN_TO_SEE = 0.4;

/** Where a scene is, everything from 0 to 1. */
export interface Whereabouts {
  /** How far the visitor has come: 0 when it has only just come into view, 1 when it is in the middle of the screen. */
  reached: number;
  /** How much of it is on the screen, or has been: it stays 1 when the visitor scrolls past it. */
  seen: number;
  /** How far the movement is. */
  shown: number;
}

/** What makes one kind of scene different from another. Keep it outside the component, or in a memo. */
export interface Arrival {
  /** The least time the whole movement takes, in ms. */
  ms: number;
  /** How far the movement should be, from 0 to 1. */
  goal: (at: Whereabouts) => number;
  /** For what CSS cannot work out from --p by itself. */
  draw?: (scene: HTMLElement, p: number) => void;
}

/**
 * The movement of a scene in the flow of the page, as one number: --p, from 0 to 1. CSS does the
 * rest. Without motion or JavaScript the scene is simply finished.
 *
 * HOW FAR it is follows from where it stands (Whereabouts). In a row that is swiped sideways it
 * also waits until most of it is on the screen. A scene that is already plain to see when the page
 * opens has nothing to scroll for, so it plays by itself then; it used to stand there three
 * quarters finished.
 *
 * HOW FAST is limited, because one flick of a wheel covers that whole distance. Before there was
 * a limit, people who scroll fast saw finished machines and no movement at all.
 */
export function useArrival(box: RefObject<HTMLElement | null>, { ms, goal, draw }: Arrival) {
  useEffect(() => {
    const el = box.current;
    if (!el) return;
    const still = window.matchMedia("(prefers-reduced-motion: reduce)");
    const pictures = Array.from(el.querySelectorAll("img"));
    let shown = Number(getComputedStyle(el).getPropertyValue("--p"));
    let near = false;
    let frame = 0;
    let last = 0;
    let waited = 0;

    /** 0 when a scene with its top edge here has only just come into view, 1 when it should be finished. */
    const reach = (top: number, height: number) =>
      (window.innerHeight - top) / (window.innerHeight / 2 + height / 2);
    const start = el.getBoundingClientRect();
    // `shown` is 1 here if this script came so late that the finished picture stood in for it.
    const atOnce =
      reach(start.top + window.scrollY, start.height) > PLAIN_TO_SEE || (shown === 1 && reach(start.top, 0) > 0);

    const put = (p: number) => {
      shown = p;
      el.style.setProperty("--p", p.toFixed(4));
      el.toggleAttribute("data-moves", p > 0 && p < 1);
      draw?.(el, p);
    };
    const share = (...all: number[]) => Math.max(0, Math.min(1, ...all));
    const wanted = (r: DOMRect) => {
      if (still.matches) return 1;
      const across = (window.innerWidth - r.left) / r.width;
      return goal({
        reached: share(across / 0.6, atOnce ? 1 : reach(r.top, r.height)),
        seen: share(across, (window.innerHeight - r.top) / r.height),
        shown,
      });
    };
    const move = (now: number) => {
      const passed = Math.min(50, Math.max(0, now - last));
      last = now;
      const r = el.getBoundingClientRect();
      const want = wanted(r);
      if (shown > 0 || want === 0) waited = 0;
      else {
        waited += passed;
        const turn = (WAVE * r.left) / window.innerWidth;
        if (waited < turn || (waited < PATIENCE && pictures.some((picture) => !picture.complete))) {
          frame = requestAnimationFrame(move);
          return;
        }
      }
      const most = passed / ms;
      put(Math.min(shown + most, Math.max(shown - most, want)));
      frame = shown === want ? 0 : requestAnimationFrame(move);
    };
    const ask = () => {
      if (!near || frame) return;
      last = performance.now();
      frame = requestAnimationFrame(move);
    };
    const watcher = new IntersectionObserver(
      ([entry]) => {
        near = entry.isIntersecting;
        if (near) {
          fetchParts(el);
          // and of the next one in the list, which on a phone is one swipe away
          const next = el.closest("li")?.nextElementSibling;
          if (next instanceof HTMLElement) fetchParts(next);
          return ask();
        }
        cancelAnimationFrame(frame);
        frame = 0;
        put(wanted(el.getBoundingClientRect())); // nobody is looking
      },
      { rootMargin: "75% 0px" }, // early, so that the pictures are there in time
    );

    put(shown);
    el.setAttribute("data-live", "");
    watcher.observe(el);
    // capture: a row that is swiped sideways scrolls by itself, and that event does not come up here
    window.addEventListener("scroll", ask, { passive: true, capture: true });
    window.addEventListener("resize", ask);
    still.addEventListener("change", ask);
    return () => {
      watcher.disconnect();
      cancelAnimationFrame(frame);
      window.removeEventListener("scroll", ask, { capture: true });
      window.removeEventListener("resize", ask);
      still.removeEventListener("change", ask);
    };
  }, [box, ms, goal, draw]);
}
