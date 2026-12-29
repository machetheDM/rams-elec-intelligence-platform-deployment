import assert from "node:assert/strict";
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";

import { orWithout } from "@/lib/without";

const failing = (times: number) => {
  let tries = 0;
  return { load: async () => (++tries <= times ? Promise.reject(new Error("lost")) : "the part"), tries: () => tries };
};

test("an optional part that arrives late is used", async () => {
  for (const lost of [0, 1, 2]) {
    const { load, tries } = failing(lost);
    assert.equal(await orWithout(load, "nothing", [1, 1]), "the part");
    assert.equal(tries(), lost + 1);
  }
});

test("an optional part that never arrives is done without, and nothing is thrown", async () => {
  const { load, tries } = failing(Infinity);
  assert.equal(await orWithout(load, "nothing", [1, 1]), "nothing");
  assert.equal(tries(), 3);
});

test("no page fetches an optional part in a way that can take the page with it", () => {
  const files = readdirSync("src", { recursive: true, encoding: "utf8" }).filter((f) => f.endsWith(".tsx"));
  // eslint-disable-next-line security/detect-non-literal-fs-filename -- our own source files
  const code = files.map((f) => ({ f, text: readFileSync(join("src", f), "utf8") }));
  const users = code.filter(({ text }) => text.includes("next/dynamic"));
  assert.ok(users.length >= 2, "the chat and the search are fetched this way");
  for (const { f, text } of users) assert.doesNotMatch(text, /dynamic\(\s*\(\)\s*=>\s*import\(/, f);
});

test("the page waits for its error page inside a Fragment, not directly in <main>", () => {
  // Without it nothing fails: about one load in twenty of the privacy page was drawn twice.
  assert.match(readFileSync("src/app/(public)/layout.site.tsx", "utf8"), /<Fragment key="page">\{children\}<\/Fragment>/);
});

test("a doubled slash at the start of an address is straightened, and nothing else is touched", async () => {
  let run = 0;
  const after = async (pathname: string, search = "", hash = "") => {
    let now = "untouched";
    const history = { replaceState: (_state: null, _title: string, to: string) => void (now = to) };
    Object.assign(globalThis, { window: { location: { pathname, search, hash }, history } });
    // The file does its work as it is read, so each case reads it afresh.
    await import(`../src/instrumentation-client.ts?${++run}`).finally(() => Reflect.deleteProperty(globalThis, "window"));
    return now;
  };
  assert.equal(await after("//services"), "/services");
  assert.equal(await after("//"), "/");
  assert.equal(await after("///areas", "", "#town=Tzaneen"), "/areas#town=Tzaneen");
  assert.equal(await after("//questions", "?from=ad"), "/questions?from=ad");
  for (const fine of ["/", "/services", "/services//hvac"]) assert.equal(await after(fine), "untouched");
});
