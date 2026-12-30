"use client";

import Link from "next/link";
import { useEffect, useMemo, useRef, useState } from "react";

import { PHONE_DISPLAY, PHONE_HREF } from "@/lib/company";
import { search } from "@/lib/search";
import { SERVICE_GROUPS } from "@/lib/services";

/**
 * The site search (lib/search.ts): it looks through the site's own words in this browser,
 * so what is typed goes nowhere. Fetched the first time somebody opens it.
 *
 * A native <dialog>: the browser keeps the focus inside and puts it back where it was
 * afterwards. Arrow keys walk the results, as they do in a search engine.
 */
const START = SERVICE_GROUPS.map((s) => ({ kind: "Service" as const, title: s.title, href: `/services/${s.id}`, about: s.summary }));

export default function SearchDialog({ onClose }: { onClose: () => void }) {
  const dialog = useRef<HTMLDialogElement>(null);
  const [text, setText] = useState("");
  const typed = text.trim();
  const hits = useMemo(() => search(typed), [typed]);
  const list = typed.length < 2 ? START : hits;

  useEffect(() => {
    const el = dialog.current;
    // A phone from before 2022 has no window to open. The page of questions is the next best.
    if (el && !el.showModal) window.location.assign("/questions");
    else if (el && !el.open) el.showModal();
  }, []);

  const follow = (event: React.MouseEvent, href: string) => {
    dialog.current?.close();
    // Within the page we are on, let the browser go there: Next only changes the address,
    // and then the question stays closed and the town is not looked up.
    const [page, part] = href.split("#");
    if (!part || page !== window.location.pathname) return;
    event.preventDefault();
    window.location.hash = part;
  };

  const keys = (event: React.KeyboardEvent) => {
    if (event.key === "Escape") {
      // A search box keeps the first Escape for itself, to clear its text. One press closes.
      event.preventDefault();
      dialog.current?.close();
    }
    if (event.key !== "ArrowDown" && event.key !== "ArrowUp") return;
    const stops = [...(dialog.current?.querySelectorAll<HTMLElement>("input, .hit") ?? [])];
    const here = stops.indexOf(document.activeElement as HTMLElement);
    const next = stops.at((here + (event.key === "ArrowDown" ? 1 : -1)) % stops.length);
    next?.focus();
    event.preventDefault();
  };

  return (
    <dialog
      ref={dialog}
      aria-label="Search this site"
      className="search field-light"
      onClose={onClose}
      onKeyDown={keys}
      // A press on the dimmed page around it lands on the dialog itself.
      onClick={(event) => event.target === dialog.current && dialog.current.close()}
    >
      <form
        className="flex items-center gap-3 border-b border-line p-3 pl-5"
        onSubmit={(event) => {
          event.preventDefault();
          dialog.current?.querySelector<HTMLAnchorElement>(".hit")?.click();
        }}
      >
        <input
          type="search"
          aria-label="Search this site"
          placeholder="Search this site"
          autoComplete="off"
          maxLength={80}
          autoFocus
          value={text}
          onChange={(event) => setText(event.target.value)}
          className="search-box min-w-0 flex-1"
        />
        <button type="button" onClick={() => dialog.current?.close()} className="btn-outline btn-small">
          Close
        </button>
      </form>

      <p role="status" className="px-5 pt-4 text-small text-soft">
        {typed.length < 2
          ? "What we do"
          : hits.length
            ? `${hits.length === 1 ? "One result" : `${hits.length} results`} for “${typed}”`
            : `Nothing on this site matches “${typed}”.`}
      </p>
      {list.length > 0 ? (
        <ul className="p-2 pb-3">
          {list.map((hit) => (
            <li key={hit.href}>
              <Link href={hit.href} onClick={(event) => follow(event, hit.href)} className="hit">
                <span className="flex items-baseline justify-between gap-4">
                  <strong className="text-body">{hit.title}</strong>
                  <span className="shrink-0 text-fine text-soft">{hit.kind}</span>
                </span>
                <span className="hit-about text-small text-soft">{hit.about}</span>
              </Link>
            </li>
          ))}
        </ul>
      ) : (
        <p className="px-5 pb-6 pt-1 text-body">
          Ask us instead:{" "}
          <a href={PHONE_HREF} className="link">
            {PHONE_DISPLAY}
          </a>
        </p>
      )}
    </dialog>
  );
}
