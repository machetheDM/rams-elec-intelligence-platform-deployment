import assert from "node:assert/strict";
import { test } from "node:test";

import { answer } from "@/lib/chat/engine";
import { PHONE_DISPLAY } from "@/lib/company";

// What the Python service answers without a model, to every question in its test sets.
import cases from "../../services/chatbot/eval/answers.json" with { type: "json" };

interface Case {
  question: string;
  earlier?: string[];
  kind: string;
  reason: string | null;
  reply: string;
  sources: string[];
}
const CASES: Case[] = cases;

test(`the browser's copy gives the service's answer to all ${CASES.length} questions`, () => {
  assert.ok(CASES.length > 300);
  const different = CASES.flatMap((wanted) => {
    const got = answer(wanted.question, wanted.earlier);
    const same =
      got.kind === wanted.kind &&
      got.reason === wanted.reason &&
      got.reply === wanted.reply &&
      got.sources.map((s) => s.id).join() === wanted.sources.join();
    return same ? [] : [{ question: wanted.question, wanted: wanted.reply, got: got.reply, kind: got.kind }];
  });
  assert.deepEqual(different.slice(0, 5), [], `${different.length} answers differ`);
});

test("what it cannot answer always leads to a person", () => {
  const odd = ["", "   ", "?", "🔥🔥🔥", "你好", "a".repeat(5000), "(((((", "\\d+$", "<script>alert(1)</script>", "__proto__", "constructor"];
  for (const text of odd) {
    const { kind, reply } = answer(text, [text, "constructor"]);
    assert.ok(reply.includes(PHONE_DISPLAY) || reply.startsWith("Hello."), `${text} -> ${reply}`);
    assert.doesNotMatch(reply, /undefined|null|NaN/, `${kind}: ${reply}`);
  }
});

test("nothing a visitor types is repeated back", () => {
  const { reply } = answer("Do you fix a zorblatt in Tzaneen for Thandi Nkosi?");
  assert.doesNotMatch(reply, /zorblatt|thandi|nkosi/i);
});
