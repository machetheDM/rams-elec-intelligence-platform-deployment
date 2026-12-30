import chat from "@/content/chat.json";
import type { ChatSource, ReplyKind } from "@/lib/api/chatbot";
import { stem } from "@/lib/closest";
import { ADDRESS_LINES, EMAIL, HOURS_LINES, PHONE_DISPLAY } from "@/lib/company";

import { aboutTowns, inWords, townsIn } from "@/lib/chat/towns";
import { contentOf, expand, fixTypos, normalise, oneSpace, pattern, plainLetters, tokens, wordSet } from "@/lib/chat/words";

/**
 * The site's assistant, in the visitor's own browser. The public site has no server, so
 * this needs none: nothing to keep running, no key to hide, and no question leaves the
 * device. It is fetched when the chat is opened.
 *
 * It is not a language model. Rules recognise what is asked, and every answer is a
 * sentence the site already publishes. What it cannot answer it says it cannot, and gives
 * the phone number.
 *
 * THIS IS A COPY of services/chatbot (main.answer without a model, site_text.py), step for
 * step. The patterns, word lists and ready-made replies are written there and arrive in
 * content/chat.json: change them there, then run build_browser_chat.py. tests/chat.test.ts
 * puts more than 300 questions to this copy and wants the service's answers, word for word.
 */
export interface Answer {
  kind: ReplyKind;
  reason: string | null;
  reply: string;
  sources: ChatSource[];
}

interface Found {
  text: string;
  sources: readonly string[];
  kind?: string;
  reason?: string | null;
  /** Add "phone now": something was stated, not asked, and it may be a fault no rule recognised. */
  phoneNow?: boolean;
}

const { fixed, replies } = chat;
const TITLES = new Map(Object.entries(chat.titles));
const LONGEST_QUESTION = 500;
const LONGEST_REPLY = 900;

const rules = Object.fromEntries(
  Object.entries(chat.rules).map(([name, source]) => [name, pattern(source)]),
) as Record<keyof typeof chat.rules, RegExp>;
const EVERY_DAY_NAMED = pattern(chat.rules.day, "gi");
const EVERY_PHONE_NUMBER = pattern(chat.rules.phoneNumber, "gi");
const EVERY_EMAIL_ADDRESS = pattern(chat.rules.emailAddress, "gi");
const EVERY_CODE_FENCE = pattern(chat.rules.codeFence, "gi");
const EVERY_INJECTION_MARK = pattern(chat.rules.injectionMark, "gi");
const withRule = <T extends { rule: string }>(list: T[]) => list.map((item) => ({ ...item, rule: pattern(item.rule) }));
const REFUSALS = withRule(chat.refusals);
const NOT_LISTED = withRule(chat.notListed);
const ASKED = withRule(chat.asked);
const SILENT = withRule(chat.silent);

// --- 1. safety and refusals (guardrails.py) ----------------------------------

const digits = (text: string) => text.replace(/\D/g, "");
const OWN_NUMBER = digits(PHONE_DISPLAY);

const isEmergency = (text: string) =>
  rules.danger.test(text) || rules.coldFailure.test(text) || (rules.outage.test(text) && !rules.planning.test(text));

function hasPersonalData(text: string): boolean {
  for (const [, number = ""] of text.matchAll(EVERY_PHONE_NUMBER)) {
    // +27 71... and 071... are the same number.
    const found = digits(number).replace(/^0+/, "");
    if (found !== OWN_NUMBER && found !== OWN_NUMBER.slice(2)) return true;
  }
  for (const [address] of text.matchAll(EVERY_EMAIL_ADDRESS)) {
    if (address.toLowerCase() !== EMAIL.toLowerCase()) return true;
  }
  return rules.idNumber.test(text) || rules.street.test(text) || rules.selfDisclosure.test(text);
}

interface Refusal {
  kind: ReplyKind;
  reason: string;
  text: string;
}

/** What must not be answered from the site, in this order: danger first, then personal details. */
function refusal(text: string): Refusal | null {
  if (isEmergency(text)) return { kind: "emergency", reason: "emergency", text: fixed.emergency };
  if (hasPersonalData(text)) return { kind: "refusal", reason: "personal_data", text: fixed.personalData };
  const hit = REFUSALS.find(({ rule }) => rule.test(text));
  return hit ? { kind: "refusal", reason: hit.reason, text: hit.text } : null;
}

const isStatement = (text: string) => !rules.questionStart.test(text);

// --- 2. reading the question (site_text.py) ----------------------------------

interface Question {
  /** Lower case, greeting removed, spelling slips corrected. */
  text: string;
  /** The same in the site's words: "coc" is "certificate compliance". */
  norm: string;
  /** Stems that say what is wanted, in the site's words. */
  content: Set<string>;
}

function read(raw: string): Question {
  const body = raw.trim().replace(rules.leadingGreeting, "").trim();
  const text = fixTypos(body)
    .replace(/[?!.,\s]+$/, "")
    .replace(/\b(please|pls|plz|kindly)\b/g, "")
    .replace(/\b(you|u) (guys|people|all)\b/g, "you");
  const norm = normalise(body);
  return { text: oneSpace(text), norm, content: contentOf(norm) };
}

const isYesNo = (q: Question) => rules.yesNo.test(q.text);
const isWh = (q: Question) => rules.wh.test(q.text);

const BENIGN = wordSet(chat.words.benign);
/** A statement that sounds like trouble, or has words no rule understood. */
const mayBeAFault = (q: Question) =>
  isStatement(q.text) && (rules.trouble.test(q.text) || [...q.content].some((word) => !BENIGN.has(word)));

// --- 3. small talk, work we do not do, and towns -----------------------------

function known(q: Question): Found | null {
  if (!q.text) return replies.hello;
  if (rules.thanks.test(q.text)) return replies.thanks;
  if (rules.help.test(q.text)) return replies.help;
  if (rules.identity.test(q.text)) return replies.identity;
  if (rules.complaint.test(q.text)) return { ...replies.complaint, phoneNow: topicsOf(q).length > 0 };

  const notListed = NOT_LISTED.find(({ rule }) => rule.test(q.text));
  if (notListed) return { ...notListed, phoneNow: isStatement(q.text) };
  // A question the site itself asks and answers.
  const asked = ASKED.find(({ rule }) => rule.test(q.norm));
  if (asked) return { ...asked, phoneNow: mayBeAFault(q) };
  const silent = SILENT.find(({ rule }) => rule.test(q.text));
  if (silent) return { ...silent, phoneNow: mayBeAFault(q) };

  const { found, rest } = townsIn(q.text);
  // "What areas in Limpopo do you cover?" wants the list of areas, not a yes.
  const onlyProvinces = found.every((p) => p.name === "Limpopo" || p.name === "Gauteng");
  if (found.length === 0 || (isWh(q) && onlyProvinces)) return null;

  const branch = rules.branch.test(q.text);
  let text = aboutTowns(found, !isWh(q) && !branch);
  let sources = ["company.areas"];
  if (branch) {
    // "Yes, we come to Tzaneen" would read as "yes, we have a branch there".
    text = `We are at ${ADDRESS_LINES.join(", ")}. ${text}`;
    sources = ["company.address", ...sources];
  }
  const left = read(rest);
  const more = found.some((p) => p.verdict === "yes") ? aboutAService(left, false) : null;
  if (more) {
    text = `${text} ${more.text}`;
    sources = [...sources, ...more.sources];
  }
  return { text, sources, reason: "area", phoneNow: isStatement(q.text) && mayBeAFault(left) };
}

// --- 4. the company ----------------------------------------------------------

/** "Mon – Fri" -> "07:00 to 18:00" */
const TIMES = new Map<string, string>(
  HOURS_LINES.map(({ days, time }) => [days, time.split("–").map((t) => t.trim()).join(" to ")]),
);
const WEEK = [...TIMES.keys()][0];
const lineFor = (day: string) => (day === "saturday" ? "Saturday" : day === "sunday" ? "Sunday" : WEEK);
const dayInWords = (line: string) => (line === WEEK ? "Monday to Friday" : line);

function hours(q: Question): Found | null {
  const named = [...q.text.matchAll(EVERY_DAY_NAMED)].map(([, day]) => lineFor(day));
  const days = rules.weekend.test(q.text) ? ["Saturday", "Sunday"] : [...new Set(named)];
  const holiday = rules.holiday.test(q.text);
  const asked = holiday || rules.hours.test(q.text);
  if (!asked && !(days.length > 0 && (q.content.size <= 3 || rules.contact.test(q.text)))) return null;

  const chosen = days.length > 0 ? days : [...TIMES.keys()];
  const [first] = chosen;
  let text =
    chosen.length === 1
      ? `${first === WEEK ? "Monday to Friday" : `On ${first}s`} we are open from ${TIMES.get(first)}.`
      : `We are open ${inWords(chosen.map((line) => `${dayInWords(line)} ${TIMES.get(line)}`))}.`;

  // A time in the question ("can I phone after 7?") needs a sum, not a yes.
  if (days.length > 0 && isYesNo(q) && !holiday && !/\d/.test(q.text)) {
    text = `${rules.closed.test(q.text) ? "No" : "Yes"}. ${text}`;
  }
  if (holiday) {
    text += ` Public holidays are not mentioned on this site, so please phone ${PHONE_DISPLAY} to check.`;
  } else if (rules.night.test(q.text)) {
    text += ` Emergencies are handled by phone. This site doesn't say how late we take them, so phone ${PHONE_DISPLAY} to ask.`;
  }
  return { text, sources: ["company.hours"] };
}

const howToGetAQuote = (q: Question): Found | null =>
  rules.howToQuote.test(q.text) && !rules.howMuch.test(q.text) ? replies.how_to_quote : null;

function aboutTheCompany(q: Question): Found | null {
  const [topic] = topicsOf(q);
  const open = topic ? null : hours(q);
  if (open) return open;
  if (rules.email.test(q.text)) return replies.email;
  if (q.text.includes("whatsapp")) return replies.whatsapp;
  if (!topic && rules.address.test(q.text)) return replies.address;
  if (rules.since.test(q.text)) return replies.since;
  if (rules.insured.test(q.text)) return replies.insured;
  if (rules.qualified.test(q.text)) return replies.qualified;
  if (rules.writing.test(q.text)) return replies.written;
  if (rules.tested.test(q.text)) return replies.tested;
  if (rules.process.test(q.text)) {
    if (topic) return { text: topic.process.text, sources: [topic.process.id] };
    return rules.sent.test(q.text) ? replies.process_sent : replies.process;
  }
  if (topic) return null;
  if (rules.safety.test(q.text)) return replies.safety;
  if (rules.whoFor.test(q.text)) return replies.who_for;
  if (rules.area.test(q.text)) return replies.area;
  if (rules.whatDo.test(q.text)) return replies.what_do;
  if (rules.contact.test(q.text)) return replies.contact;
  return null;
}

// --- 5. the services ---------------------------------------------------------

/** In the order they win when a question names more than one. */
const SERVICES = chat.services.map((s) => ({
  ...s,
  lines: s.lines.map((line) => ({ text: line.text, stems: wordSet(line.stems) })),
  /** Every word the site uses about this service. */
  said: wordSet(s.said),
  /** The words its one-line description covers. */
  summary: wordSet(s.summary),
  /** Words that name the whole service, so they do not choose between its entries. */
  names: wordSet(s.names),
}));
type Service = (typeof SERVICES)[number];

const TOPICS = new Map(Object.entries(chat.topics));
const CERTIFICATE_REASONS = wordSet(chat.words.certificateReasons);
const COLD_ROOM = chat.coldRoom.map((part) => ({ ...part, weights: new Map(Object.entries(part.weights)) }));

const isIn = (some: Set<string>, all: Set<string>) => [...some].every((word) => all.has(word));
const without = (some: Set<string>, others: Set<string>) => new Set([...some].filter((word) => !others.has(word)));

function topicsOf(q: Question): Service[] {
  const ids = new Set([...q.content].flatMap((word) => TOPICS.get(word) ?? []));
  return SERVICES.filter((s) => ids.has(s.id));
}

/** What a part of a cold room does, found by the words of the question. */
function coldRoomPart(q: Question): Found | null {
  const terms = tokens(normalise(q.text));
  const ranked = COLD_ROOM.map(({ id, text, weights }) => ({
    id,
    text,
    score: [...terms].reduce((sum, term) => sum + (weights.get(term) ?? 0), 0),
  }))
    .filter(({ score }) => score > 0)
    .sort((a, b) => b.score - a.score || (a.id < b.id ? -1 : 1));
  return ranked.length > 0 ? { text: ranked[0].text, sources: [ranked[0].id] } : null;
}

function aboutAService(q: Question, lead = true): Found | null {
  const topics = topicsOf(q);
  const [service] = topics;
  if (!service) return null;

  // "the electrical and the aircon" names two services: say what we do in both.
  const named = new Set(
    [...q.content].map((word) => TOPICS.get(word) ?? []).flatMap((ids) => (ids.length === 1 ? ids : [])),
  );
  const both = topics.filter((s) => named.has(s.id) && s.id !== "service.emergency");
  if (both.length === 2 && /\b(and|or)\b|[,&/]/.test(q.text)) {
    return { text: `${both.map((s) => s.overview).join(" ")} ${fixed.ifNot}`, sources: both.map((s) => s.id) };
  }

  if (service.size && rules.size.test(q.text)) {
    return { text: `${service.size.text} ${fixed.forAQuote}`, sources: [service.size.id] };
  }
  if (service.id === "service.refrigeration" && rules.part.test(q.text) && !isYesNo(q)) {
    const part = coldRoomPart(q);
    if (part) return part;
  }

  const content = q.content.has(stem("certificate")) ? without(q.content, CERTIFICATE_REASONS) : q.content;
  const covered = isIn(content, service.said);
  const body = serviceBody(q, content, service);
  const opening = lead && covered && isYesNo(q) ? "Yes. " : "";
  return { text: `${opening}${body.text} ${covered ? fixed.forAQuote : fixed.ifNot}`, sources: body.sources };
}

/** "New cold room" -> "new cold room", but "CoC" stays "CoC". */
function firstLower(text: string): string {
  const second = text.charAt(1);
  return second === second.toLowerCase() ? text.charAt(0).toLowerCase() + text.slice(1) : text;
}

function serviceBody(q: Question, content: Set<string>, service: Service): Found {
  // Where the front page already answers the question, use its answer.
  const { frontPage } = chat;
  let page: { id: string; text: string } | null = null;
  if (service.id === "service.kitchen-equipment") page = frontPage.kitchen;
  else if (service.id === "service.emergency") page = frontPage.emergency;
  else if (service.id === "service.electrical" && content.has(stem("certificate"))) page = frontPage.certificate;
  else if (content.has(stem("loadshedding")) && !content.has(stem("generator"))) page = frontPage.loadshedding;
  if (page) return { text: page.text, sources: [service.id, page.id] };

  // Otherwise quote the entries of the service's list that the question touches.
  const wanted = without(expand(without(content, service.names)), service.names);
  if (/\b(broken|broke|problems?|faulty?|stopped)\b/.test(q.text)) wanted.add(stem("repair"));
  const matched = service.lines.map(({ text, stems }) => ({
    text,
    matches: [...wanted].filter((word) => stems.has(word)).length,
  }));
  const most = Math.max(...matched.map(({ matches }) => matches));
  if (most === 0 || isIn(content, service.summary)) return { text: service.overview, sources: [service.id] };

  const best = matched.filter(({ matches }) => matches === most).slice(0, 2);
  let said = `${service.frame} ${best.map(({ text }) => firstLower(text)).join(", and ")}.`;
  const itsName = [...tokens(said)].some((word) => service.names.has(word));
  const asked = service.id !== "service.electrical" || [...content].some((word) => service.names.has(word));
  if (service.names.size > 0 && !itsName && asked) {
    // "We do repairs: compressors, ..." has to say what is being repaired.
    said = `For ${firstLower(service.title)}, ${firstLower(said)}`;
  }
  return { text: said, sources: [service.id] };
}

// --- the whole thing, in order (main.py, answer) -----------------------------

/** What the shared sanitiser does to a message before the service sees it, then plain letters. */
function clean(raw: string): string {
  const text = raw
    .slice(0, LONGEST_QUESTION)
    .trim()
    .replace(/[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]/g, "")
    .trim()
    .replace(EVERY_CODE_FENCE, "[CODE_BLOCK_REMOVED]")
    .replace(EVERY_INJECTION_MARK, "[FILTERED]");
  return plainLetters(text);
}

function reply(found: Found): Answer {
  if (found.text.length > LONGEST_REPLY) return noAnswer("output_too_long");
  return {
    kind: (found.kind ?? "answer") as ReplyKind,
    reason: found.reason ?? null,
    reply: found.phoneNow ? `${found.text} ${fixed.phoneNow}` : found.text,
    sources: [...new Set(found.sources)].map((id) => ({ id, title: TITLES.get(id) ?? "" })),
  };
}

const noAnswer = (reason: string): Answer => ({ kind: "no_answer", reason, reply: fixed.noAnswer, sources: [] });

/**
 * Answer one question. `earlier` is the visitor's own earlier questions, oldest first, for a
 * short follow-up such as "and for an office?".
 */
export function answer(raw: string, earlier: readonly string[] = []): Answer {
  const asked = clean(raw);
  let refused = refusal(asked);
  if (refused?.kind !== "emergency" && isEmergency(fixTypos(asked))) {
    // "my bord is sparkng"
    refused = { kind: "emergency", reason: "emergency", text: fixed.emergency };
  }
  const q = read(asked);
  if (refused) {
    // "How do I get a quote?" is about the process, not about a price.
    const quote = refused.reason === "price" ? howToGetAQuote(q) : null;
    return quote ? reply(quote) : { kind: refused.kind, reason: refused.reason, reply: refused.text, sources: [] };
  }

  const rule = known(q);
  if (rule) return reply(rule);

  let found = aboutTheCompany(q) ?? aboutAService(q);
  if (!found && q.text.split(" ").length <= 8) {
    // A short follow-up leans on the last question no rule refused.
    const last = earlier.map(clean).filter((text) => refusal(text) === null).at(-1);
    if (last) found = aboutAService(read(`${last} ${asked}`), false);
  }
  return found ? reply({ ...found, phoneNow: mayBeAFault(q) }) : noAnswer("nothing_retrieved");
}
