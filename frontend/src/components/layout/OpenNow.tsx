"use client";

import { useEffect, useState } from "react";

import { HOURS } from "@/lib/company";
import { openState, type OpenState } from "@/lib/hours";

/**
 * "Open until 18:00". Only the visitor's browser knows what time it is, so the exported page
 * has the plain hours in its place, for people without scripts only: swapping the long line
 * for the short one in front of everybody moved what was under it.
 */
export default function OpenNow({ className = "", instead = HOURS }: { className?: string; instead?: string }) {
  const [state, setState] = useState<OpenState | null>(null);
  useEffect(() => {
    const look = () => setState(openState(new Date()));
    look();
    const timer = setInterval(look, 30_000);
    return () => clearInterval(timer);
  }, []);

  return (
    <span className={`inline-flex items-center gap-2 ${className}`}>
      {state && <span aria-hidden="true" className={`open-dot ${state.open ? "open-dot-on" : ""}`} />}
      {state ? state.words : <span className="without-script">{instead}</span>}
    </span>
  );
}
