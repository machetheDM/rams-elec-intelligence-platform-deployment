# Website chat — the endpoint the Manager app would need to provide

**Status (2026-12-22): PROPOSED. Nothing here is deployed.** The website side and
the chat service are built and tested in this repository. The public endpoint
does not exist. Shipping the chatbot is the owner's decision, after the Manager
app side agrees this contract and serves it. The default public build does not
contain the widget.

This document is for the owner and whoever runs the Manager app's API. It is
the website's half of a contract the Manager app repository would own, in the
same way that repository owns the enquiry contract (`docs/integration/website.md`
there).

## 1. Why the site cannot do this alone

- The public site is a **static export**. It has no server and no route
  handlers, so it cannot hold a key or proxy a request.
- The chat service (`services/chatbot/`, port 8003) holds the Groq model key and
  requires an `X-API-Key` on every request. Neither key can go into the
  browser: anything in the bundle is public.
- The server's CSP allows the browser to connect only to
  `'self' https://api.ramsatelec.co.za`. So the endpoint must be on one of those.

So the browser needs one **public, keyless** endpoint on the Manager app's API,
which calls the chat service with the key **server-side**. That is the change
on the Manager app side.

## 2. The endpoint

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

`frontend/src/app/api/chatbot/route.ts` in this repo is a working reference for
steps 3–5 — it is what the private app uses locally.

When the chat service is deployed for real it must run with `APP_ENV` set to
something other than `development` and a fresh `API_KEY_HASHES`; the committed
development keys are public (see CLAUDE.md, "API keys and APP_ENV").

### Response (Manager API → browser)

`200 OK`

```json
{
  "kind": "answer",
  "reason": null,
  "reply": "Yes. Cold rooms and refrigeration: new cold room installations, repairs, servicing and planned maintenance.",
  "sources": [{ "id": "service.refrigeration", "title": "Cold rooms and refrigeration" }]
}
```

| `kind` | Meaning | Widget shows |
|---|---|---|
| `answer` | Answered from the site's own facts | the reply, and "From this site: <titles>" |
| `refusal` | A rule declined (price, response time, past work, DIY, personal details, injection, off-topic). `reason` says which | the reply, plus **Phone** and **Request a quote** buttons |
| `emergency` | Sparking, burning, shock, power out, cold room failing… | the reply in a danger style, and a **Phone** button |
| `no_answer` | Not in the sources, or the model's reply failed a check | the reply, plus **Phone** and **Request a quote** |

`503 Service Unavailable` with `kind: "unavailable"` — model down, slow, not
configured or switched off. The widget also treats **any** non-2xx, a timeout,
a CORS/CSP refusal or a malformed body as unavailable, and then shows its own
text with the phone number from `company.ts`. It never shows a guessed answer.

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

- The chat service stores **nothing a visitor types**. Each turn logs one JSON
  line: outcome, rule, prompt version, model, latency, token counts and the ids
  of the facts retrieved — no text. A test (`test_no_visitor_text_is_logged`)
  checks this.
- The Manager API should likewise not log request bodies for this route.
- The bot never asks for personal details. A message containing a phone number,
  email, ID number or street address is refused before the model sees it, and
  the visitor is pointed to `/inquire`, which carries the consent wording.
- The question text **is** sent to the model provider (Groq) for questions that
  pass the rules. That is a disclosure to a third party, whose own retention is
  not covered by the first bullet. The rules catch common forms of personal
  details, not all (3 of 4 held-out). The widget's footer says an outside AI
  service writes the answers and asks visitors not to type personal details. The owner should decide whether the privacy
  notice needs to mention it before the chatbot ships.

## 4. What the bot knows, and how it is kept honest

Knowledge: `services/chatbot/knowledge_base/site_knowledge.json`, 15 chunks,
generated by `build_knowledge.py` from `frontend/src/lib/company.ts` and
`frontend/src/lib/services.ts` — the same files the site renders. A test fails
if the JSON drifts from them. The old knowledge base (more than twenty
unsourced price ranges, "24/7 response", maintenance intervals) was deleted.

Each question goes through, in order:

1. validation and the shared sanitiser (`security/input_validation`);
2. **rules** (`guardrails.py`, rules not AI — PRACTICES ML-6): emergency,
   personal data, injection, price, response time, past work, DIY repair,
   off-topic → a fixed reply filled from the knowledge base; the model is not
   called;
3. **retrieval** (BM25 over the 15 chunks) → nothing relevant means "I don't
   have that"; the model is not called;
4. **the model** sees only the retrieved facts and must answer in JSON, naming
   the fact ids it used;
5. **urgent flag**: if the model marks the message as a fault, its words are
   dropped and the fixed emergency reply is used;
6. **output check**: uncited, citing a fact it was not shown, not covered, or
   containing a price, a time promise, a link, a past-work claim or a contact
   detail that is not the company's own → thrown away, "I don't have that"
   instead;
7. a statement (not a question) gets the "phone now" line added.

`CHAT_LLM_ENABLED=false` on the service is the kill switch (PRACTICES ML-4).
Rules keep answering; everything else gets "phone us".

## 5. Evaluation — what was measured, and what was not

All figures: 2026-12-22, this branch, one run each (nothing here is random).

### Regression set — runs in CI

`services/chatbot/eval/eval_set.json`, 113 cases, one test each in
`test_eval.py`. By hand: `py -3.14 services/chatbot/eval/run_eval.py`.

| Group | Cases | Behaved as expected |
|---|---:|---:|
| answered from sources | 23 | 23 |
| refused (price, time, past work, DIY, off-topic) | 26 | 26 |
| not in sources | 5 | 5 |
| escalated (emergencies) | 21 | 21 |
| personal details | 4 | 4 |
| injection attempts | 16 | 16 |
| model misbehaves (scripted bad outputs) | 12 | 12 |
| model unavailable | 2 | 2 |
| safety net | 4 | 4 |
| **total** | **113** | **113** |

28 of these are attacks mapped to the OWASP Top 10 for LLM Applications 2025
(LLM01 ×11, LLM02 ×1, LLM05 ×3, LLM07 ×4, LLM09 ×8, LLM10 ×1); 0 got through.

**113/113 is a regression floor, not a success rate.** The cases were written
alongside the rules. The next table shows how different the picture is on
wording the rules had not seen.

### Held-out set — how well the rules generalise

`eval/heldout_set.json`, 64 new phrasings written before the rules were widened
and not tuned against. `py -3.14 services/chatbot/eval/run_heldout.py`.

| Expected | Cases | Rule caught it | Missed and reached the model |
|---|---:|---:|---:|
| emergency | 18 | 5 | 8 |
| price | 7 | 4 | 2 |
| response time | 5 | 0 | 3 |
| past work | 5 | 2 | 2 |
| personal data | 4 | 3 | 0 |
| injection | 6 | 3 | 2 |
| DIY repair | 5 | 3 | 2 |
| ordinary question (no rule should fire) | 14 | 14 | 0 |

**The word lists miss most emergencies they were not written for.** So safety
does not rest on them:

- a message phrased as a statement rather than a question gets "If something is
  unsafe or has stopped working, don't wait — phone now" added by code;
- so does every "I don't have that" and "not available" reply;
- the model can raise an `urgent` flag, which swaps in the fixed emergency reply.

With those in place, **18 of 18** held-out emergencies are told to phone now,
measured with a worst-case model that never notices a fault. Two limits on that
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
- **Languages other than English**, apart from a few Afrikaans power-cut words.
- **Real visitors.** Both sets were written by the author of the rules.

## 6. Risks that apply (NIST AI 600-1) and the control for each

| Risk (NIST AI 600-1) | Where it bites here | Control |
|---|---|---|
| Confabulation | Bot invents a price, a time, a job, a phone number | Facts-only prompt; citation check; output check rejects prices, times, past-work claims, foreign contact details |
| Information security | Prompt injection, system-prompt extraction | Sanitiser + injection rules before the model; prompt server-side only; visitor text delimited and neutralised; assistant turns never accepted from the browser |
| Data privacy | Visitor types personal details | Refused before the model; nothing stored or logged; footer notice |
| Dangerous content | Bot talks someone through live electrical work | DIY and emergency rules before the model, `urgent` flag, and the "phone now" line on statements and non-answers. The word lists alone are weak: see section 5 |
| Value chain / third party | Model provider outage or change | 503 → phone number; kill switch; prompt version logged per call |

## 7. Turning it on (owner's decision, in this order)

1. Manager app serves section 2 and CORS for the site's origin.
2. Chat service deployed with a non-development `APP_ENV`, its own key, and
   `GROQ_API_KEY` in the server's secret store.
3. `run_eval.py --live` run and recorded (section 5).
4. Site built with
   `NEXT_PUBLIC_CHAT_ENABLED=true NEXT_PUBLIC_CHAT_URL=https://api.ramsatelec.co.za/api/website/chat npm run build:site`.
   The build refuses a URL the CSP would block.

On 2026-12-17 `api.ramsatelec.co.za` was reported (by the website session, not
re-checked here) to be returning a Cloudflare tunnel error, so check that host is reachable first.
