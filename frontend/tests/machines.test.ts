/**
 * The machines that put themselves together, and the bakkie that drives in (lib/equipment.ts).
 * A wrong name in there raises no error in a browser: the part simply never appears, or a
 * machine stands still.
 */
import assert from "node:assert/strict";
import { readdirSync, readFileSync } from "node:fs";
import { test } from "node:test";

import { ARRIVES, COMES_FROM, moment } from "@/components/motion/drive";
import sizes from "@/content/art-sizes.json";
import { BUILDS, SERVICE_PICTURES, VEHICLES } from "@/lib/equipment";
import { SERVICE_GROUPS } from "@/lib/services";

const pictures = new Set([
  ...readdirSync("public/art"),
  ...readdirSync("public/art/half").map((name) => `half/${name}`),
]);
const there = (name: string) => pictures.has(`${name}.webp`);

test("every part of a machine arrives once, and nothing is asked to arrive that does not exist", () => {
  for (const [art, { data, steps }] of BUILDS) {
    const arriving = steps.flatMap((step) => step.parts);
    assert.deepEqual(
      [...arriving].sort(),
      data.parts.map((part) => part.name).filter((name) => name !== "ground").sort(),
      art,
    );
    assert.ok(steps.length >= 4, `${art}: ${steps.length} steps are over before anybody sees them`);
  }
});

test("every part has its picture, at half size for small machines and in full for a service's own page", () => {
  const large = new Set(Array.from(SERVICE_PICTURES.values(), (picture) => picture.art));
  for (const [art, { data }] of BUILDS) {
    assert.ok(there(art), art);
    for (const { name } of data.parts) {
      assert.ok(there(`half/${art}.${name}`), `half/${art}.${name}`);
      if (large.has(art)) assert.ok(there(`${art}.${name}`), `${art}.${name}`);
    }
  }
  for (const [art, { layers }] of VEHICLES) {
    assert.deepEqual(layers.map((one) => one.name), ["ground", "shadow", "under", "over"], art);
    for (const name of ["", ".wheels", ...layers.map((one) => `.${one.name}`)]) {
      assert.ok(there(`${art}${name}`), `${art}${name}`);
      if (name) assert.ok(there(`half/${art}${name}`), `half/${art}${name}`);
    }
  }
});

test("the finished picture was taken from the same place as its parts, or it jumps when it takes over", () => {
  const known = new Map(Object.entries(sizes));
  const all = [...Array.from(BUILDS, ([art, { data }]) => ({ art, data })), ...Array.from(VEHICLES, ([art, data]) => ({ art, data }))];
  for (const { art, data } of all) {
    const [width, height] = known.get(art) ?? [0, 0];
    const off = Math.abs((data.width / data.height) * (height / width) - 1);
    assert.ok(off < 0.005, `${art}: the shapes differ by ${(off * 100).toFixed(1)}%. Render both again.`);
  }
});

test("every service has a machine that puts itself together, or a vehicle that drives in", () => {
  for (const { id } of SERVICE_GROUPS) {
    const art = SERVICE_PICTURES.get(id)?.art ?? "";
    assert.ok(BUILDS.has(art) !== VEHICLES.has(art), id);
  }
});

test("the bakkie is not put together in front of people", () => {
  assert.ok(VEHICLES.has("bakkie") && !BUILDS.has("bakkie"));
});

test("a vehicle comes from out of sight, only ever forwards, and stands in its place with its nose level", () => {
  const way = Array.from({ length: 301 }, (_, i) => moment(i / 300));
  assert.equal(way[0].left, COMES_FROM);
  way.reduce((before, now) => {
    assert.ok(now.left <= before.left && now.speed <= before.speed, `${before.left} m, then ${now.left} m`);
    return now;
  });
  const end = moment(1);
  assert.deepEqual([end.left, end.speed], [0, 0]);
  assert.ok(Math.abs(end.nod) < 0.06, `the nose is still ${end.nod} degrees down`);
  // it brakes like a car in a yard, not like one that hits a wall
  assert.ok(Math.max(...way.map((now) => now.nod)) < 1.5);
  // the speed it says is the speed it goes, or its wheels would slip
  way.reduce((before, now) => {
    const gone = (before.left - now.left) / (ARRIVES / 1000 / 300);
    assert.ok(Math.abs(gone - (before.speed + now.speed) / 2) < 0.05, `at ${now.left} m`);
    return now;
  });
});

test("pages show machines through <Machine>, which cannot leave one out without a word", () => {
  const sources = [
    readFileSync("src/app/(public)/services/page.site.tsx", "utf8"),
    readFileSync("src/app/(public)/services/[service]/page.site.tsx", "utf8"),
    readFileSync("src/components/home/ServicesOverview.tsx", "utf8"),
    readFileSync("src/components/home/EquipmentSection.tsx", "utf8"),
  ];
  for (const source of sources) {
    const page = source.match(/export default (?:async )?function \w+/)?.[0];
    assert.match(source, /<Machine\s/, page);
    // <Art> is for icons only: public/art/small/
    for (const [, name] of source.matchAll(/<Art\s+name=\{?["`]?([^\s}]+)/g)) assert.match(name, /^small\//, page);
  }
});
