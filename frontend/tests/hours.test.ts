import assert from "node:assert/strict";
import { test } from "node:test";

import { openState, publicHolidays, WEEK } from "@/lib/hours";

// A visitor in another country must see the same answer.
process.env.TZ = "America/New_York";

/** gov.za, "Public holidays in South Africa", read on 28 December 2026. */
const OFFICIAL = new Map([
  [2026, "01-01 03-21 04-03 04-06 04-27 05-01 06-16 08-09 08-10 09-24 12-16 12-25 12-26"],
  // 27 December 2027 is not in that page's list but follows from the rule it states, and is
  // in the gazetted 2027 school calendar.
  [2027, "01-01 03-21 03-22 03-26 03-29 04-27 05-01 06-16 08-09 09-24 12-16 12-25 12-26 12-27"],
]);

test("public holidays are the official ones", () => {
  for (const [year, days] of OFFICIAL) {
    assert.deepEqual([...publicHolidays(year)].sort(), days.split(" ").map((d) => `${year}-${d}`));
  }
});

test("every day of the week has hours", () => {
  assert.deepEqual(WEEK.map((d) => d.day).sort(), [0, 1, 2, 3, 4, 5, 6]);
});

for (const [at, words] of [
  ["2026-12-28T06:59:00", "Opens at 07:00"],
  ["2026-12-28T07:00:00", "Open until 18:00"],
  ["2026-12-28T17:59:00", "Open until 18:00"],
  ["2026-12-28T18:00:00", "Opens tomorrow at 07:00"],
  ["2026-11-07T10:00:00", "Open until 16:00"], // a Saturday
  ["2026-11-08T13:59:00", "Open until 14:00"], // a Sunday
  ["2026-11-08T23:30:00", "Opens tomorrow at 07:00"],
  ["2026-12-24T19:00:00", "Public holiday tomorrow: phone to check"], // Christmas Day is next
  ["2026-12-25T10:00:00", "Public holiday: phone to check"],
  ["2026-08-10T10:00:00", "Public holiday: phone to check"], // the Monday after
  ["2026-12-31T23:00:00", "Public holiday tomorrow: phone to check"], // New Year's Day is next, in another year
]) {
  test(`${at} in South Africa: ${words}`, () => {
    assert.equal(openState(new Date(`${at}+02:00`)).words, words);
  });
}
