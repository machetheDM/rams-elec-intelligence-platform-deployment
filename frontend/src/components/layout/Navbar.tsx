"use client";

import { useEffect, useRef, useState } from "react";
import Link from "next/link";

import Logo from "./Logo";
import { PHONE_DISPLAY, PHONE_HREF } from "@/lib/company";

/**
 * Public site header.
 *
 * THE LOGIN LINKS ARE GONE, and that was a correctness fix rather than a design
 * one. There were two — "Login" on desktop and "Login / Portal" on mobile —
 * both pointing at /login. The public site is a static export that deliberately
 * excludes /login, /dashboard and every portal route, so both links shipped to
 * customers as guaranteed 404s. The agreed first cut is the public pages plus
 * the enquiry form; the portal is not in the navigation because it is not in
 * the build.
 *
 * The phone number is no longer typed in twice. It comes from lib/company.ts,
 * which exists because a fabricated number once reached three files.
 *
 * The bar is a pane like any other: a quiet blend, solid, never translucent. A
 * backdrop filter over a scrolling page repaints on every frame, and this is a
 * site for people on mid-range Android phones. It gains a thin line once the page
 * has moved.
 *
 * The phone menu is a <details> element, so it opens before (or without) any
 * script. The script only closes it again after a link is chosen, which matters
 * for links to a section of the page you are already on.
 */

const NAV_LINKS = [
  { href: "/services", label: "Services" },
  { href: "/gallery", label: "Work we do" },
  { href: "/#about", label: "About" },
  { href: "/#contact", label: "Contact" },
];

export default function Navbar() {
  const [scrolled, setScrolled] = useState(false);
  const menu = useRef<HTMLDetailsElement>(null);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 8);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  const closeMenu = () => {
    if (menu.current) menu.current.open = false;
  };

  return (
    <>
      <a
        href="#content"
        className="btn-primary field-dark sr-only !fixed left-4 top-3 z-[60] focus:not-sr-only focus:!px-6 focus:!py-3"
      >
        Skip to content
      </a>
      <header
        className={`field-dark field-band sticky top-0 z-50 border-b transition-colors duration-200 ${
          scrolled ? "border-line" : "border-transparent"
        }`}
      >
        <div className="wrap flex h-[68px] items-center justify-between gap-6 lg:h-[76px]">
          <Link href="/" className="flex min-h-11 items-center" aria-label="Rams @Elec — home">
            <Logo className="h-9 w-auto lg:h-10" />
          </Link>

          <nav aria-label="Main" className="hidden items-center gap-8 lg:flex">
            {NAV_LINKS.map((link) => (
              <Link
                key={link.href}
                href={link.href}
                className="py-3 text-body font-medium text-fg decoration-accent decoration-2 underline-offset-8 hover:underline"
              >
                {link.label}
              </Link>
            ))}
          </nav>

          <a href={PHONE_HREF} className="btn-primary btn-small hidden lg:inline-flex">
            Phone {PHONE_DISPLAY}
          </a>

          <details ref={menu} className="site-menu lg:hidden">
            <summary className="flex h-11 cursor-pointer list-none items-center rounded-xl px-4 text-body font-semibold [&::-webkit-details-marker]:hidden">
              Menu
            </summary>
            <nav aria-label="Main" className="field-dark absolute inset-x-0 top-full border-t border-line">
              <ul className="wrap py-3">
                {NAV_LINKS.map((link) => (
                  <li key={link.href} className="border-b border-line">
                    <Link href={link.href} onClick={closeMenu} className="block py-4 font-display text-title">
                      {link.label}
                    </Link>
                  </li>
                ))}
                <li className="flex flex-col gap-3 py-5">
                  <a href={PHONE_HREF} className="btn-primary">
                    Phone {PHONE_DISPLAY}
                  </a>
                  <Link href="/inquire" onClick={closeMenu} className="btn-outline">
                    Ask for a quote
                  </Link>
                </li>
              </ul>
            </nav>
          </details>
        </div>
      </header>
    </>
  );
}
