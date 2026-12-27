"use client";

import { useEffect, useRef } from "react";

import BuildPicture, { type BuildData } from "./BuildPicture";

/**
 * A picture in the flow of the page whose parts come together while it scrolls into
 * view, and are all in place by the time it reaches the middle of the screen. It takes
 * no extra height, unlike BuildUp. Without motion or JavaScript it is simply finished.
 */
export default function BuildInline(props: {
  art: string;
  data: BuildData;
  steps: ReadonlyArray<{ parts: readonly string[] }>;
  alt: string;
}) {
  const box = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const el = box.current;
    if (!el) return;
    const still = window.matchMedia("(prefers-reduced-motion: reduce)");
    let frame = 0;
    let near = false;
    const update = () => {
      frame = 0;
      const r = el.getBoundingClientRect();
      // 0 when its top edge enters at the bottom, 1 when its middle is at the middle.
      const travel = window.innerHeight / 2 + r.height / 2;
      const p = still.matches ? 1 : Math.min(1, Math.max(0, (window.innerHeight - r.top) / travel));
      el.style.setProperty("--p", p.toFixed(4));
    };
    const ask = () => {
      if (near && !frame) frame = requestAnimationFrame(update);
    };
    const watcher = new IntersectionObserver(
      ([entry]) => {
        near = entry.isIntersecting;
        update();
      },
      { rootMargin: "20% 0px" },
    );
    watcher.observe(el);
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
  }, []);

  return (
    <div ref={box} className="build-inline">
      <BuildPicture {...props} rest={0.12} />
    </div>
  );
}
