import assert from "node:assert/strict";
import { beforeEach, test } from "node:test";

import { answer, keep, KEEP_DAYS, kept, setAnswer, tidy, type Answer } from "@/lib/remember";

// Just enough of a browser: a cookie jar, a store and an address.
let cookie = "";
let lastSet = "";
const store = new Map<string, string>();
const browser = {
  document: {
    get cookie() {
      return cookie;
    },
    set cookie(line: string) {
      lastSet = line;
      cookie = line.split(";")[0];
    },
  },
  window: {
    location: { protocol: "https:" },
    localStorage: {
      getItem: (k: string) => store.get(k) ?? null,
      setItem: (k: string, v: string) => void store.set(k, v),
      removeItem: (k: string) => void store.delete(k),
    },
  },
};
Object.assign(globalThis, browser);
const browserSays = (no: boolean) =>
  Object.defineProperty(navigator, "globalPrivacyControl", { value: no, configurable: true });

beforeEach(() => {
  setAnswer("no");
  store.clear();
  browserSays(false);
});

test("nothing is kept without a yes", () => {
  keep("town", "Tzaneen");
  assert.equal(store.size, 0);
  assert.equal(kept("town"), null);
});

test("a yes keeps the town, and a later no deletes it", () => {
  setAnswer("yes");
  keep("town", "Tzaneen");
  assert.equal(kept<string>("town")?.value, "Tzaneen");
  setAnswer("no");
  assert.equal(store.size, 0);
});

test("what is kept ends after its days", () => {
  setAnswer("yes");
  const DAY = 24 * 60 * 60 * 1000;
  store.set("rams.town", JSON.stringify({ at: Date.now() - (KEEP_DAYS - 1) * DAY, value: "Giyani" }));
  assert.equal(kept<string>("town")?.value, "Giyani");
  store.set("rams.town", JSON.stringify({ at: Date.now() - (KEEP_DAYS + 1) * DAY, value: "Giyani" }));
  assert.equal(kept("town"), null);
  assert.equal(store.size, 0, "and it is deleted, not only hidden");
});

test("every page clears what has ended, and what no yes covers any more", () => {
  const long = Date.now() - (KEEP_DAYS + 1) * 24 * 60 * 60 * 1000;
  setAnswer("yes");
  store.set("rams.enquiry", JSON.stringify({ at: long, value: { name: "Test Person" } }));
  keep("town", "Giyani");
  tidy();
  assert.deepEqual([...store.keys()], ["rams.town"]);
  setAnswer("no");
  store.set("rams.town", JSON.stringify({ at: Date.now(), value: "Giyani" }));
  tidy();
  assert.equal(store.size, 0);
});

test("something unreadable in the store is ignored", () => {
  setAnswer("yes");
  store.set("rams.town", "{broken");
  assert.equal(kept("town"), null);
});

test("the answer is one cookie: it ends, it is not sent to other sites, it needs https", () => {
  for (const next of ["yes", "no"] satisfies Answer[]) {
    setAnswer(next);
    assert.equal(answer(), next);
    assert.match(lastSet, /^rams_remember=(yes|no); Max-Age=15552000; Path=\/; SameSite=Lax; Secure$/);
  }
});

test("a browser set to refuse sharing counts as a no, until the visitor says yes here", async () => {
  // A fresh copy of the module: somebody who has not answered yet.
  cookie = "";
  const again: string = "../src/lib/remember.ts?new";
  const fresh = (await import(again)) as typeof import("@/lib/remember");
  assert.equal(fresh.answer(), null);
  browserSays(true);
  assert.equal(fresh.answer(), "no");
  fresh.setAnswer("yes");
  assert.equal(fresh.answer(), "yes");
});
