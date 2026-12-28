/**
 * What this site may keep on the visitor's own device, and the visitor's answer to that.
 *
 * NOTHING IS KEPT UNTIL THE VISITOR PRESSES ACCEPT. Then two things only: the town they
 * checked, and an enquiry they have not finished. Neither is sent anywhere.
 *
 * The answer itself is one cookie, because a cookie ends by itself. The rest is in
 * localStorage, because a cookie would be sent with every request and those details need
 * never leave the device.
 *
 * To keep anything else, add it to SAVED: the privacy page prints that list, and the
 * notice is only true while the list is complete.
 */
export type Answer = "yes" | "no";

export const ANSWER_COOKIE = "rams_remember";
export const ANSWER_DAYS = 180;
export const KEEP_DAYS = 30;

export const SAVED = [
  { key: "town", what: "The town you checked", why: "So you do not have to type it again." },
  {
    key: "enquiry",
    what: "An enquiry you have not finished",
    why: "So you can finish it later. It is deleted as soon as it is sent.",
  },
] as const;
export type SavedKey = (typeof SAVED)[number]["key"];

const DAY_MS = 24 * 60 * 60 * 1000;
const slot = (key: SavedKey) => `rams.${key}`;

// ---------------------------------------------------------------------------
// The answer
// ---------------------------------------------------------------------------

/** For this visit, in case the browser refuses cookies: ask once, not on every page. */
let thisVisit: Answer | null = null;
let asking = false;

const listeners = new Set<() => void>();
const changed = () => listeners.forEach((tell) => tell());

export function subscribe(tell: () => void): () => void {
  listeners.add(tell);
  window.addEventListener("storage", tell);
  return () => {
    listeners.delete(tell);
    window.removeEventListener("storage", tell);
  };
}

/** The visitor's answer, or null if they have not been asked yet. */
export function answer(): Answer | null {
  const kept = document.cookie
    .split("; ")
    .find((c) => c.startsWith(`${ANSWER_COOKIE}=`))
    ?.slice(ANSWER_COOKIE.length + 1);
  if (kept === "yes" || kept === "no") return kept;
  if (thisVisit) return thisVisit;
  // Global Privacy Control: the browser has already said no for them.
  return (navigator as { globalPrivacyControl?: boolean }).globalPrivacyControl === true ? "no" : null;
}

export function setAnswer(next: Answer): void {
  thisVisit = next;
  asking = false;
  const secure = window.location.protocol === "https:" ? "; Secure" : "";
  document.cookie = `${ANSWER_COOKIE}=${next}; Max-Age=${ANSWER_DAYS * 24 * 60 * 60}; Path=/; SameSite=Lax${secure}`;
  if (next === "no") SAVED.forEach(({ key }) => forget(key));
  changed();
}

/** "Cookie settings" in the footer opens the question again. */
export const isAsking = () => asking;
export function ask(open: boolean): void {
  asking = open;
  changed();
}

// ---------------------------------------------------------------------------
// The things kept. Every one of them needs a yes, and is deleted after KEEP_DAYS.
// ---------------------------------------------------------------------------

export interface Kept<T> {
  at: number;
  value: T;
}

export function kept<T>(key: SavedKey): Kept<T> | null {
  if (answer() !== "yes") return null;
  try {
    const found = JSON.parse(window.localStorage.getItem(slot(key)) ?? "null") as Kept<T> | null;
    if (!found || typeof found.at !== "number") return null;
    if (Date.now() - found.at < KEEP_DAYS * DAY_MS) return found;
    window.localStorage.removeItem(slot(key));
  } catch {
    // Storage is blocked, or somebody else's data is in the way. Same as nothing kept.
  }
  return null;
}

export function keep(key: SavedKey, value: unknown): void {
  if (answer() !== "yes") return;
  try {
    window.localStorage.setItem(slot(key), JSON.stringify({ at: Date.now(), value }));
  } catch {
    return;
  }
  changed();
}

/** On every page: unlike a cookie, these do not end by themselves. */
export function tidy(): void {
  const yes = answer() === "yes";
  SAVED.forEach(({ key }) => (yes ? kept(key) : forget(key)));
}

export function forget(key: SavedKey): void {
  try {
    window.localStorage.removeItem(slot(key));
  } catch {
    return;
  }
  changed();
}
