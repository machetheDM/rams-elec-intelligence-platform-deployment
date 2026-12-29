"use client";

import type { ReactNode } from "react";
import { useEffect, useRef, useState } from "react";

import BuildPicture, { type BuildData, fetchParts, vars } from "./BuildPicture";

/**
 * A machine that puts itself together as the page is scrolled, and comes apart again
 * on the way back up.
 *
 * The parts are separate pictures of one 3D model, taken from one camera
 * (tools/site-renders), so they fit exactly when they arrive. When the last one is in
 * place the single picture of the whole thing takes over, with the shadows the parts
 * cast on each other.
 *
 * HOW IT MOVES. The only thing the script does while scrolling is write one number,
 * --p (0 to 1), on the stage. Every part works out its own place from that number in
 * CSS (globals.css, "Scroll scenes"), with transform and opacity only, so nothing is
 * laid out again and React does not re-render per frame.
 *
 * WITHOUT MOTION. With reduced motion, or with no JavaScript, the CSS that makes the
 * section tall and the parts loose never applies: the visitor sees the finished
 * picture and every step written out. That is why the height is set by a media query
 * and not by the script, which would also make the page jump.
 *
 * THE WORDS never fade. The step that belongs to the picture is marked; on a phone,
 * where there is room for one, the others are moved out of sight but stay in the page
 * for screen readers.
 */

export interface BuildStep {
  /** The parts that arrive during this step. */
  parts: readonly string[];
  title: string;
  body: string;
}

interface Props {
  /** Picture name in public/art, e.g. "cold-room" for cold-room.webp. */
  art: string;
  data: BuildData;
  steps: readonly BuildStep[];
  /** What the finished picture shows, for people who cannot see it. */
  alt: string;
  heading: ReactNode;
  headingId: string;
  /** Any field classes, e.g. "field-dark field-turn". */
  field: string;
  after?: ReactNode;
}

/** Share of the scroll kept at the end to look at the finished thing. */
const REST = 0.14;

export default function BuildUp({ art, data, steps, alt, heading, headingId, field, after }: Props) {
  const track = useRef<HTMLDivElement>(null);
  const stage = useRef<HTMLDivElement>(null);
  const [active, setActive] = useState(0);

  useEffect(() => {
    const still = window.matchMedia("(prefers-reduced-motion: reduce)");
    let frame = 0;
    let near = false;
    const update = () => {
      frame = 0;
      const box = track.current?.getBoundingClientRect();
      if (!box || !stage.current) return;
      const room = box.height - window.innerHeight;
      const p = still.matches || room <= 0 ? 1 : Math.min(1, Math.max(0, -box.top / room));
      stage.current.style.setProperty("--p", p.toFixed(4));
      const step = Math.floor((p / (1 - REST)) * steps.length);
      setActive(Math.min(steps.length - 1, Math.max(0, step)));
    };
    const ask = () => {
      if (near && !frame) frame = requestAnimationFrame(update);
    };
    const watcher = new IntersectionObserver(
      ([entry]) => {
        near = entry.isIntersecting;
        if (near && stage.current) fetchParts(stage.current);
        if (near) update();
      },
      { rootMargin: "50% 0px" },
    );
    stage.current?.setAttribute("data-live", "");
    if (track.current) watcher.observe(track.current);
    window.addEventListener("scroll", ask, { passive: true });
    window.addEventListener("resize", ask);
    still.addEventListener("change", update);
    return () => {
      watcher.disconnect();
      cancelAnimationFrame(frame);
      window.removeEventListener("scroll", ask);
      window.removeEventListener("resize", ask);
      still.removeEventListener("change", update);
    };
  }, [steps.length]);

  return (
    <section aria-labelledby={headingId} className={field}>
      <div ref={track} className="build-track" style={vars({ "--steps": steps.length })}>
        <div ref={stage} className="build-stage">
          <div className="wrap build-grid">
            <div className="build-words">
              {heading}
              <ol className="build-steps">
                {steps.map((step, i) => (
                  <li key={step.title} data-on={i === active ? "" : undefined}>
                    <h3 className="font-display text-title">{step.title}</h3>
                    <p className="text-body text-soft">{step.body}</p>
                  </li>
                ))}
              </ol>
              {after}
            </div>
            <BuildPicture art={art} data={data} steps={steps} alt={alt} rest={REST} />
          </div>
        </div>
      </div>
    </section>
  );
}
