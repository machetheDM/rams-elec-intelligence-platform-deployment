"use client";

import { useEffect, useState } from "react";
import { usePathname } from "next/navigation";

import { PHONE_DISPLAY, PHONE_HREF } from "@/lib/company";

/**
 * Sticky call button — mobile only.
 *
 * Most visitors arrive on a phone, on mobile data, wanting to speak to someone
 * about something that has stopped working. The hero puts the number above the
 * fold; this keeps it one tap away after they have scrolled past it.
 *
 * Deliberately a pill rather than a full-width bar: a bar permanently covers a
 * strip of every page, and on a long services page that is the strip the
 * content is in. `lg:hidden` because on a desktop the header number never
 * scrolls away.
 *
 * `env(safe-area-inset-bottom)` keeps it clear of the iPhone home indicator —
 * without it the button sits under the gesture bar and is awkward to hit.
 *
 * NOT SHOWN ON /inquire. On a 390px phone the pill sat on top of the enquiry
 * form's full-width "Request a quote" button — every frame of the form showed
 * the overlap. Padding would only move the collision; on that page the form is
 * the main action and the phone number is already printed above and below it,
 * so the floating button is simply not needed there.
 *
 * Where the opening has a phone button of its own (the front page and each service), it
 * waits until that has scrolled away. The number is in the opening, the menu and the
 * footer for anyone without JavaScript. "Ask us" does not wait: it is there from the start.
 *
 * In a build with the chat, "Ask us" has the corner and this stands to its left. The
 * place is fixed at build time, so nothing moves when the chat arrives.
 */
const HIDDEN_ON = new Set(["/inquire"]);
const opensWithTheNumber = (path: string) => path === "/" || path.startsWith("/services/");

/** Slid out below the screen, and gone for the keyboard and screen readers too. */
const ASIDE = "invisible translate-y-28 transition-[transform,visibility]";
/** Slid out, but still next in line for Tab. */
const DUCKED = "translate-y-28 transition-transform";

/** Where a button that floats over the page may be. Shared with the chat's launcher. */
export function useFloating(pathname: string | null) {
  // Static export may serve /inquire or /inquire/; compare without the slash.
  const path = pathname?.replace(/\/+$/, "") || "/";
  const [scrolled, setScrolled] = useState(false);
  const [aside, setAside] = useState(false);
  const [ducked, setDucked] = useState(false);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 560);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  // Step out of the way while the slideshow's controls or a form are under the floating
  // buttons: in the bottom strip of the screen, and in its right-hand 340px.
  useEffect(() => {
    const under = new Set<Element>();
    const watcher = new IntersectionObserver(
      (entries) => {
        for (const e of entries) {
          const below = e.isIntersecting && e.boundingClientRect.right > window.innerWidth - 340;
          if (below) under.add(e.target);
          else under.delete(e.target);
        }
        setAside(under.size > 0);
      },
      { rootMargin: "-86% 0px 0px 0px" },
    );
    document.querySelectorAll("main .round-btn, main form").forEach((el) => watcher.observe(el));
    return () => {
      watcher.disconnect();
      setAside(false);
    };
  }, [path]);

  // The same for whatever the keyboard is on, so that somebody using Tab sees where they are.
  // The strip is the one globals.css keeps clear at the bottom of the screen.
  useEffect(() => {
    const look = () => {
      const on = document.activeElement;
      const strip = parseFloat(getComputedStyle(document.documentElement).scrollPaddingBottom) || 0;
      const box = on?.matches(":is(main, footer) :focus-visible") ? on.getBoundingClientRect() : null;
      setDucked(!!box && box.right > window.innerWidth - 340 && box.bottom > window.innerHeight - strip);
    };
    const soon = () => requestAnimationFrame(look);
    const when = ["focusin", "focusout", "scroll"];
    when.forEach((name) => document.addEventListener(name, soon, { passive: true }));
    return () => when.forEach((name) => document.removeEventListener(name, soon));
  }, []);

  return {
    place: !HIDDEN_ON.has(path),
    pastOpening: scrolled || !opensWithTheNumber(path),
    /** Classes. */
    move: aside ? ASIDE : ducked ? DUCKED : "transition-transform",
  };
}

export default function StickyCallButton() {
  const { place, pastOpening, move } = useFloating(usePathname());
  if (!place || !pastOpening) return null;

  return (
    <a
      href={PHONE_HREF}
      aria-label={`Call us on ${PHONE_DISPLAY}`}
      className={`call-pill fixed bottom-0 z-40 mb-[calc(1rem+env(safe-area-inset-bottom))] inline-flex items-center gap-2 rounded-full px-5 text-body font-semibold duration-200 lg:hidden ${
        process.env.NEXT_PUBLIC_CHAT_ENABLED === "true" ? "right-[168px] h-14" : "right-4 h-[52px]"
      } ${move}`}
    >
      <svg
        aria-hidden="true"
        className="h-5 w-5"
        fill="none"
        viewBox="0 0 24 24"
        stroke="currentColor"
        strokeWidth={2}
      >
        <path
          strokeLinecap="round"
          strokeLinejoin="round"
          d="M2.25 6.75c0 8.284 6.716 15 15 15h2.25a2.25 2.25 0 0 0 2.25-2.25v-1.372c0-.516-.351-.966-.852-1.091l-4.423-1.106c-.44-.11-.902.055-1.173.417l-.97 1.293c-.282.376-.769.542-1.21.38a12.035 12.035 0 0 1-7.143-7.143c-.162-.441.004-.928.38-1.21l1.293-.97c.363-.271.527-.734.417-1.173L6.963 3.102a1.125 1.125 0 0 0-1.091-.852H4.5A2.25 2.25 0 0 0 2.25 4.5v2.25Z"
        />
      </svg>
      Call us
    </a>
  );
}
