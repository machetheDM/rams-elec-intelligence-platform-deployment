"use client";

import dynamic from "next/dynamic";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { type ComponentType, useEffect, useRef, useState } from "react";

import CookieChoice from "@/components/consent/CookieChoice";
import { EMAIL, EMAIL_HREF, PHONE_DISPLAY, PHONE_HREF } from "@/lib/company";
import { SERVICE_GROUPS } from "@/lib/services";
import { orWithout } from "@/lib/without";

import Logo from "./Logo";
import OpenNow from "./OpenNow";

/**
 * Public site header: a thin strip that scrolls away, and a bar that stays.
 *
 * NO LOGIN LINK. The public site is a static export that has no /login, so the two that
 * were here were guaranteed 404s in front of customers.
 *
 * Both menus are <details> elements, so they open before (or without) any script. The
 * script only closes them again: on a link, on Escape, or when the visitor goes elsewhere.
 *
 * The bar is solid, never translucent. A backdrop filter over a scrolling page repaints on
 * every frame, and this is a site for people on mid-range Android phones.
 *
 * The cookie question is drawn here because every public page has this header, the 404 page
 * included, and it should be the first thing a keyboard reaches.
 */
const SearchDialog = dynamic(
  () =>
    orWithout<{ default: ComponentType<{ onClose: () => void }> }>(
      () => import("@/components/search/SearchDialog"),
      { default: QuestionsInstead },
      [1_000],
    ),
  { ssr: false },
);

/** The search's own file did not arrive. The page of questions is the next best. */
function QuestionsInstead({ onClose }: { onClose: () => void }) {
  useEffect(() => {
    onClose();
    window.location.assign("/questions");
  }, [onClose]);
  return null;
}

const NAV_LINKS = [
  { href: "/gallery", label: "Work we do" },
  { href: "/areas", label: "Where we work" },
  { href: "/questions", label: "Questions" },
  { href: "/#contact", label: "Contact" },
];

function useMenu() {
  const menu = useRef<HTMLDetailsElement>(null);
  useEffect(() => {
    const el = menu.current;
    if (!el) return;
    const elsewhere = (event: Event) => {
      if (el.open && !el.contains(event.target as Node)) el.open = false;
    };
    const onKey = (event: KeyboardEvent) => {
      if (event.key !== "Escape" || !el.open) return;
      el.open = false;
      el.querySelector("summary")?.focus();
    };
    document.addEventListener("pointerdown", elsewhere);
    document.addEventListener("focusin", elsewhere);
    document.addEventListener("keydown", onKey);
    return () => {
      document.removeEventListener("pointerdown", elsewhere);
      document.removeEventListener("focusin", elsewhere);
      document.removeEventListener("keydown", onKey);
    };
  }, []);
  const close = () => {
    if (menu.current) menu.current.open = false;
  };
  return { menu, close };
}

function Chevron() {
  return (
    <svg aria-hidden="true" viewBox="0 0 24 24" className="chevron h-4 w-4" fill="none" stroke="currentColor" strokeWidth={2.6} strokeLinecap="round" strokeLinejoin="round">
      <path d="M5 9l7 7 7-7" />
    </svg>
  );
}

/** Small pictures of the site's own renders (public/art/small). */
const PICTURES = new Map([
  ["refrigeration", "chiller"],
  ["electrical", "board"],
  ["hvac", "aircon"],
  ["backup-power", "generator"],
  ["kitchen-equipment", "oven"],
  ["emergency", "bakkie"],
]);

export default function Navbar() {
  const path = usePathname()?.replace(/\/+$/, "") || "/";
  const [scrolled, setScrolled] = useState(false);
  const [searching, setSearching] = useState(false);
  const services = useMenu();
  const phone = useMenu();

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 48);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  // Ctrl+K or Cmd+K, as on most sites with a search.
  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if ((event.ctrlKey || event.metaKey) && !event.altKey && event.key.toLowerCase() === "k") {
        event.preventDefault();
        setSearching(true);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  // The pictures in a closed menu are not fetched yet. Reaching for it is early enough.
  const fetchPictures = () => {
    for (const name of PICTURES.values()) Object.assign(new Image(), { fetchPriority: "high", src: `/art/small/${name}.webp` });
  };

  const here = (href: string) => (path === href || path.startsWith(`${href}/`) ? "page" : undefined);

  const searchButton = (className: string) => (
    <button
      type="button"
      onClick={() => {
        phone.close();
        setSearching(true);
      }}
      aria-label="Search this site"
      aria-haspopup="dialog"
      className={`needs-script round-btn h-11 w-11 shrink-0 place-items-center rounded-full ${className}`}
    >
      <svg aria-hidden="true" viewBox="0 0 24 24" className="h-5 w-5" fill="none" stroke="currentColor" strokeWidth={2.2} strokeLinecap="round">
        <circle cx="10.5" cy="10.5" r="6.5" />
        <path d="M15.5 15.5 21 21" />
      </svg>
    </button>
  );

  return (
    <>
      <CookieChoice />
      <a
        href="#content"
        className="btn-primary field-dark sr-only !fixed left-4 top-3 z-[60] focus:not-sr-only focus:!px-6 focus:!py-3"
      >
        Skip to content
      </a>

      <div className="field-dark field-turn hidden lg:block">
        <div className="wrap flex h-10 items-center justify-between gap-8 text-small text-soft">
          <p>
            Power out, or a cold room down?{" "}
            <a href={PHONE_HREF} className="font-semibold text-fg underline decoration-accent decoration-2 underline-offset-4">
              Phone us
            </a>
            , any day of the week.
          </p>
          <p className="flex items-center gap-6">
            <OpenNow />
            {/* On a small laptop there is no room for it beside the sign on a public holiday. */}
            <a href={EMAIL_HREF} className="hidden py-1 hover:text-fg hover:underline xl:inline">
              {EMAIL}
            </a>
          </p>
        </div>
      </div>

      <header
        className={`field-dark field-band sticky top-0 z-50 border-b transition-colors duration-200 ${
          scrolled ? "border-line" : "border-transparent"
        }`}
      >
        <div className="wrap flex h-[68px] items-center justify-between gap-3 lg:h-[76px] lg:gap-5">
          <Link href="/" className="flex min-h-11 items-center" aria-label="Rams @Elec — home">
            <Logo className="h-9 w-auto lg:h-10" />
          </Link>

          <nav aria-label="Main" className="ml-auto hidden items-center gap-5 lg:flex xl:mr-3 xl:gap-8">
            <details ref={services.menu} className="menu" onPointerEnter={fetchPictures} onFocus={fetchPictures}>
              <summary className="nav-link flex items-center gap-1.5" aria-current={here("/services")}>
                Services <Chevron />
              </summary>
              <div className="menu-panel field-dark absolute inset-x-0 top-full border-t border-line">
                <div className="wrap pb-8 pt-7">
                  <ul className="grid grid-cols-3 gap-x-6 gap-y-2">
                    {SERVICE_GROUPS.map((group) => (
                      <li key={group.id}>
                        <Link href={`/services/${group.id}`} onClick={services.close} className="menu-item">
                          <span className="pane grid h-[88px] w-[88px] shrink-0 place-items-center p-2">
                            {/* eslint-disable-next-line @next/next/no-img-element -- already the right size */}
                            <img src={`/art/small/${PICTURES.get(group.id)}.webp`} alt="" width={72} height={72} loading="lazy" fetchPriority="high" className="h-[72px] w-[72px] object-contain" />
                          </span>
                          <span>
                            <strong className="font-display text-[19px] font-[650] leading-tight tracking-[-0.014em]">{group.title}</strong>
                            <span className="mt-1 block text-fine text-soft">{group.short}</span>
                          </span>
                        </Link>
                      </li>
                    ))}
                  </ul>
                  <p className="mt-6 flex items-center justify-between gap-6 border-t border-line pt-5 text-body">
                    <Link href="/services" onClick={services.close} className="link">
                      All services, and who we do them for
                    </Link>
                    <span className="text-soft">
                      Not sure what it needs? Phone{" "}
                      <a href={PHONE_HREF} className="link">
                        {PHONE_DISPLAY}
                      </a>
                    </span>
                  </p>
                </div>
              </div>
            </details>
            {NAV_LINKS.map((link) => (
              <Link key={link.href} href={link.href} aria-current={here(link.href)} className="nav-link">
                {link.label}
              </Link>
            ))}
          </nav>

          {searchButton("hidden lg:grid")}
          <a href={PHONE_HREF} className="btn-primary btn-small hidden whitespace-nowrap lg:inline-flex">
            Phone&nbsp;<span className="xl:hidden">us</span>
            <span className="hidden xl:inline">{PHONE_DISPLAY}</span>
          </a>

          <div className="flex items-center gap-2 lg:hidden">
            {searchButton("grid")}
            <details ref={phone.menu} className="menu site-menu">
              <summary className="flex h-11 items-center rounded-xl px-4 text-body font-semibold">Menu</summary>
              <nav
                aria-label="Main"
                className="menu-panel field-dark absolute inset-x-0 top-full menu-tall overflow-y-auto overscroll-contain border-t border-line"
              >
                <ul className="wrap pb-8 pt-1">
                  <li className="border-b border-line">
                    <details className="menu">
                      <summary className="flex items-center justify-between py-4 font-display text-title">
                        Services <Chevron />
                      </summary>
                      <ul className="pb-4">
                        {SERVICE_GROUPS.map((group) => (
                          <li key={group.id}>
                            <Link href={`/services/${group.id}`} onClick={phone.close} className="block py-2.5 text-body text-soft">
                              {group.title}
                            </Link>
                          </li>
                        ))}
                        <li>
                          <Link href="/services" onClick={phone.close} className="link inline-block py-2.5 text-body">
                            All services
                          </Link>
                        </li>
                      </ul>
                    </details>
                  </li>
                  {[...NAV_LINKS.slice(0, 3), { href: "/#about", label: "About us" }, ...NAV_LINKS.slice(3)].map((link) => (
                    <li key={link.href} className="border-b border-line">
                      <Link href={link.href} onClick={phone.close} aria-current={here(link.href)} className="block py-4 font-display text-title">
                        {link.label}
                      </Link>
                    </li>
                  ))}
                  <li className="flex flex-col gap-3 pt-6">
                    <a href={PHONE_HREF} className="btn-primary">
                      Phone {PHONE_DISPLAY}
                    </a>
                    <Link href="/inquire" onClick={phone.close} className="btn-outline">
                      Ask for a quote
                    </Link>
                    <OpenNow className="mt-1 text-small text-soft" />
                  </li>
                </ul>
              </nav>
            </details>
          </div>
        </div>
      </header>
      {searching && <SearchDialog onClose={() => setSearching(false)} />}
    </>
  );
}
