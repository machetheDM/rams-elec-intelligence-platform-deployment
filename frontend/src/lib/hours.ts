import { HOURS_LINES } from "@/lib/company";

/**
 * "Open now", worked out from the hours in lib/company.ts.
 *
 * South Africa is two hours ahead of UTC all year, so the answer is right whatever time
 * zone the visitor is in. The company has given no hours for public holidays: on
 * those days the site says to phone, and does not guess.
 *
 * It says when we open, not "closed": this stands beside "Phone us, any day of the week",
 * and somebody with a dead cold room at eight in the evening must not read that as a no.
 */
const DAYS = new Map<string, readonly number[]>([
  ["Mon – Fri", [1, 2, 3, 4, 5]],
  ["Saturday", [6]],
  ["Sunday", [0]],
]);

export interface DayHours {
  /** The line in company.ts it came from. */
  line: string;
  /** 0 is Sunday. */
  day: number;
  opens: string;
  closes: string;
}

/** Stops the build, rather than show wrong hours, if a line in company.ts cannot be read. */
export const WEEK: readonly DayHours[] = HOURS_LINES.flatMap(({ days, time }) => {
  const on = DAYS.get(days);
  const [opens = "", closes = ""] = time.split(" – ");
  if (!on || !/^\d\d:\d\d$/.test(opens) || !/^\d\d:\d\d$/.test(closes) || opens >= closes) {
    throw new Error(`lib/hours.ts cannot read "${days}: ${time}"`);
  }
  return on.map((day) => ({ line: days, day, opens, closes }));
});

const DAY_MS = 24 * 60 * 60 * 1000;
const iso = (ms: number) => new Date(ms).toISOString().slice(0, 10);

/** Easter Sunday in the Gregorian calendar (the Meeus/Jones/Butcher method). */
function easter(year: number): number {
  const a = year % 19;
  const b = Math.floor(year / 100);
  const c = year % 100;
  const h = (19 * a + b - Math.floor(b / 4) - Math.floor((b - Math.floor((b + 8) / 25) + 1) / 3) + 15) % 30;
  const l = (32 + 2 * (b % 4) + 2 * Math.floor(c / 4) - h - (c % 4)) % 7;
  const m = Math.floor((a + 11 * h + 22 * l) / 451);
  const n = h + l - 7 * m + 114;
  return Date.UTC(year, Math.floor(n / 31) - 1, (n % 31) + 1);
}

/**
 * South Africa's public holidays, as "2026-12-25". A holiday on a Sunday makes the Monday
 * one too (Public Holidays Act 36 of 1994). Days declared for one year only, such as an
 * election, are not here.
 */
export function publicHolidays(year: number): Set<string> {
  const fixed = ["01-01", "03-21", "04-27", "05-01", "06-16", "08-09", "09-24", "12-16", "12-25", "12-26"];
  const days = [
    ...fixed.map((d) => Date.parse(`${year}-${d}T00:00:00Z`)),
    easter(year) - 2 * DAY_MS,
    easter(year) + DAY_MS,
  ];
  return new Set(days.flatMap((d) => (new Date(d).getUTCDay() === 0 ? [iso(d), iso(d + DAY_MS)] : [iso(d)])));
}

export interface OpenState {
  /** null on a public holiday: the hours are not known. */
  open: boolean | null;
  words: string;
}

export function openState(now: Date): OpenState {
  const here = now.getTime() + 2 * 60 * 60 * 1000;
  const time = new Date(here).toISOString().slice(11, 16);
  const hoursOn = (ms: number) =>
    publicHolidays(new Date(ms).getUTCFullYear()).has(iso(ms))
      ? undefined
      : WEEK.find((h) => h.day === new Date(ms).getUTCDay());

  const today = hoursOn(here);
  if (!today) return { open: null, words: "Public holiday: phone to check" };
  if (time < today.opens) return { open: false, words: `Opens at ${today.opens}` };
  if (time < today.closes) return { open: true, words: `Open until ${today.closes}` };
  const tomorrow = hoursOn(here + DAY_MS);
  return { open: false, words: tomorrow ? `Opens tomorrow at ${tomorrow.opens}` : "Public holiday tomorrow: phone to check" };
}
