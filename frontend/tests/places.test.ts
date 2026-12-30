import assert from "node:assert/strict";
import { test } from "node:test";

import names from "@/content/places.json";
import { AREAS_SERVED } from "@/lib/areas";
import { find, reply, suggest } from "@/lib/places";

test("every town the site names gets a yes, under each of its names", () => {
  for (const area of AREAS_SERVED) {
    for (const town of area.towns) {
      for (const name of town.split(/[()]/).filter((n) => n.trim())) {
        assert.equal(find(name)?.verdict, "yes", name);
      }
    }
  }
});

test("no place in Gauteng or another province gets a yes, except Pretoria", () => {
  for (const name of [...names.gauteng, ...names.elsewhere, "Gauteng"]) {
    assert.notEqual(find(name)?.verdict, "yes", name);
    assert.doesNotMatch(reply(find(name)), /^Yes/, name);
  }
  assert.equal(find("Pretoria")?.verdict, "yes");
});

test("a part of Pretoria is told to phone and check", () => {
  for (const name of names.pretoria) assert.match(reply(find(name)), /check that we come to/, name);
});

test("no name is in two lists", () => {
  const all = Object.values(names).flat();
  assert.deepEqual(all.filter((n, i) => all.indexOf(n) !== i), []);
});

for (const [typed, expected] of [
  ["tzanen", "Yes, we come to Tzaneen."],
  ["  GIYANI ", "Yes, we come to Giyani."],
  ["in Musina", "Yes, we come to Musina."],
  ["Polokwane, Limpopo", "Yes. Polokwane is our base."],
  ["bela bela", "Yes, we come to Bela-Bela."],
  ["pta", "Yes, we come to Pretoria."],
  ["Johanesburg", "Sorry, Johannesburg is outside our area. In Gauteng we work in Pretoria only."],
  ["cape town", "Sorry, Cape Town is outside our area. We work in Limpopo and in Pretoria."],
]) {
  test(`"${typed}" -> ${expected}`, () => assert.equal(reply(find(typed)), expected));
}

test("an unknown name is not guessed at", () => {
  for (const typed of ["Atlantis City", "asdfgh", "x", ""]) {
    assert.equal(find(typed), null, typed);
    assert.match(reply(find(typed)), /^We do not know that name/);
  }
});

test("suggestions start with what was typed, ours first", () => {
  assert.equal(suggest("po")[0].name, "Polokwane");
  assert.equal(suggest("tza")[0].name, "Tzaneen");
  assert.ok(suggest("trichardt").some((p) => p.name === "Louis Trichardt"));
  assert.deepEqual(suggest("p"), []);
  assert.ok(suggest("ma").length <= 6);
});
