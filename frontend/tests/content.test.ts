import assert from "node:assert/strict";
import { readdirSync } from "node:fs";
import { test } from "node:test";

import widths from "@/content/photo-widths.json";
import { ADDRESS_LINES, HOURS_LINES } from "@/lib/company";
import { CUSTOMERS } from "@/lib/customers";
import imageLoader from "@/lib/image-loader";
import { PHOTOS } from "@/lib/photos";
import { QUESTIONS } from "@/lib/questions";
import { business, questionsSchema } from "@/lib/schema";
import { search } from "@/lib/search";
import { SERVICE_GROUPS } from "@/lib/services";

const services = new Set(SERVICE_GROUPS.map((s) => s.id));

test("questions: one id each, about a service that exists", () => {
  const ids = QUESTIONS.map((q) => q.id);
  assert.equal(new Set(ids).size, ids.length);
  for (const q of QUESTIONS) assert.ok(q.about === "general" || services.has(q.about), q.id);
  for (const s of services) assert.ok(QUESTIONS.some((q) => q.about === s), `no question about ${s}`);
});

test("questions: no price, no arrival time, no guarantee", () => {
  for (const q of QUESTIONS) {
    assert.doesNotMatch(q.answer, /\bR\s?\d|\bfree\b|guarantee|warranty|24\/7|same day|within \w+ (minute|hour)/i, q.id);
  }
});

test("customers: every need points to a service that exists", () => {
  for (const c of CUSTOMERS) for (const n of c.needs) assert.ok(services.has(n.service), `${c.id}: ${n.what}`);
});

test("photos: every copy of every photo is there, and no others", () => {
  const wanted = Object.values(PHOTOS).flatMap(({ src }) => widths.map((width) => imageLoader({ src, width })));
  assert.deepEqual(readdirSync("public/photos").map((name) => `/photos/${name}`).sort(), wanted.sort());
  for (const { src } of Object.values(PHOTOS)) assert.ok(wanted.includes(src), src);
});

test("photos: a screen gets the smallest copy that fills it", () => {
  const { src } = PHOTOS.coldStock;
  assert.equal(imageLoader({ src, width: 390 }), "/photos/cold-stock-640.webp");
  assert.equal(imageLoader({ src, width: 1200 }), "/photos/cold-stock-1200.webp");
  assert.equal(imageLoader({ src, width: 3840 }), "/photos/cold-stock-1920.webp");
  assert.equal(imageLoader({ src: "/brand/re-logo.svg", width: 640 }), "/brand/re-logo.svg");
});

test("search engines are told what the page says, and nothing more", () => {
  assert.equal(business.address.streetAddress, ADDRESS_LINES[0]);
  assert.equal(business.address.addressLocality, "Polokwane");
  assert.equal(business.address.addressRegion, "Limpopo");
  assert.match(business.address.postalCode, /^\d{4}$/);
  assert.deepEqual(
    business.openingHoursSpecification.map((h) => `${h.opens} – ${h.closes}`),
    HOURS_LINES.map((h) => h.time),
  );
  assert.equal(business.openingHoursSpecification.flatMap((h) => h.dayOfWeek).length, 7);
  assert.doesNotMatch(JSON.stringify([business, questionsSchema(QUESTIONS)]), /rating|review|priceRange/i);
});

for (const [typed, first] of [
  ["fridge", "/services/refrigeration"],
  ["fridges not cold", "/services/refrigeration"],
  ["aircon", "/services/hvac"],
  ["db board", "/services/electrical"],
  ["generator", "/services/backup-power"],
  ["oven", "/services/kitchen-equipment"],
  ["ice machine", "/services/kitchen-equipment"],
  ["no power", "/services/emergency"],
  ["selling my house certificate", "/questions#selling"],
  ["sunday", "/questions#sunday"],
  ["tzaneen", "/areas#town=Tzaneen"],
  ["makhado", "/areas#town=Louis%20Trichardt"],
  ["price", "/inquire"],
  ["opening hours", "/#contact"],
  ["cookies", "/privacy"],
]) {
  test(`search: "${typed}" -> ${first}`, () => {
    const hits = search(typed);
    assert.equal(hits[0]?.href, first, hits.map((h) => h.href).join(" "));
  });
}

test("search: nothing for nothing, and nothing invented", () => {
  for (const typed of ["", "a", "xyzzy", "solar"]) assert.deepEqual(search(typed), [], typed);
});
