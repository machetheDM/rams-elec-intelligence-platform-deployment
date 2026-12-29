"use client";

import Link from "next/link";
import { useEffect, useId, useRef, useState, useSyncExternalStore } from "react";

import { PHONE_DISPLAY, PHONE_HREF } from "@/lib/company";
import type { Place, Verdict } from "@/lib/places";
import { answer as permission, keep, kept, subscribe } from "@/lib/remember";
import { townInAddress, withTown } from "@/lib/site";

/**
 * "Do you come to my town?" The rule and the list are in lib/places.ts, which is fetched
 * when somebody reaches for the box. What is typed goes nowhere: that is why the box has
 * no name, and why the town travels to the form behind a "#" (lib/site.ts).
 *
 * It is a plain form that opens /areas, where every district and its towns are written
 * out, so it still leads somewhere without scripts. The answer has its room from the
 * start: nothing below it moves.
 */
type Places = typeof import("@/lib/places");
let fetched: Promise<Places> | null = null;
const places = () => {
  fetched ??= import("@/lib/places").catch((error) => {
    fetched = null;
    throw error;
  });
  return fetched;
};

const LONGEST = 60;

interface Answer {
  words: string;
  verdict: Verdict | "unknown";
  town: string;
  /** It was on this device already. Keeping it again would start its 30 days again. */
  old?: boolean;
}

/** What the rule says about one name, in words. */
async function lookUp(name: string): Promise<Answer> {
  try {
    const { find, reply } = await places();
    const place = find(name);
    return { words: reply(place), verdict: place?.verdict ?? "unknown", town: place?.name ?? "" };
  } catch {
    return { words: `We could not check that just now. Phone us on ${PHONE_DISPLAY}.`, verdict: "unknown", town: "" };
  }
}

export default function TownFinder({ compact = false }: { compact?: boolean }) {
  const id = useId();
  const [text, setText] = useState("");
  const [options, setOptions] = useState<Place[]>([]);
  const [at, setAt] = useState(-1);
  const [answer, setAnswer] = useState<Answer | null>(null);
  const box = useRef<HTMLInputElement>(null);
  const latest = useRef("");

  // Also when the yes comes after the town.
  const said = useSyncExternalStore(subscribe, permission, () => null);
  useEffect(() => {
    if (said === "yes" && answer?.verdict === "yes" && !answer.old) keep("town", answer.town);
  }, [said, answer]);

  const check = (name: string) => {
    const typed = name.trim();
    setOptions([]);
    setAt(-1);
    latest.current = typed;
    if (typed) void lookUp(typed).then(setAnswer);
    else box.current?.focus();
  };

  // A town in the address (/areas#town=Tzaneen), or the one this device remembers.
  useEffect(() => {
    const fill = (town: unknown, old = false) => {
      if (typeof town !== "string" || !town) return;
      setText(town);
      void lookUp(town).then((found) => setAnswer({ ...found, old }));
    };
    // The search can name another town while this page is open.
    const again = () => {
      fill(townInAddress());
      if (townInAddress()) box.current?.scrollIntoView({ block: "center" });
    };
    // Typed before this script was there. The next drawing would wipe it.
    const early = box.current?.value;
    if (townInAddress()) fill(townInAddress());
    else if (early) setText(early);
    else fill(kept("town")?.value, true);
    window.addEventListener("hashchange", again);
    return () => window.removeEventListener("hashchange", again);
  }, []);

  const type = async (next: string) => {
    setText(next);
    setAt(-1);
    latest.current = next;
    try {
      const { suggest } = await places();
      // Only the answer to the last letter typed counts.
      if (latest.current === next) setOptions(suggest(next));
    } catch {
      setOptions([]);
    }
  };

  const pick = (place: Place) => {
    setText(place.name);
    check(place.name);
  };

  const onKeyDown = (event: React.KeyboardEvent) => {
    if (!options.length) return;
    const last = options.length - 1;
    if (event.key === "ArrowDown") setAt((i) => (i >= last ? 0 : i + 1));
    else if (event.key === "ArrowUp") setAt((i) => (i <= 0 ? last : i - 1));
    else if (event.key === "Escape") setOptions([]);
    else if (event.key === "Enter" && at >= 0) {
      const place = options.at(at);
      if (place) pick(place);
    } else return;
    event.preventDefault();
  };

  return (
    <div className={compact ? "finder" : "finder finder-wide"}>
      <form
        action="/areas"
        method="get"
        onSubmit={(event) => {
          event.preventDefault();
          check(text);
        }}
      >
        <label htmlFor={`${id}-town`} className="font-display text-title text-fg">
          Do we come to your town?
        </label>
        <div className="relative mt-3 flex gap-2">
          <input
            ref={box}
            id={`${id}-town`}
            type="text"
            maxLength={LONGEST}
            autoComplete="off"
            autoCapitalize="words"
            spellCheck={false}
            placeholder="Type a town or city"
            className="input min-w-0 flex-1"
            role="combobox"
            aria-autocomplete="list"
            aria-expanded={options.length > 0}
            aria-controls={`${id}-list`}
            aria-activedescendant={at >= 0 ? `${id}-${at}` : undefined}
            value={text}
            onFocus={() => void places().catch(() => null)}
            onChange={(event) => void type(event.target.value)}
            onKeyDown={onKeyDown}
            onBlur={() => setOptions([])}
          />
          <button type="submit" className="btn-primary px-7">
            Check
          </button>
          <ul id={`${id}-list`} role="listbox" aria-label="Towns" hidden={!options.length} className="finder-list surface">
            {options.map((place, i) => (
              <li
                key={place.name}
                id={`${id}-${i}`}
                role="option"
                aria-selected={i === at}
                // Pressing would take the focus from the box, and that closes the list first.
                onPointerDown={(event) => event.preventDefault()}
                onClick={() => pick(place)}
              >
                {place.name}
              </li>
            ))}
          </ul>
        </div>
      </form>

      <div role="status" className="finder-answer text-body">
        {answer ? (
          <>
            <p className="font-semibold text-fg">{answer.words}</p>
            <p className="mt-1">
              {answer.verdict === "yes" ? (
                <Link href={withTown("/inquire", answer.town)} className="link">
                  Ask for a quote
                </Link>
              ) : (
                <a href={PHONE_HREF} className="link">
                  Phone {PHONE_DISPLAY}
                </a>
              )}
            </p>
          </>
        ) : (
          <p className="text-soft">We come to every town and city in Limpopo, and to Pretoria.</p>
        )}
      </div>
    </div>
  );
}
