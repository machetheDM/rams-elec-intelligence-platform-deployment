"use client";

import { useSyncExternalStore } from "react";

import { answer, ask, forget, kept, SAVED, subscribe } from "@/lib/remember";

/** What this device holds for this site right now, read from the device, with a way out. */
const snapshot = () =>
  JSON.stringify({ said: answer(), held: SAVED.map(({ key }) => kept<unknown>(key)?.value ?? null) });

export default function SavedHere() {
  const { said, held } = JSON.parse(
    useSyncExternalStore(subscribe, snapshot, () => '{"said":null,"held":[]}'),
  ) as { said: string | null; held: unknown[] };

  return (
    <div className="surface mt-6 p-6 sm:p-7">
      <h3 className="font-display text-title">On this device now</h3>
      <p className="mt-2 text-body text-soft">
        {said === "yes"
          ? "You accepted. This is what the site has kept:"
          : said === "no"
            ? "Your answer is no, so nothing else is kept."
            : "You have not answered yet, so nothing is kept."}
      </p>
      {said === "yes" && (
        <ul className="mt-3 border-b border-line">
          {SAVED.map(({ key, what }, i) => {
            const value = held.at(i);
            return (
              <li key={key} className="flex min-h-[60px] flex-wrap items-center justify-between gap-x-6 border-t border-line py-2 text-body">
                <span>
                  {what}: <strong>{value ? (typeof value === "string" ? value : "yes") : "nothing"}</strong>
                </span>
                {Boolean(value) && (
                  <button type="button" onClick={() => forget(key)} className="link min-h-[44px]">
                    Delete it
                  </button>
                )}
              </li>
            );
          })}
        </ul>
      )}
      <button type="button" onClick={() => ask(true)} className="btn-outline btn-small mt-5">
        Change my answer
      </button>
    </div>
  );
}
