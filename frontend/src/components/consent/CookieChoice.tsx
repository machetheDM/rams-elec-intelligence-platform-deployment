"use client";

import Link from "next/link";
import { useEffect, useRef, useState, useSyncExternalStore } from "react";

import { answer, ask, isAsking, setAnswer, subscribe, tidy, type Answer } from "@/lib/remember";

/**
 * "May this site remember you?", asked once, at the foot of the screen.
 *
 * Nothing is kept until somebody presses Accept (lib/remember.ts). The two buttons look the
 * same, neither is chosen beforehand, and leaving it alone is not a yes. It never blocks the
 * page: a person with a dead cold room can still read and phone.
 *
 * It is drawn by the browser, not in the exported page, because only the browser knows
 * whether the question was answered. It floats, so nothing moves when it arrives. While it
 * is there, --notice is its height: globals.css uses that to keep the floating buttons and
 * the end of the page clear of it.
 */
type State = "asked" | "reopened" | "done";

/**
 * How long the question waits, in ms. On a phone it lies over the lower part of the first screen,
 * and it used to arrive just while the house or the machine there was moving. Nothing is kept
 * before an answer, so there is no hurry.
 */
const WAIT = 4000;

const state = (): State => (isAsking() ? "reopened" : answer() === null ? "asked" : "done");

export default function CookieChoice() {
  // Not before the letters have arrived either: in the stand-in font the words take other lines.
  const [ready, setReady] = useState(false);
  useEffect(() => {
    let later = 0;
    void document.fonts.ready.then(() => {
      later = window.setTimeout(() => setReady(true), WAIT);
    });
    return () => window.clearTimeout(later);
  }, []);

  const now = useSyncExternalStore<State>(subscribe, state, () => "done");
  const said = useSyncExternalStore<Answer | null>(subscribe, answer, () => null);
  const card = useRef<HTMLElement>(null);
  const heading = useRef<HTMLHeadingElement>(null);
  const reopenedBy = useRef<Element | null>(null);

  useEffect(tidy, []);

  useEffect(() => {
    const el = card.current;
    if (!el) return;
    const root = document.documentElement;
    const watcher = new ResizeObserver(() => root.style.setProperty("--notice", `${el.offsetHeight + 16}px`));
    watcher.observe(el);
    return () => {
      watcher.disconnect();
      root.style.removeProperty("--notice");
    };
  }, [now, ready]);

  // Opened again from "Cookie settings": go to it, and afterwards go back.
  useEffect(() => {
    if (now === "reopened") {
      reopenedBy.current = document.activeElement;
      heading.current?.focus();
    } else if (now === "done" && reopenedBy.current instanceof HTMLElement) {
      reopenedBy.current.focus();
      reopenedBy.current = null;
    }
  }, [now]);

  useEffect(() => {
    if (now !== "reopened") return;
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && ask(false);
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [now]);

  // Somebody who presses "Cookie settings" does not wait.
  if (now === "done" || (now === "asked" && !ready)) return null;

  return (
    <section ref={card} aria-labelledby="notice-title" className="notice field-light">
      <div className="flex items-start justify-between gap-4">
        <h2 ref={heading} id="notice-title" tabIndex={-1} className="font-display text-title outline-none">
          Cookies on this site
        </h2>
        {now === "reopened" && (
          <button
            type="button"
            onClick={() => ask(false)}
            aria-label="Close cookie settings"
            className="round-btn -mr-1 -mt-1 grid h-11 w-11 shrink-0 place-items-center rounded-full"
          >
            <svg aria-hidden="true" className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        )}
      </div>
      <p className="mt-2 text-small text-soft">
        No adverts and no tracking. May we remember your town, and an enquiry you have not finished,
        on this device only?{" "}
        <Link href="/privacy#cookies" className="link">
          Read more
        </Link>
      </p>
      {now === "reopened" && said && (
        <p className="mt-2 text-small font-semibold">
          {said === "yes" ? "You have accepted." : "Nothing is being remembered."}
        </p>
      )}
      <div className="mt-4 grid grid-cols-2 gap-3">
        <button type="button" onClick={() => setAnswer("no")} className="btn-primary btn-small">
          Decline
        </button>
        <button type="button" onClick={() => setAnswer("yes")} className="btn-primary btn-small">
          Accept
        </button>
      </div>
    </section>
  );
}
