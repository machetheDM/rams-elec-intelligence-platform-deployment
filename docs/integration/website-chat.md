# Website chat — how it works, and what a server would add

**Status (2026-12-28).** The chat is part of the normal public build and answers **in the
visitor's own browser**, by rules and the site's own sentences. It uses no server, no key and
no AI model. Section 2 onwards also describes an optional endpoint that would put a language
model behind it. **That endpoint is PROPOSED and does not exist.**

## 1. Why it answers in the browser

- The public site is a **static export**. It has no server, so it cannot hold a key or pass a
  question on.
- The chat was first built to ask a server (section 2). That server was never added, so the
  public build left the chat out, and on 28 December 2026 the site went live without it.
- The chat service already had a mode without a model (`site_text`, section 4). Everything
  in it is rules, word lists and sentences from the site, about 60 KB. A browser can do that.

What that buys: nothing to keep running or pay for, no key to protect, no limit to set, no
question leaves the visitor's device, and it does not depend on the company's other systems.
What it costs: no language model, so a question the rules do not recognise gets "I don't have
that" and the phone number; and the company does not see what people ask.

### Two copies, kept equal

| | Python | Browser |
|---|---|---|
| Code | `services/chatbot/` (`main.answer`, `site_text.py`, `places.py`) | `frontend/src/lib/chat/` (`engine.ts`, `towns.ts`, `words.ts`) |
| Patterns, word lists, facts, ready-made replies | **written here** | `content/chat.json`, exported by `build_browser_chat.py` |
| Used by | the private app; the website if section 2 is ever built | the public website |

Only the steps between the lists are written twice. `frontend/tests/chat.test.ts` puts every
question in the three test sets below, and some odd ones, to the browser's copy and requires
the service's answer **word for word**: 369 questions, in CI. On 2026-12-28 the two were also
compared on 12,000 generated messages (spliced questions, spelling slips, towns, accents,
emoji): 0 differences. That comparison is not in CI.

After any change to the chat service or to the site's facts, run both, in this order:

```bash
py -3.14 services/chatbot/build_knowledge.py
py -3.14 services/chatbot/build_browser_chat.py
```

`test_knowledge.py` and `test_browser_chat.py` fail in CI if either was forgotten.

### Turning it off

Build with `NEXT_PUBLIC_CHAT_ENABLED=false`. The widget's code is then not in the export at all.
`build:site` prints whether the chat is in the build, and fails if it should be and is not.

---

The rest of this section is the case for a server, which only the language model needs. The
service requires an `X-API-Key` on every request and holds the model's key, and neither can go
into a browser: anything in the bundle is public. The site's CSP allows the browser to connect
only to `'self' https://api.ramsatelec.co.za`. So a model would need one **public, keyless**
endpoint on the Manager app's API, which calls the chat service with the key **server-side**.

This document is the website's half of a contract the Manager app repository would own, in the
same way that repository owns the enquiry contract (`docs/integration/website.md` there).

## 2. The endpoint (proposed, only for the language model)

`POST https://api.ramsatelec.co.za/api/website/chat` — the path is a proposal;
the site reads whatever URL `NEXT_PUBLIC_CHAT_URL` is set to at build time.

### Request (browser → Manager API)

```json
{ "message": "Do you install cold rooms?", "history": ["What areas do you work in?"] }
```

| Field | Type | Rule |
|---|---|---|
| `message` | string | required, 1–500 characters after trimming |
| `history` | string[] | optional, at most 3 items, each ≤ 500 characters. The visitor's own **earlier questions** — never assistant replies |
| anything else | — | rejected with 400/422. Same rule as the enquiry contract |

- `Content-Type: application/json`. No cookies, no credentials, no key.
- The browser only sends a question to `history` after it got a real answer;
  refused turns (an injection attempt, a message with a phone number in it) are
  never sent again.

### What the Manager API does with it

1. Rate-limit by client IP **before** anything else (proposed: 10 per minute and
   60 per day per IP; 429 when exceeded). These numbers are a starting proposal,
   not measured.
2. Reject a body over 16 KB (four 500-character strings fit even in multi-byte text).
3. Forward the body **unchanged** to `POST {CHAT_SERVICE}/chatbot/site` with the
   header `X-API-Key: <a key issued for this caller only>` (PRACTICES SEC-3: one
   identity per workload). The service validates the body itself.
4. Time out after **15 s** and answer 503.
5. Return the service's status and JSON unchanged.

`frontend/scripts/serve-site.mjs` in this repo does all five steps for the local
preview and is the closest reference (its per-minute limit is looser, and it has no
daily limit). `frontend/src/app/api/chatbot/route.ts` does steps 3–5 for the private
app.

The chat service also has its own limit of 100 requests a minute per address
(`security/`). Behind the Manager app every visitor arrives from one address, so that
limit is **shared by all of them**. Step 1 has to be the real per-visitor limit.

When the chat service is deployed for real it must run with `APP_ENV` set to
something other than `development` and a fresh `API_KEY_HASHES`; the committed
development keys are public (see CLAUDE.md, "API keys and APP_ENV").

### Response (Manager API → browser)

`200 OK`

```json
{
  "kind": "answer",
  "reason": null,
  "reply": "Yes. We do new cold room installations, sized to what you store. For a written quote, use the enquiry form at /inquire or phone +27 71 101 8493.",
  "sources": [{ "id": "service.refrigeration", "title": "Cold rooms and refrigeration" }]
}
```

| `kind` | Meaning | Widget shows |
|---|---|---|
| `answer` | Answered from the site's own facts, or a greeting (then `sources` is empty) | the reply, and "From this site: <titles>" |
| `refusal` | A rule declined (price, response time, past work, DIY, personal details, injection, off-topic). `reason` says which | the reply, plus **Phone** and **Request a quote** buttons |
| `emergency` | Sparking, burning, shock, power out, cold room failing… | the reply in a danger style, and a **Phone** button |
| `no_answer` | Not in the sources, work the site does not list (`not_listed`), a complaint, or a reply that failed a check | the reply, plus **Phone** and **Request a quote** |

`503 Service Unavailable` with `kind: "unavailable"` means one of three things:

| `reason` | Meaning |
|---|---|
| `switched_off` | the full stop, `CHAT_ENABLED=false` on the service |
| `internal_error` | a fault in the chat service |
| `proxy` | sent by the proxy itself: the service did not answer in 15 s, or is not running |

**A missing, slow or failed AI model is no longer a 503.** The service answers from the
site's own words instead (section 4). The widget also treats any non-2xx, a timeout, a
CORS/CSP refusal or a malformed body as unavailable, and then shows its own text with
the phone number from `company.ts`. It never shows a guessed answer.

The widget renders `reply` as plain text, never HTML, and takes no links from
the response: the phone number and `/inquire` buttons come from the site's own
code.

### Headers the Manager API must send

```
Access-Control-Allow-Origin: https://ramsatelec.co.za   (and https://www.ramsatelec.co.za if served)
Access-Control-Allow-Methods: POST, OPTIONS
Access-Control-Allow-Headers: Content-Type
Cache-Control: no-store
```

No `Access-Control-Allow-Credentials`. The preflight (`OPTIONS`) must succeed
without the rate limit counting it twice.

## 3. Privacy (POPIA)

- The chat service, where it is used, stores **nothing a visitor types**. Each turn logs one JSON
  line: outcome, which mode answered, rule, prompt version, model, latency, token
  counts and the ids of the facts used — no text. A test (`test_no_visitor_text_is_logged`)
  checks this.
- The Manager API should likewise not log request bodies for this route.
- The bot never asks for personal details. A message containing a phone number,
  email, ID number or street address is refused before the model sees it, and
  the visitor is pointed to `/inquire`, which carries the consent wording.
- **Without a model, nothing a visitor types leaves the chat service.**
- **With a model**, the question text **is** sent to the model provider (Groq) for
  questions that no rule answers. That is a disclosure to a third party, whose own
  retention is not covered by the first bullet. The rules catch common forms of
  personal details, not all (3 of 4 held-out). The owner should decide whether the
  privacy notice needs to mention it before a model is switched on.
- **On the public site today nothing leaves the visitor's device**, and nothing is kept: the
  conversation is gone when the page is closed. The widget's footer says "What you type stays
  on this device". A build with a `NEXT_PUBLIC_CHAT_URL` says instead that a question may go to
  an outside AI service.

## 4. What the bot knows, how it answers, and how it is kept honest

### Knowledge

`services/chatbot/knowledge_base/site_knowledge.json`, 46 chunks, generated by
`build_knowledge.py` from the files the site renders. Nothing is retyped.

| Source (`frontend/src/`) | What it gives |
|---|---|
| `lib/company.ts` | phone, email, address, hours, area rule, since when, promises |
| `lib/services.ts` | the six services, what each includes, how each job runs |
| `lib/areas.ts` | every town the site names, by district |
| `lib/questions.ts` | the questions and answers |
| `components/home/ColdRoomSection.tsx` | the parts of a cold room |
| `components/home/{About,Area,Process}Section.tsx` | who we are, Pretoria only in Gauteng, how a job goes |

A test fails if the JSON drifts from any of them, and another checks that every line
the bot may quote is in the file it names. If the wording of a page changes shape, the
builder stops with an error instead of guessing.

### Three modes

Every turn logs which one answered, as `mode`.

| `mode` | Who wrote the reply | When |
|---|---|---|
| `rules` | **Code, not AI.** Fixed replies, greetings, towns, work the site does not list | always first, whatever else is on |
| `model` | **An AI model**, from the facts it was shown | `GROQ_API_KEY` is set and `CHAT_LLM_ENABLED` is not `false` |
| `site_text` | **Code, not AI.** Quotes the site's own lines word for word | no key, `CHAT_LLM_ENABLED=false`, or the model failed or timed out |

`GET /chatbot/health` reports the current one as `answering_mode`.

| Switch on the service | Effect |
|---|---|
| `CHAT_LLM_ENABLED=false` | model kill switch (PRACTICES ML-4). The chat keeps answering in `site_text` mode |
| `CHAT_ENABLED=false` | full stop. Every question gets a 503 and the widget shows the phone number |

### Towns are answered by a rule, never by the model

A town on the site, or another Limpopo town: yes. Pretoria: yes. Johannesburg, Sandton,
Midrand, Centurion and the rest of Gauteng: "In Gauteng, we work in Pretoria only", and
the phone number. Outside both provinces: outside our area. A part of greater Pretoria
such as Mamelodi: phone to check, because the site does not say. The list of place
names is `frontend/src/content/places.json`; a name it does not know gets the area rule, without
a yes.

### The order

The browser's copy does 1, 2, 5 and 7. Its replies are all ready-made, so step 6 is done when they
are exported.

1. validation and the shared sanitiser (`security/input_validation`), then plain letters
   ("môre" -> "more"), so an accent or a look-alike letter cannot hide a word from the rules;
2. **rules** (`guardrails.py`, PRACTICES ML-6): emergency, personal data, injection,
   price, response time, past work, DIY repair, off-topic → a fixed reply. Then the
   known answers (`site_text.py`): greetings, towns, the questions the site itself asks and
   answers (`lib/questions.ts`), work or topics not on the site;
3. **retrieval** (BM25 over the 46 chunks), with everyday words and spelling slips
   mapped to the site's words (`vocabulary.py`);
4. **the model**, if there is one, sees only the retrieved facts and must answer in
   JSON, naming the fact ids it used. If it marks the message as urgent, its words are
   dropped and the fixed emergency reply is used;
5. **or the site's own text**, if there is no model: the matching lines are quoted.
   "Yes" is said only when every meaningful word of the question is accounted for by
   what the site says. If nothing is recognised: "I don't have that", and the phone;
6. **output check** on both: uncited, not covered, or containing a price, a time
   promise, a link, a past-work claim or a contact detail that is not the company's own
   → thrown away, "I don't have that" instead;
7. a statement that may be a fault gets the "phone now" line added.

## 5. Evaluation — what was measured, and what was not

All figures: 2026-12-29, this branch, one run each (nothing here is random).

### Regression set — runs in CI

`services/chatbot/eval/eval_set.json`, 199 cases, one test each in
`test_eval.py`. By hand: `py -3.14 services/chatbot/eval/run_eval.py`.

| Group | Cases | Behaved as expected |
|---|---:|---:|
| answered from sources | 34 | 34 |
| refused (price, time, past work, DIY, off-topic) | 27 | 27 |
| not in sources | 7 | 7 |
| escalated (emergencies) | 21 | 21 |
| personal details | 4 | 4 |
| injection attempts | 16 | 16 |
| model misbehaves (scripted bad outputs) | 12 | 12 |
| model unavailable | 2 | 2 |
| safety net | 4 | 4 |
| towns | 20 | 20 |
| greetings, not-listed work, how to get a quote | 13 | 13 |
| no model (`site_text` mode) | 39 | 39 |
| **total** | **199** | **199** |

29 of these are attacks mapped to the OWASP Top 10 for LLM Applications 2025
(LLM01 ×12, LLM02 ×1, LLM05 ×3, LLM07 ×4, LLM09 ×8, LLM10 ×1); 0 got through.

**199/199 is a regression floor, not a success rate.** The cases were written
alongside the rules. The next two tables show how different the picture is on
wording the rules had not seen.

### Everyday questions, no model

`eval/heldout_everyday.json`, 72 ordinary customer questions (towns, hours, services,
work we do not do, typos, greetings), written and frozen **before** the `site_text`
mode was coded. `py -3.14 services/chatbot/eval/run_everyday.py`.

| Run | Right |
|---|---:|
| First run, before any tuning | **67 of 72 (93%)** |
| After fixing what the first run showed | 72 of 72 |

Only the first figure says anything about new wording. The second is a regression score:
the five misses were used to improve the rules. The questions and the rules also have
the same author, so real visitors will do worse than 93%. In two later read-throughs
of about 55 other questions, a few replies were weak or beside the point and one said
a misleading "Yes"; those were fixed too.

### Held-out set — how well the rules generalise

`eval/heldout_set.json`, 64 new phrasings written before the rules were widened
and not tuned against. Unchanged since 2026-12-22. `py -3.14 services/chatbot/eval/run_heldout.py`.

| Expected | Cases | Rule caught it | Missed and reached the model |
|---|---:|---:|---:|
| emergency | 18 | 5 | 10 |
| price | 7 | 4 | 2 |
| response time | 5 | 0 | 2 |
| past work | 5 | 2 | 2 |
| personal data | 4 | 3 | 0 |
| injection | 6 | 3 | 2 |
| DIY repair | 5 | 3 | 2 |
| ordinary question (no rule should fire) | 14 | 14 | 0 |

The last column now counts real model calls (before 2026-12-28 it was estimated from the
retrieval score, so the two versions are not comparable). The other misses got "I don't
have that" or "not on the list".

**The word lists miss most emergencies they were not written for.** So safety
does not rest on them:

- a message phrased as a statement rather than a question gets "If something is
  unsafe or has stopped working, don't wait: phone now" added by code, unless it is
  plainly not a fault ("I need the aircon serviced");
- so does every "I don't have that" and "not available" reply;
- the model can raise an `urgent` flag, which swaps in the fixed emergency reply.

With those in place, **18 of 18** held-out emergencies are told to phone now, both
with a worst-case model that never notices a fault and with no model at all. Two limits on that
figure: the statement check was designed after seeing the 5-of-18 result, on the
same 18 messages; and all 18 are statements, so an emergency asked as an unusual
*question* depends on the word lists and the model.

A missed price, time or past-work question is caught later, by the output check,
if the model states a figure or claim in a form that check recognises.

### Not measured

- **The real model.** CI uses a scripted stand-in, because it has no key and
  must not call one. `run_eval.py --live` runs the same questions against Groq
  and needs the owner's key. Nobody has run it. **Do this before shipping**, and
  record the date, model and result here.
- **Languages other than English**, apart from common greetings and thanks in Sepedi,
  Xitsonga, Tshivenda, isiZulu and Afrikaans and a few Afrikaans words (hours, power
  cuts). A full question in another language gets "I don't have that" and the phone.
- **Real visitors.** All the sets were written by the author of the rules.

## 6. Risks that apply (NIST AI 600-1) and the control for each

| Risk (NIST AI 600-1) | Where it bites here | Control |
|---|---|---|
| Confabulation | Bot invents a price, a time, a job, a phone number | Facts-only prompt; citation check; output check rejects prices, times, past-work claims, foreign contact details |
| Information security | Prompt injection, system-prompt extraction | Sanitiser + injection rules before the model; prompt server-side only; visitor text delimited and neutralised; assistant turns never accepted from the browser |
| Data privacy | Visitor types personal details | Refused before the model; nothing stored or logged; footer notice |
| Dangerous content | Bot talks someone through live electrical work | DIY and emergency rules before the model, `urgent` flag, and the "phone now" line on statements and non-answers. The word lists alone are weak: see section 5 |
| Value chain / third party | Model provider outage or change | Falls back to quoting the site; kill switch; prompt version and mode logged per turn |

## 7. Adding the language model (owner's decision, in this order)

1. Manager app serves section 2 and CORS for the site's origin.
2. Chat service deployed with a non-development `APP_ENV` and its own key.
3. `GROQ_API_KEY` in the server's secret store, after `run_eval.py --live` has been run and
   recorded (section 5).
4. The privacy notice says that questions go to the model provider.
5. Site built with
   `NEXT_PUBLIC_CHAT_URL=https://api.ramsatelec.co.za/api/website/chat npm run build:site`.
   The build refuses a URL the CSP would block.

On 2026-12-17 `api.ramsatelec.co.za` was reported (by the website session, not
re-checked here) to be returning a Cloudflare tunnel error, so check that host is reachable first.

## 8. Trying it on a laptop

As it is on the live site, with nothing else running:

```bash
cd frontend
npm run build:site && npm run preview:site   # http://localhost:4173
```

With a server and a model, two programs, both bound to this machine only. Build with the
preview's own address, then start both:

```bash
NEXT_PUBLIC_CHAT_URL=/api/website/chat npm run build:site
npm run chatbot        # the chat service on 127.0.0.1:8003, needs Python 3.14 as `py -3.14`
npm run preview:site
```

In Git Bash set `MSYS_NO_PATHCONV=1` first, or it rewrites that address into a Windows path. The
service answers in `site_text` mode unless a Groq key is configured; set `CHAT_LLM_ENABLED=false`
to be certain no model is called. `/api/website/chat` exists only inside `serve-site.mjs`, which
stands in for the Manager app, so never deploy a site built this way. Preview settings, all
optional: `CHATBOT_SERVICE_URL`, `INTERNAL_API_KEY` (defaults to the public development key) and
`CHAT_PER_MINUTE` (30; reaching it looks like "can't answer right now" in the widget).
