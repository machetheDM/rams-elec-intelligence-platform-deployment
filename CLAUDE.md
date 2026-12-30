# CLAUDE.md — Rams @Elec Intelligence Platform

Context for AI assistants and for future-me returning after a break. Read this before changing
anything.

## Maintaining this file — for the assistant

**Update this file in the same commit as the change, without being asked.** It is the only thing
that survives between sessions; if it drifts, the next session starts blind. Triggers:

- A new service, package, or top-level directory → update the architecture table
- A convention discovered the hard way (a silent failure, a footgun, a "why is it like this")
  → add it under Conventions or the silent-no-op section
- A module completed, deferred, or abandoned → update State
- An open thread closed (PR merged, migration applied) → remove it from Open
- A deliberate refusal (fabricated data, unverifiable claim) → record it under the honesty
  principle, so a later session doesn't helpfully undo it

Keep it scannable. This is an operating manual, not a changelog — chronology and reasoning belong
in `docs/build-journal.md`. If something here is stale, fix it rather than appending a correction.

---

## What this is

An AI-powered platform for **Rams @Elec**, a real South African electrical & refrigeration
services company (`ramsatelec.com`, Gauteng + Limpopo). It replaces a static brochure site.

**Why it exists:** portfolio evidence for Dingaan Mahlatse Machethe — dual MSc candidate
(Data Science, UEL; Cybersecurity/Cloud Security Architecture, EC-Council University) — targeting
Data Science / AI Engineering / ML Engineering / Data Engineering / Cloud Security roles. It is
referenced publicly on LinkedIn and shown to recruiters.

**Two layers in one repo:**
1. **The product** — Next.js frontend + 6 FastAPI microservices + Prisma/Postgres + Airflow ETL +
   Streamlit dashboard + n8n automations.
2. **A DevSecOps/coursework overlay** — ECCU510 (Secure Programming) and ECCU524 (Cloud Security):
   security audit, hardening middleware, CI security pipeline, Azure Terraform, runbooks.

**Careful — "Module" is overloaded.** Product modules 1–11 (README table) are NOT the same as
SecureDevOps modules 1–5. Product Module 3 = AI Triage Engine; SecureDevOps Module 3 = CI/CD.

---

## The non-negotiable principle: honesty over impressiveness

This repo's actual differentiator is that **every claim is verifiable**. Preserve that — it is
worth more than any feature.

Concretely, things that have been deliberately *refused*:
- **No fabricated statistics.** Four unsourced figures ("40% of electrical fires", "R2.4B surge
  damage"…) were removed from the risk section. Restore only with attribution.
- **No invented testimonials.** `frontend/src/lib/api/testimonials.ts` has an empty
  `REAL_TESTIMONIALS` array. Samples exist for design only and are **hard-gated behind
  `NODE_ENV === "development"`**, which Next.js statically replaces so the bundler strips them from
  production. Verified by grepping `.next/` for the sample strings. Fake testimonials on a
  commercial site breach the Consumer Protection Act.
- **No untrained models presented as trained.** `metrics.json` carries
  `data_source: "synthetic_etl_pipeline"` and the UI renders that disclosure. The
  failure-recurrence model (Module 10 Part E) refuses to train below 100 labelled follow-ups.
- **Designed ≠ deployed.** Azure Terraform and the n8n WhatsApp workflow are labelled
  designed-not-provisioned. Do not blur this.
- **The chatbot knows only what the site publishes.** Its old knowledge base
  (`embed_knowledge_base.py`, deleted) was hand-written in the service and quoted 20+ unsourced
  price ranges and "24/7 response" — the same figures already removed from the site. Do not
  restore it, and do not add knowledge by typing it into the service. See "Website chat" below.

---

## Architecture

| Component | Path | Port | Notes |
|---|---|---|---|
| Frontend | `frontend/` | 3000 | Next.js 15, App Router, NextAuth v5 |
| Triage | `services/triage/` | 8001 | Groq classify + XGBoost cost + SHAP |
| Loadshedding | `services/loadshedding/` | 8002 | EskomSePush |
| Chatbot | `services/chatbot/` | 8003 | Website chat: BM25 over the site's own facts; quotes them, or Groq; rule guards |
| Dispatch | `services/dispatch/` | 8004 | Technician scoring |
| **Crew** | `services/crew/` | 8005 | CrewAI 3-agent triage (Module 3 extension) |
| **Sentiment** | `services/sentiment/` | 8006 | Follow-up comment scoring (Module 10) |
| Dashboard | `dashboard/` | 8501 | Streamlit, 6 pages |
| DB | `packages/db/` | — | Prisma schema + migrations |
| ETL | `etl/` | — | Bronze→Silver→Gold + Airflow DAGs |

---

## Conventions that get violated if you don't read them

**Prisma schema** (`packages/db/prisma/schema.prisma`)
- `cuid()` ids. `@map("snake_case")` on every multi-word field, `@@map("plural_table")`,
  `@@index` on status/FK/date columns.
- **Zero enums.** Enumerated values are `String` + `@default()` + a `// a | b | c` comment.
- **`Job.status` is lowercase**: `open | assigned | in_progress | complete | cancelled`.
  Querying `"Complete"` matches zero rows silently — this has already happened once.
- `Inquiry.assignedJobId` is `@unique` (1:1). A job can have only one inquiry. Link follow-up
  issues via `FollowUp.followUpInquiryId`, not by reusing `assignedJobId`.
- `Inquiry` has `urgencyScore Float?` (0.0–1.0), **not** a string `urgency`.
- Migrations are **hand-authored** in the existing style. `npm run db:migrate` is hardcoded
  `--name init` — do not use it. Use `npx prisma migrate deploy`.

**FastAPI services** — clone `services/dispatch/` as the template.
- Every service: `sys.path.insert(0, "../..")` then imports from `security/`.
- `apply_security_middleware(app, enable_api_key=True, cors_origins=[...], security_logger=sec_log)`
  with `sec_log` constructed **before** that call.
- Health route MUST be `/<service>/health` (suffix-matched to stay unauthenticated).
- Pydantic inputs: `extra="forbid"`, `str_strip_whitespace=True`, `max_length`, and
  `sanitize_prompt_input` on anything reaching an LLM.
- Dockerfiles build from **repo root** context so `security/` can be copied in.
- Never raise `HTTPException` inside `BaseHTTPMiddleware.dispatch()` — Starlette's
  `ExceptionMiddleware` sits *inside* user middleware, so it surfaces as 500 not 401.
  Return `JSONResponse` directly.

**Database driver — always name it in the URL** (`sqlalchemy`, `psycopg2`)
- Requirements pin `sqlalchemy>=2.0.0,<2.1`. **SQLAlchemy 2.1 changed the default DBAPI for the
  bare `postgresql://` scheme from psycopg2 to psycopg (v3)**
  (`dialects/postgresql/__init__.py`: `base.dialect = dialect = psycopg.dialect`). This repo
  installs `psycopg2-binary`, not `psycopg`, so under 2.1 every `create_engine()` raises
  `ModuleNotFoundError: No module named 'psycopg'` — at *import*, so pytest dies during
  collection, four service test modules at once.
- `create_engine` imports the DBAPI eagerly, which is why this surfaces at import rather than at
  first query. The traceback names `sqlalchemy/dialects/postgresql/psycopg.py`, not your code.
- Every hard-coded default URL is `postgresql+psycopg2://`. `lambda/followup_trigger/handler.py`
  goes further and rewrites whatever URL it reads to `postgresql+pg8000://`, because its bundle
  ships pg8000 (pure Python) rather than psycopg2 (compiled, must match the Lambda runtime).
- `ci.yml` deliberately still sets a **bare** `postgresql://` `DATABASE_URL`. That keeps CI the
  canary for this class of drift: if the pin is ever lifted without migrating the driver, CI
  fails rather than only other people's machines.
- Unpin only after either adding `psycopg[binary]` or making every `DATABASE_URL` explicit —
  including the ones in `ci.yml`, `docker-compose.yml` and your own shell.

**API keys and `APP_ENV`** (`security/auth/api_key_middleware.py`)
- Three keys are committed on purpose so `docker compose up` works with no setup:
  `rams-elec-{frontend,airflow,n8n}-2026`. Their SHA-256 hashes are therefore public.
- `APP_ENV` defaults to `development`, which accepts them (with a warning). **Any other
  value** — including a typo or an empty string — requires `API_KEY_HASHES` and raises
  `RuntimeError` *at import* without it. Unknown environment fails closed, never open.
- Supplying a committed key's hash via `API_KEY_HASHES` also raises when `APP_ENV` is not
  development. Moving a published key into an env var does not make it a secret.
- `VALID_API_KEY_HASHES` resolves at import, so tests must `importlib.reload` and restore.
  See `tests/test_api_key_env_gate.py` for the fixture pattern.

**Lambda packaging** (`scripts/build_lambda.py` → `dist/sentiment-lambda.zip`)
- The zip is **flat**: `main.py`, `lambda_handler.py`, and `security/` all at the root,
  because Lambda puts `/var/task` on `sys.path`. Copying the repo tree breaks both imports.
- Dev machine is Windows, Lambda is Linux — the build pins
  `--platform manylinux2014_x86_64 --python-version 3.12 --only-binary=:all:` so a missing
  Linux wheel fails the *build*, not the first invocation (`pydantic_core` is the one that
  bites).
- pip emits **Windows `.exe`** console-script launchers into `bin/` even under `--platform`,
  and they are not reproducible. They are pruned, along with `*.dist-info/RECORD` which
  records their hashes. Without that, `source_code_hash` changes on every rebuild and
  Terraform shows a permanent diff.
- `lambda_handler.py` imports `main` **at the bottom of the file, on purpose**:
  `VALID_API_KEY_HASHES` resolves at import, so SSM config must be in `os.environ` first.
  Moving that import up yields a Lambda that raises on every request.
- boto3 is not vendored; the runtime provides it.

**Terraform** — two root modules, no shared state, and `terraform` does not recurse.
`terraform/*.tf` is **Azure, designed and never provisioned** (ECCU524). `terraform/aws/*.tf`
is **Module 11, intended to actually run**. Do not blur these, and do not add AWS resources
to the Azure root. `cd terraform/aws` first.

**AWS region** — standardised on **`af-south-1`** (Cape Town). This is an opt-in region —
enable it in the AWS console before the first apply. The hardcoded default in `variables.tf`,
`.env.example`, all `boto3` clients (`os.getenv("AWS_REGION", "af-south-1")`), and
`.github/workflows/sagemaker-train.yml` all agree. Do not introduce `eu-west-1` as a new
default — a Lambda in one region reading SSM in another fails at cold start.

**Two build targets from one tree** (`next.config.ts`, `BUILD_TARGET`)
- `npm run build:site` → **public static export** → `frontend/out/`. `npm run build` → the
  full private app (standalone). The deploy script in the Manager app repo **refuses** a build
  containing `/admin`, `/dashboard`, `/equipment`, `/service-history`, `/compliance`,
  `/chatbot`, `/login` or `/api`.
- The split is **`pageExtensions`, not file moves**. Public routes are named
  `page.site.tsx` / `layout.site.tsx` / `not-found.site.tsx`; the site build lists only the
  `site.*` extensions, so `admin/page.tsx`, `(portal)/**`, `login/page.tsx` and every
  `api/route.ts` are never routes — `output: "export"` therefore never has to reject a route
  handler. The private build lists both sets, so it still serves the public pages.
- **Never put both `page.tsx` and `page.site.tsx` in one folder** — a duplicate route in the
  private build.
- `build:site` verifies `out/` against the same forbidden list the deploy uses, so a laptop
  build fails the way the deploy would. It also writes `sitemap.xml` from the pages really built
  and fails on any link, picture or `#part` that leads nowhere.
- **Look at the export, not the dev server.** `npm run preview:site` (launch config
  `site-export`, port 4173) serves `out/` the way the production server does — clean URLs,
  `404.html` with status 404, and a path-traversal guard. The dev server runs the *private*
  app and behaves differently.
- Known, dev-only: `next dev` answers unknown paths with **500** ("Invariant: Expected
  clientReferenceManifest to be defined"), even after clearing `.next`. Both production builds
  prerender `/_not-found` correctly and the export serves a real 404 — verified. Do not chase
  it as a site bug.
- **Never `next dev` on a `.next` left by `build:site`** (or the reverse): the two targets use
  different `pageExtensions`, and a shared cache produces manifest errors. `rm -rf .next`.
- **Live since 2026-12-28 on Cloudflare Pages** (free; project `ramsatelec`), at `ramsatelec.co.za`
  and `www`. Deploys are by hand: `build:site`, zip `out/`, upload. `public/_headers` sends the
  CSP and the other headers there. It may allow nothing that contract section 3 does not list (add
  it there first); stricter is fine, and it leaves out Unsplash. DNS is in Cloudflare, not at the
  HostAfrica registrar. Never touch the `api` tunnel or the mail records.
- **"Success!" in Cloudflare's dashboard is not "online" yet.** Half a minute later new files still answered
  404, after a minute all were there. After an upload compare every file with `out/`, not only the front page.
- The site build has **no `headers()`**, deliberately: Next only *warns* under export, so
  leaving it would ship a site with no CSP while the config still listed one. The server sends
  them (contract section 3).

**Public enquiry form** (`EnquiryForm`, not `InquiryForm`)
- Implements **contract v1 owned by the Manager app repo** (`docs/integration/website.md`).
  That document is the authority. A field it does not list makes the API reject the whole
  request with 400, so `buildPayload` assembles the body field by field and omits optional
  values — never spread form state into it. Adding a field is a contract change: the API
  ships first, then the site sends it.
- Posts **straight from the browser with no key**. The public site is a static export with
  no server to proxy through, so anything it held would be public. Defended by rate limits,
  the honeypot and (when on) Turnstile. `NEXT_PUBLIC_ENQUIRY_URL` is the one config value.
- `InquiryForm` (AI triage estimate) is a **different component** and cannot be in the
  public build — it needs a route handler to hold the triage `X-API-Key`.
- The `idempotencyKey` is generated **once per opened form**, reused on every retry, and
  regenerated only after a success. Generated in an effect, not in `useState`'s initialiser:
  `crypto.randomUUID()` does not exist during server rendering and calling it there breaks
  hydration.
- **The form sleeps until its script is there** (`awake`). The page is a ready-made file: on a slow line, or
  when a script is lost, people fill it in first. Sent then, the browser itself put the name, the number and the
  message in the page's address, sent that to the host and showed an empty form. So **no field has a `name`**,
  the button is off in the file, a line says to phone if that lasts, and `wake()` takes over what was typed
  early, which the first redraw used to wipe. Text the browser puts back by itself, when somebody returns to the
  page, is not new: kept again, its 30 days would start again. `build:site` checks the names and the button.
- The honeypot is **submitted, not blocked**. The server answers 201 with `reference: null`
  and stores nothing. Short-circuiting it client-side tells a bot which field caught it.
- 404 / 5xx / no answer must show the phone number and **never** claim the enquiry was sent.
  Production answers 404 until `WEBSITE_ENQUIRIES_ENABLED=true` on the server.
- `CONSENT_VERSION` pins the wording the visitor agreed to. Change the consent text, bump it.

**`eslint-plugin-security` fails CI on warnings.** `ci.yml` runs `eslint . --max-warnings 0`,
and `security/detect-object-injection` fires on *any* computed member access with a non-literal
key — including a plain `labels[key]` lookup. Fix by restructuring (`Object.entries`,
`Object.fromEntries`, pass the value not the key), not by disabling the rule.

**Company facts live in `src/lib/company.ts` — nowhere else**
- Phone, email, areas, address, hours and `SINCE`. They were duplicated across
  `ContactSection`, `Footer`, `EnquiryForm` and the 404 page, and **a fabricated
  phone number reached three of them** before it was caught. Every value in that file
  names where it came from.
- **Updated by the owner on 28 December 2026**: address, opening hours (Sunday is now
  08:00–14:00) and areas (all of Limpopo; in Gauteng, Pretoria only: `lib/areas.ts`). The
  older ramsatelec.com site still shows the previous ones; this repo is right. `HOURS_LINES`
  carries **all three** lines. Nothing outside `company.ts` may type a contact detail,
  address or opening hour.
- The real number is **+27 71 101 8493**; the published address is
  **invoices@ramsatelec.co.za**, which reaches the company inbox. Do **not** publish `info@`
  on that domain: mail to it is dropped until the owner adds it. If a value disagrees with
  the company's invoices, the invoice wins.
- After any change to `company.ts`, `services.ts`, `areas.ts` or `questions.ts`, rebuild the chatbot's
  knowledge (`py -3.14 services/chatbot/build_knowledge.py`, then `build_browser_chat.py`) or its
  tests fail.
- Never write a contact detail you have not read from this repo or been given. Inventing
  a plausible-looking number on a page that tells a customer to phone it is the worst
  version of the honesty failure this project exists to avoid.

**What the public static export cannot do** — four landing sections were removed because
they could only fail in it, not because of taste:

| Section | Called | In the export |
|---|---|---|
| `LoadSheddingWidget` | browser → `NEXT_PUBLIC_LOADSHEDDING_API_URL \|\| "http://localhost:8002"` | the **visitor's own machine**; CSP `connect-src` blocks it anyway |
| inline `InquiryForm` | `/api/triage/*` | route handler — 404 |
| `QuoteEstimatorStats` | `/api/model-metrics` | route handler — 404 |
| `AlertSignupSection` | `/api/alerts/subscribe` | route handler — 404 |

Anything added to a `page.site.tsx` must be static, or get its data from the Manager app's
public API. There is no server. `TestimonialsSection`, `SecurityTrustSection`, `RiskSection`
and `CtaSection` were also cut — reasons are in the comment at the top of
`src/app/(public)/page.site.tsx`, so they are not silently restored.

**Public navigation must not link to anything the export excludes**
- The Navbar shipped **two `/login` links** (desktop, and "Login / Portal" on mobile). The
  static export deliberately has no `/login`, so both were guaranteed 404s in front of
  customers. Removed. Before adding a public link, check it survives `npm run build:site`.
- "Ask us" (the chat) is on the first screen of every page, phones included: the owner asked twice
  where the chat was. "Call us" (`StickyCallButton`, phones only) stands beside it and waits for a
  scroll where the opening has its own phone button. Both step aside for a form or a slideshow
  control in the bottom right, and neither is **rendered on `/inquire`**: on a 390px phone they
  covered the form's submit button.
- The Services menu, the phone menu and the questions are plain `<details>`, so they open without
  scripts. What needs scripts (search, "Cookie settings") has the class `needs-script`.
- The open sign (`OpenNow`) says when we open, never "closed": it stands beside "Phone us, any day of
  the week", and an emergency caller must not read it as a no. It is not on `/inquire`. On a public
  holiday and the evening before one it says to phone: the company has given no hours for those days.
- An `aria-label` must contain the words shown on the button (WCAG 2.5.3): people press it by name.
- `Navbar` and `Footer` live in `(public)/layout.site.tsx`, **not** the root layout. The root
  layout wraps every page in both builds, so the public navbar used to draw over the admin and
  portal headers. `not-found.site.tsx` renders under the root layout only, so it imports its
  own `Navbar`/`Footer`.
- **Canonical URLs are per page.** A `canonical: "/"` in the root layout was inherited by every
  page and told search engines `/inquire` duplicated the home page. The root's title
  `template` appends `| Rams @Elec`, so a page title must not include it (one did, giving
  "Request a quote | Rams @Elec | Rams @Elec").

**What the site keeps on a visitor's device** (`lib/remember.ts`, `components/consent/`)
- Nothing before Accept. After it: the town they checked and an unfinished enquiry (never the
  permission, never the honeypot), in localStorage, 30 days; `tidy()` on every page deletes what has
  ended. The answer is one cookie, 180 days. A later Decline deletes everything.
- The draft is written half a second after the last letter, and at once when the page is left (`save`).
- The question waits four seconds (`WAIT` in `CookieChoice.tsx`). At once, it slid over the house and the first
  machine on a phone while they moved. "Cookie settings" does not wait.
- What came from the device is not kept again: that would start its 30 days again on every visit.
- **To keep anything else, add it to `SAVED`.** The card and `/privacy` are only true while that
  list is complete. No tracker, no "essential / performance" list: there is nothing to put in it.
- Decline and Accept stay the same size, colour and weight, and the card never blocks the page.
- **Never put what a visitor typed after a `?`.** Next fetches the pages it sees links to, so
  `/inquire?town=Tzaneen` was sent to the host before anybody pressed it, while `/privacy` said it
  was not. A town travels behind a `#` (`withTown`, `townInAddress` in `lib/site.ts`).
- Next changes a `#part` on the same page without any event. A link to another part of the page the
  visitor is on must set `location.hash` itself (`SearchDialog.follow`).
- `/privacy`, `/terms` and `/accessibility` are **drafts until the company has read them**. Every
  sentence states something checkable; change the page in the same commit as what it describes.

**Questions and answers: `lib/questions.ts`, one list** for the front page, `/questions`, each
service page, the search, the search-engine data and the chat. The chat quotes an answer without its
question, so each must make sense alone. Answers about the law name their source. A new one also
needs a pattern in `site_text._ASKED` if the chat does not find it (a test asks it every question).

**Website chat** (`frontend/src/lib/chat/`, `components/chat/`, `services/chatbot/`) — how it works
and eval results in `docs/integration/website-chat.md`.
- **In every public build, and it needs no server.** The rules, the site's facts and the sentences
  run in the visitor's browser (`lib/chat/engine.ts`, fetched when the chat is opened): no key, no
  cost, no AI model, nothing typed leaves the device. `NEXT_PUBLIC_CHAT_ENABLED=false` leaves it out.
- It was the other way round until 28 December 2026: off by default, because it needed an endpoint
  that was never built, so **the site went live without the chat the owner had asked for**.
  `build:site` now prints which it is, and it and `ci.yml` fail if the chat is missing.
- **Two copies of the same steps.** Patterns, word lists and ready-made replies are written only in
  `services/chatbot/`; `build_browser_chat.py` exports them to `frontend/src/content/chat.json`. The
  steps between them are in Python **and** TypeScript. After a change to either, or to the site's
  facts, run `build_knowledge.py`, then `build_browser_chat.py`, then `npm test` in `frontend/`:
  it wants the service's answer word for word to 369 questions. Change a step in both places.
- Patterns must work in a 2020 phone's browser: no look-behind, no named groups. The exporter refuses
  them. Both copies turn a message into plain keyboard letters first (`plain_letters`), because
  Python and JavaScript disagree on what a letter is and an accent could hide a word from a rule.
- **An AI model on the public site needs a server** (section 2 of that document, not built): build
  with `NEXT_PUBLIC_CHAT_URL`. `build:site` **refuses** a URL whose origin the production CSP
  (`connect-src 'self' https://api.ramsatelec.co.za`) would block — keep `CSP_CONNECT_ORIGINS` in
  `scripts/build-site.mjs` equal to that directive. The widget's small print changes with it.
- `{FLAG && <ChatWidget />}` in the layout hides the widget but **still ships its code**: Next
  bundles every client component a layout imports. The flag must be compared inline in a client file
  around a dynamic `import()` (`ChatSlot.tsx`).
- **The service has two answering modes.** With no model (no key, or `CHAT_LLM_ENABLED=false`) code
  quotes the best matching facts in the site's own words; with a model, Groq writes from the same
  facts. Rules and output checks run in both. `CHAT_ENABLED=false` stops the service (503).
- **The house's eyes follow the pointer** (`components/chat/Helper.tsx`, `gaze.ts`), asked for by the
  owner. Its pupils are CSS; eye positions are measured in `content/helper.json`, so re-measure them
  if `tools/site-renders/objects/helper.py` changes. Still under reduced motion.
- Chat styles live in `components/chat/chat.css`, and **`ChatSlot` imports them, never the widget**. A style file
  that comes later, with a part that is fetched on its own, makes React hold the whole page still until it is
  there (`dynamic()` asks for that): on a slow line everything typed into the quote form in that time was gone
  again. `build:site` fails on a style file that no page names. A part that comes later has no styles of its own.
- **See it locally:** `npm run build:site`, then `npm run preview:site`; nothing else has to run. The
  preview sends the live site's headers (`public/_headers`), so what the CSP blocks is blocked there.
- **Knowledge = `knowledge_base/site_knowledge.json`**, generated by `build_knowledge.py` from
  `company.ts`, `services.ts`, `areas.ts`, `questions.ts` and four front-page sections (+ owner documents in
  `knowledge_base/owner_docs/`, each with a `source:` line). **Edit a source, then run `py -3.14 services/chatbot/build_knowledge.py`** —
  `test_knowledge.py` fails CI if the JSON drifts. Comparison ignores CRLF (autocrlf is on here).
- Order of handling: sanitiser → **rules** (`guardrails.py`: emergency first, then personal data,
  injection, price, response time, past work, DIY, off-topic → fixed reply, no model call) →
  BM25 retrieval (nothing relevant → "I don't have that", no model call) → model returns JSON
  citing fact ids → **output check** (uncited, or any price, time promise, link, past-work claim,
  non-company contact detail → discarded). Model down/slow/off → the facts are quoted instead.
- The rules are **rules, not AI** (PRACTICES ML-6). They over-trigger on purpose — and still
  **caught only 5 of 18 emergencies on wording they had not seen** (`eval/run_heldout.py`).
  Safety therefore rests on `SAFETY_NET`: every non-answer, and every reply to a message that is
  a statement rather than a question, says "phone now", added by code. Never remove it because
  the word lists "cover" something. Fix a held-out miss by moving the line to `eval_set.json`
  and writing a fresh one, or the held-out score means nothing.
- Every factual phrase in a fixed reply must come from the knowledge base. The one availability
  claim ("any day of the week, including Sundays") is tested against `services.ts`.
- **Never accept assistant turns from the client.** `history` is the visitor's earlier
  questions only (max 3), each re-checked by the rules; the hook sends only answered ones.
- Logs one JSON line per turn — outcome, rule, prompt version, model, latency, tokens, chunk
  ids — **never visitor text** (POPIA; tested). Bump `PROMPT_VERSION` with any prompt change.
- Retrieval is BM25, not FAISS, on purpose: the FAISS index was **never built** in this repo,
  so the old service always ran with retrieval off. 46 chunks do not need embeddings.
- **The eval (199 cases, `eval/eval_set.json`, run as `test_eval.py`) uses a scripted model.**
  It proves the code around the model, not the model. `eval/run_eval.py --live` needs the
  owner's Groq key and has not been run. Do not report 199/199 as
  accuracy of any kind; the held-out table in the contract doc is the honest figure.
- `npm ci` in `frontend/` installs to the **repo-root** `node_modules` (npm workspace), so an
  empty `frontend/node_modules` is normal.
- `test_health.py` loaders must put the module in `sys.modules` before `exec_module`: Python
  3.14 `@dataclass` looks the defining module up there and raises `AttributeError` otherwise.

**No prices, no invented jobs.** Both were removed rather than restyled:
- `/services` published twelve price ranges (`R3,500 – R15,000`) and response promises
  (`1 hour`, `Same day`) with **no source note and no rate card anywhere in the repo**.
  Removed. Services now render from `src/lib/services.ts` (also used by the home page), which
  has scope and process but no figures. Restore prices only with a source.
- `/gallery` was nine specific "completed projects" — towns, client types, sizes, equipment
  brands ("60kVA Cummins genset"), outcomes ("restored power within 90 minutes") — with
  **nothing recording that any job happened**. Fabricated case studies, same class as
  fabricated testimonials. Now "The work we do": **kinds** of work, no town, client, figure or
  outcome. Never add a specific past job without a record that it happened.
- **5 of the old gallery's 8 hot-linked Unsplash IDs did not match their captions** — a solar
  eclipse captioned "cold rooms", a pump captioned "generator", a workshop captioned
  "wiring", two 404s. The IDs had evidently been guessed.

**Photos — `src/lib/photos.ts` is the only source**
- Every photo on the public site is registered there with `src`, `alt` and `representative`.
  To use the company's own photos: name each file after the entry it replaces, run
  `py -3.14 tools/site-photos/publish.py FOLDER`, write the alt by looking at each one, set
  `representative: false`. Nothing else changes.
- **Never copy a photo into `public/` by hand.** A phone writes the place into it, and at a job that
  place is a customer's address. The tool keeps only the picture, cuts it to 4:3 and makes one copy
  for each width in `content/photo-widths.json` (which `next.config.ts` and the loader read too).
- **Nothing on a page comes from another company's server.** The photos were links to Unsplash until
  29 December 2026, so Unsplash saw every visitor's internet address. `/privacy` says that opening a
  page contacts no other company: `build:site` fails if one does, and the CSP allows our own only.
- The current set are **representative stock**: found through Unsplash search with the **free
  licence filter** (no Unsplash+, which is paid; no iStock, which Unsplash mixes into results),
  and **every one viewed by eye on a contact sheet** before use. Rejected on sight: a
  self-storage corridor (not a cold room) and a shirt reading "AUTHORIZED INSTALLER"
  (another firm's credential, implied). Equipment and hands are preferred to faces — a stock
  face implies "our technician".
- **Never use an image you have not looked at, and never write alt text blind.** Both happened
  here and were reverted.
- The footer prints "Photos on this site are representative stock images" while
  `HAS_REPRESENTATIVE_PHOTOS` is true; it disappears by itself once every photo is real.
- `SERVICE_PHOTOS` is a `Map`, not an object — `photos[id]` trips detect-object-injection.
- `src/lib/work.ts` lists the **kinds** of work with their photos; the home-page
  `WorkCarousel` and `/gallery` both render it. The carousel auto-advances every 5s and must
  keep its WCAG 2.2.2 controls: a Pause button, pause on hover and on focus, and no
  auto-advance under `prefers-reduced-motion`. It mounts photos as they come up (not all
  eleven at once), and renders every slide toggled by `i === active` — `WORK[active]` trips
  detect-object-injection. On phones and tablets the caption sits under the photo; overlaid, it covered
  it. On a computer it lies over the photo's foot, on a shade never lighter than 80% (`.slide-words`).
- **Images in the static export go through `src/lib/image-loader.ts`**, a custom next/image
  loader (site build: `loader: "custom"`), not `unoptimized`. It answers each width
  with the smallest copy that fills it, so a phone does not download a desktop's photo. Other local
  files pass through unchanged — give those `<Image>`s `unoptimized` (as `Logo` does) or Next warns.
- **Never write alt text for an image you have not looked at.** It happened once here and was
  reverted; the original alt text turned out to be stale anyway.
- `services.ts` `howItRuns` steps and the "you see the quote before any work starts" line in
  `ProcessSection` are **drafted process copy, awaiting the owner's confirmation**. They are
  commitments, not figures, but they are still claims.

**Brand and design tokens** (`tailwind.config.ts`, `globals.css`)
- `brand-*` is **gold**, anchored on the company's `BrandGold` **`#FFC529`** at `brand-500`.
  `industrial-*` is **charcoal**: `950 = #12131B` (ground), `900 = #222736` (cards/inputs),
  `400 = #A5AEBE` (secondary text). Taken from the Manager app's `Colors.xaml` via its
  `docs/ui-direction.md`. Token *names* did not change, so components picked it up unedited.
- **Gold is a text colour on dark grounds only.** Gold on white is ~1.7:1 and fails AA. A gold
  *background* always carries `text-industrial-950`, never white — `.btn-primary` had exactly
  that bug, inherited from the stock amber palette.
- **No third accent.** The logo's red `#E31B38` is the `mark` token: it belongs to the logo and
  to danger states, never to buttons, links or headings.
- The real logo is `public/brand/re-logo.svg`, copied from the Manager app. What was there
  before was a hand-drawn house-and-"RE" in generic amber, captioned "Official Rams @Elec
  mark". It was not official. Do not reintroduce a drawn substitute.
- `.gradient-text`, `.card-glow` and `.glass` are **retired in place** — same names, new
  definitions (solid gold, plain card, solid panel). They are used across 8/3/1 components and
  deleting a `@layer components` class raises no error anywhere; Tailwind just stops applying
  it and the component quietly loses its styling. Redefine, then delete once unreferenced.
- `src/app/admin/analytics/**` still hardcodes `#f59e0b`/`#1e293b` in Recharts props. Those
  pages are not in the public build and were left alone; they will look off-brand until the
  admin UI gets its own pass.

**Public site surfaces — blended, never plain** (`globals.css`, "Public site surfaces")
- Every public section is `.field-light`, `.field-dark` or `.field-brand`. The field sets its own
  blend **and** the colours of what stands on it, as variables: `text-fg`, `text-soft`,
  `border-line`, `text-accent`, `text-tick`, `text-danger`, plus the button, card, pane and focus
  colours. Do not write `text-white` or `industrial-*` in a public component; use those.
- `.surface` is a card, `.pane` a panel inside one, `.input` a form field. `.field-turn` moves the
  pool of colour, so two sections of the same kind never match. Alternate light and dark; use
  `.field-brand` once per page.
- All colours are the existing ones or blends of them. The hex list in `:root` is the fallback for
  browsers without `color-mix()`; the `@supports` block under it is the recipe. Change both.
- `body` keeps a plain `bg-industrial-950` on purpose: it is shared with the private app and never
  shows on the public pages.
- **The one idea is the house in the company's logo, opened** (`components/home/HousePicture.tsx`).
  The roof is the only place the mark's red appears outside the logo and the danger states,
  because it is the logo's roof.
- The opening movement runs once, in under two seconds, and its resting state is the finished
  picture, so it is complete with reduced motion. Text never fades in on scroll.
- Link previews: `lib/share.ts` and `public/brand/share/` (made by `tools/site-renders/share.mjs`).
  Next replaces the whole `openGraph` object per page, so each page sends a complete one.
- **Running text is as wide as so many `rem`, never `ch`** (headings may use `ch`). `ch` is measured in
  the font, so the lines re-wrap when the web font arrives. It has been got wrong twice.
- **Phones from before 2022** (an iPhone below iOS 15.4, an old Android browser): no `.at()` on a piece
  of text (Next adds it for lists only), a `vh` line before every `dvh` one, and a way out where
  `<dialog>` is missing. The scroll scenes need `@media (scripting)`, so those phones get the
  finished picture. This was imitated in Chrome; the site has never been opened in Safari.
- **A part a page can do without may never take the page with it.** One file that does not arrive (a weak
  phone connection) makes React give up on the whole page: a black screen, no phone number. So `dynamic()`
  never gets a bare `import()`: wrap it in `orWithout` (`lib/without.ts`; a test looks for this). What
  still breaks shows `Broken.tsx` with the phone number, through `(public)/error.site.tsx` or
  `global-error.site.tsx`. `src/instrumentation-client.ts`, which Next runs before anything else, repairs
  `address//page`, which Next cannot open.
- **`<main>` holds the page in a `<Fragment key="page">`. Leave it there.** `error.site.tsx` is a file of its
  own, and the page waits for it. Without the Fragment `<main>` itself does the waiting, and React 19.2
  then sometimes compares it with its own first child (error 418) and draws the whole page again (react
  issue 37584; fixed in 19.3, but Next brings its own React). Nothing fails, it is only slower and it shows.
- **A visitor's browser may translate the page.** It swaps every piece of text for elements of its own,
  so words React changes in place would stop changing. A number that counts, and the logo ("Rams" are
  sheep), carry `translate="no"`.
- **Nothing may move once drawn.** Three faults of this kind were found by measuring with a cold
  cache, not by eye: a paragraph width in `ch` (another size in the stand-in font, so one line more
  until the web font came: use `rem` in the opening), an image with both width and height on `auto`
  (no room kept until it loads), and slideshow captions of different heights (all share one grid
  cell). An earlier note here blamed the first on screenshots; that was wrong.

**Rendered pictures and scroll scenes** (`tools/site-renders/`, `components/motion/`)
- Every object on the public site is a 3D model of ours, rendered in Blender. `BRIEF.md` is the
  modelling brief, `objects/*.py` one model each, `shoot.py` renders (it queues: one at a time),
  `publish.py` writes `public/art/*.webp`, `content/art-sizes.json` and `content/builds/*.json`.
  Never edit those by hand; change the model and publish again. Blender is not in the repo: set
  `BLENDER` to a 5.2 LTS `blender.exe`.
- They are pictures of **kinds** of equipment. No make, model number, reading or price in them.
- **The bakkie drives in, it is never put together** (`DriveIn.tsx`, `drive.ts`): asked for on 29 December
  2026. It is in `VEHICLES`, not in `BUILDS`. It sets off when 60% of its place is in view and takes its own
  2.9 s, whatever the scroll does: a car that stops halfway looks broken. Speed, wheels and nose come from one
  formula, so the wheels cannot slip. Its layers come from one render: `shoot.py … layers=drive` (`drive.py`).
- **Every machine on a public page puts itself together as it is scrolled to**, asked for by the owner.
  Show one with `<Machine>` (`components/art/`); `<Art>` is for icons. How each is put together is one
  list, `lib/equipment.ts`. When `/services` became one page per service it lost all five it had, no
  check said so, and they were missed on a phone the same day. `build:site` now counts them.
- `BuildUp` (pinned while it builds) and `BuildInline` (in the flow, `useArrival.ts`) write one number, `--p`,
  and CSS does the rest with transform and opacity. No motion without scripting or with reduced motion:
  then the finished picture and every step's words show. Do not animate from React state.
- `BuildInline` never builds in less than 1.7 s, or one flick of a wheel is over before anybody sees it,
  and a machine that is already plain to see when the page opens builds itself then.
- A browser does not fetch a lazy picture that is still outside its clipped panel, so a scene asks for all
  its parts itself (`fetchParts`). Small machines use half-size parts, `public/art/half/`
  (`publish.py --half NAME`).
- Part names in a `*.json` build and in the section that uses it must match. In a browser a wrong name
  raises no error, the part just never arrives; `build:site` and `tests/machines.test.ts` look for it.
- A finished picture and its parts must be rendered with the same ground and camera, or the machine jumps when
  the finished one takes over. After a change to `kit.py` or `nature.py` render both again (`layers=1`). It
  happened to two machines; a test now compares the shapes.
- A browser keeps the pictures in `/art/` and `/photos/` for a day under their name. One that is rendered again
  under the same name can stand beside new parts until then.
- The movement is for screens only: on paper, with reduced motion or without scripts, everything is finished.
- Parts carry `pointer-events: none`. Before a machine is built they wait, invisible, up to a screen away, and one
  lay over the phone button.
- Blender traps: hiding the shadow floor also turns the sun off, so parts are rendered in their own
  run; AgX washes the gold out (the kit uses Khronos PBR Neutral); WebP alpha below 100 draws rings
  in soft shadows; smoothing must leave out solid pixels or every object gets a grey ring.
- The small pictures in the menu and the search are `public/art/small/`, written by `publish.py`
  too. The phone's home-screen icons come from `tools/site-renders/icons.mjs`.
- To look at a scroll scene, film it at several scroll positions, at a phone's size too. A full-page screenshot shows
  nothing useful, and one taken too fast shows blank pictures that are only still loading. Film a first visit too, with
  the cookie question not yet answered: with the answer set beforehand, nobody saw what the card covers.

**Frontend** — strict separation so UI can be redesigned (v0.dev) without touching logic.
- `src/lib/api/*.ts` = data fetching, no React. `src/hooks/*.ts` = headless state, zero markup.
  `src/components/**` = presentation only.
- **Never** put an API key in a `NEXT_PUBLIC_*` var. Services are API-key gated, so browser calls
  go through a same-origin proxy route in `src/app/api/*/route.ts` holding `INTERNAL_API_KEY`.
- Proxy routes must `try/catch` the `fetch` and return **503**, not let ECONNREFUSED become a 500.
- Tailwind tokens: `brand-*` (gold) and `industrial-*` (charcoal) — see the brand block above.
  Do not introduce a new palette.
- Fonts via `next/font` — **never** hand-write `<head>` in App Router (React 19 hoists `<link>`
  and breaks hydration).

**Terraform (Azure root, `terraform/*.tf`)** — designed, never provisioned (ECCU524), but CI now
type-checks it (`terraform-azure` job). Provider is `azurerm ~> 4.0` with no committed lock file,
so it resolves the newest 4.x on every run. azurerm 4.x traps that were actually hit here:
- `azurerm_monitor_diagnostic_setting`: the `log` and `metric` blocks and the nested
  `retention_policy` block were **removed in 4.0**. Use `enabled_log` / `enabled_metric`, and set
  retention on the Log Analytics workspace instead — that is what backs the 90-day POPIA claim.
- `azurerm_postgresql_flexible_server`: `delegated_subnet_id` and `private_dns_zone_id` are a
  **pair** — the provider rejects one without the other, and `public_network_access_enabled` must
  then be `false`. The DNS zone name must end `.postgres.database.azure.com`.
- Same resource: `password_auth_enabled = false` **forbids** `administrator_login`, and
  `active_directory_auth_enabled = true` **requires** `authentication.tenant_id`. The old config
  set a login while disabling password auth, so it could never have applied.
- `azurerm_security_center_setting.setting_name` is case-sensitive: `Sentinel`, not `SENTINEL`.
- `azurerm_web_application_firewall_policy` rate limiting uses `rate_limit_duration`, an enum
  (`OneMin` | `FiveMins`) — there is no `..._in_min` numeric argument.
- Key Vault's `enable_rbac_authorization` is deprecated for `rbac_authorization_enabled` (removed
  in provider v5).
`validate` is offline and needs no credentials, but it only type-checks — it cannot tell you the
config would apply. Do not let "CI validates the Azure module" drift into "the Azure module was
deployed."

Since `terraform` is not installed locally, a Terraform change costs a CI round trip per mistake.
Cheap way to cut that to one: parse the files with `python-hcl2` (catches syntax), then grep every
argument name used against the provider's own docs, which are plain markdown at
`raw.githubusercontent.com/hashicorp/terraform-provider-azurerm/v<VERSION>/website/docs/r/<resource>.html.markdown`
— pin `<VERSION>` to what `~> 4.0` actually resolves to (check the GitHub releases API), not `main`,
which is already documenting v5. That caught all seven issues before the first push.
`terraform fmt -check` does tolerate this repo's CRLF `.tf` files — verified, not assumed.

**Airflow** — DAGs go in `etl/dags/`, NOT `airflow/dags/`. `docker/Dockerfile.airflow` builds
with context `./etl` and bakes `COPY dags/`; anything in `airflow/dags/` is never deployed.
The image is **Airflow 3** (pinned): use `schedule=` (`schedule_interval` was removed),
`from airflow.sdk import DAG`, `PythonOperator` (no TaskFlow anywhere), SQLAlchemy
`create_engine` + `text()`. The image build imports every DAG (`etl/scripts/check_dags.py`).
It also purges `libxml2`, `linux-libc-dev` and `openssh-client` (CRITICAL CVEs, no fix released)
plus the 8 packages that depend on them, by exact name with `dpkg --purge` — `apt-get purge` of the
three alone fails. A DAG needing SSH, SAML or a compiler must revisit that. The base image brings its own
version of many Python packages, and pip leaves one alone while it fits: a repaired version must be the
**lower bound** in `etl/requirements.txt` (`pyarrow>=16` kept 25.0.1, CVE-2026-111497). **`docker-compose.yml` still runs
`command: webserver`, an Airflow 2 command**; Airflow 3 uses `api-server` plus a separate
`dag-processor`, so the compose Airflow services are not expected to start until that is changed.

**Testing** — `pytest.ini` sets `--import-mode=importlib`, `testpaths = services tests`. Each
service has `test_health.py` loading `main.py` by explicit path (all share the basename).
Standard tests: health reachable unauthenticated (200), main endpoint 401 without API key.
Root `tests/` holds cross-cutting tests belonging to no single service (the shared `security/`
middleware). `ci.yml` passes paths explicitly, which **overrides `testpaths`** — add new
directories in both places or they silently never run in CI.

**CI** — `ci.yml` installs *all* service requirements into ONE env, so a heavy dependency
collides across services. That is why CrewAI has its own isolated `test-crew` job (it conflicts
with triage's `numpy<2.5`, required by shap's numba). `terraform-aws` validates
`terraform/aws/` only; `terraform-azure` validates `terraform/*.tf` (the Azure root) — both
use `init -backend=false`, no credentials, no cloud contact, nothing provisioned.
Both workflows trigger on push to `main` **and** on PRs targeting `main` — so open a PR to
get verification.

---

## Recurring bug class: the silent no-op

Nine separate instances found. Look for this pattern — and for its inverted form, where a
*missing or drifting* configuration succeeds while providing nothing:
1. `status = "Complete"` vs lowercase `complete` — query matched zero rows, reported success.
2. `POST /loadshedding/subscribe` ran `UPDATE ... WHERE phone = :phone` and returned
   `{"status":"subscribed"}` regardless of `rowcount`. Now returns `matched`.
3. Docker healthchecks used `curl`, absent from `python:3.12-slim` and `node:20-alpine`. Probes
   exited −1, every service was permanently `unhealthy`, and `depends_on: service_healthy` could
   never resolve — which *looked* like a startup-ordering problem. Now uses `python -c` / `node -e`.
4. `Dependency Review` failed on every PR for months because Dependency graph was *off* on the
   repo — a config error, not a code problem, so it produced no findings while looking like a
   working gate. Its first real run immediately found the pg8000 CVE.
5. `sqlalchemy>=2.0.0` was unpinned, so CI silently resolved 2.1 on 2026-10-09 and the
   `postgresql://` default DBAPI changed under it. Red for a month. **Local stayed green**
   because this machine happens to hold 2.0.49 — an unpinned range means "tested nowhere in
   particular".
6. The Trivy gate (`security.yml`, "Check for CRITICAL CVEs") printed "0 CRITICAL CVEs" while
   scanning nothing: a missing report was skipped, an unreadable one became `0` via
   `|| echo "0"`, and `"Vulnerabilities": null` (Trivy's output for a clean target) crashed
   `.get(..., [])` into the same `0`. It also stopped at the first bad image and never uploaded
   the reports. Now every listed image must have a readable report, all are counted before it
   fails, and the upload runs `if: always()`. The first honest run found 36 CRITICALs in Airflow. It
   names each one since 30 December. **It does not see Node itself**: it said 0 for the web image while that ran
   Node 20, which ended on 30 April 2026 with the same hole open. Keep `frontend/Dockerfile` and the
   workflows on a maintained line by hand (24, until April 2028).
7. `docker/Dockerfile.airflow` was `FROM apache/airflow:2.10.0`, but `etl/requirements.txt`
   listed `apache-airflow>=2.9.0`, so pip silently **upgraded the image to Airflow 3.4.1** —
   which removed `schedule_interval`, so every DAG fails to import. Airflow is now pinned on
   the pip line (`"apache-airflow==${AIRFLOW_VERSION}"`) and is not in requirements.txt.
   2.11.0 was tried and cannot install beside SQLAlchemy 2.0, so the DAGs moved to Airflow 3.

8. The chat service loaded a FAISS index from `knowledge_base/faiss_index` that was never built —
   the directory did not exist. It logged a warning, reported `vectorstore_loaded: false`, and
   answered every question anyway, from the model's own knowledge or from hard-coded fallbacks
   that quoted prices. "RAG" with retrieval switched off. Replaced (see Website chat).
9. The finished chat was left out of the live site by the normal build, which printed one line about
   it. CI even checked that it was absent. A feature that is off must be a decision somebody can see.

Also fixed: `SecurityLogger` was instantiated but never called (dead audit logging);
CSP forbade `unsafe-eval`, killing React Fast Refresh and therefore all hydration in dev
(`next.config.ts` now branches on `NODE_ENV`; production stays strict).

---

## Verification commands

```bash
# Python  — use `py -3.14`, NOT bare `python`/`pytest`. See the local env note below.
py -3.14 -m flake8 services/ etl/ --count --select=E9,F63,F7,F82 && py -3.14 -m black --check services/ etl/
py -3.14 -m pytest services/ tests/ -v

# Frontend  (NEVER run `npm run build` while `next dev` is running — both write .next/ and it corrupts)
cd frontend && npx tsc --noEmit && npx eslint . --max-warnings 0 && npm run build

# Schema
cd packages/db && npx prisma validate

# Stack
docker compose config && docker compose up -d

# Terraform (Azure root) — offline, no credentials, provisions nothing
cd terraform && terraform fmt -check -recursive && terraform init -backend=false && terraform validate
```

**Local env note:** dev machine has **two** Pythons and the wrong one is on PATH.
`py -3.14` holds the app dependencies (fastapi, jwt, groq, sklearn) — but bare `pytest.exe`
resolves to **3.13**, which has pytest and nothing else, so every service test dies at
`ModuleNotFoundError: No module named 'jwt'` during collection. That is a PATH artifact, not
a broken test. Always `py -3.14 -m pytest`.

Containers are 3.12. CrewAI needs <3.14, so verify crew in Docker, not locally — its tests
skip on 3.14 (expect `34 passed, 4 skipped`, ~4 min, mostly shap/xgboost import time).
`terraform` is **not installed locally** — `fmt -check` and `validate` run only in CI
(both `terraform/aws/` and `terraform/`). Terraform changes need a PR to get verified.
Note `black --check` in CI covers `services/ etl/` **only** — `security/` has never been
black-formatted and 7 files there would be reformatted if the scope were widened. Port 5432
is often taken by another project's `community-ride-db` — our postgres then fails to bind.

---

## State as of 2026-09-07

**On `main`.** All PRs merged (#14 closed as superseded, #15–#17 squash-merged).
main now includes everything: security hardening, XGBoost quote estimator (**MAE R11,280.65 ·
R² 0.5121 · CV MAE R10,393.38**, 108/27 split, synthetic data), the landing page, CrewAI crew,
Module 10, AWS Vendor Upgrade Phases 0–3, follow-up Lambda + EventBridge, the Azure
Terraform validation fix, and all frontend pages. Zero open PRs.

**Frontend complete (38 routes, build passes):**
- Public: `/`, `/services` and six `/services/<id>`, `/gallery`, `/areas`, `/questions`, `/inquire`,
  `/privacy`, `/terms`, `/accessibility`; `/login` in the private build only. What was compared with
  well-known sites, and what was left out for want of a fact: `docs/design/site-comparison.md`
- Portal: `/dashboard`, `/equipment`, `/service-history`, `/compliance`, `/chatbot`
- Admin: `/admin/jobs` (Kanban board), `/admin/analytics` (7-page Recharts dashboard inc. followups)
- Analytics pages: overview, inquiries, revenue, equipment, technicians, load-shedding, followups
- Analytics API routes query Prisma directly (`src/lib/db.ts` singleton, explicit `datasourceUrl`
  override to avoid Prisma `.env` auto-loading from `packages/db/.env`)
- API proxies: `/api/triage/*`, `/api/dispatch/*`, `/api/admin/jobs`, `/api/chatbot`,
  `/api/model-metrics`, `/api/alerts/subscribe`, `/api/auth/[...nextauth]`
- All browser→service calls now go through same-origin proxy routes (no `NEXT_PUBLIC_*` API keys).
- The Streamlit `dashboard/` directory is retained as reference but the production analytics
  dashboard is the Next.js admin section (unified auth, design system, no extra container).

**Frontend UI overhaul (superseded by the public-site redesign above; kept for history):**
- Landing page now has 11 sections: Hero (with Unsplash background image), AI Inquiry, Services
  Bento, Process ("Blueprint to Mastery"), Quote Estimator, Risk, About (with image + stat
  overlay), Security/Trust, Testimonials, Load-Shedding Alerts, Contact (phone/email/location/
  hours), and Closing CTA.
- Gallery page at `/gallery` with 9 projects across 4 categories (cold rooms, electrical, HVAC,
  emergency), Unsplash stock photos, category filtering, and a transparency note explaining
  images are representative until real project photos arrive.
- Services page enhanced with full-bleed hero image header, 3 featured capability cards, process
  section, and emergency CTA.
- Navbar updated: Gallery + Contact links, Login link (desktop + mobile), preserved phone CTA.
- `auth.config.ts` now imports the shared `prisma` singleton from `@/lib/db` instead of creating
  its own `PrismaClient()` — fixes the Prisma `.env` auto-loading bug where auth hit the wrong DB.

**Seed data now includes admin user and follow-ups:**
- `packages/db/prisma/seed.ts` creates: 12 service types, 22 customers, 5 technicians,
  ~49 equipment, 60 jobs, 30 inquiries, 15 quotes, 30 maintenance schedules, 112 load-shedding
  events, 40 notifications, 1 admin user (`admin@example.com` / `password123`, bcryptjs hash),
  and 25 follow-ups with satisfaction/sentiment data.
- The admin password is a dev-only `$2a` bcryptjs hash. Never deploy with this credential.
- **Seed contact data is deliberately fictional** so screenshots can be shared: emails on
  `example.com` (reserved by RFC 2606 — it can never be a real mailbox), phones in the
  `+270…` range (never issued in South Africa), and streets called "Sample Street" with the
  real suburbs kept, because area-based logic uses them. The seed used to carry realistic
  `+2782…` mobiles, emails on the real domain `email.co.za`, technician addresses on the
  client's own domain, and real street names. Do not reintroduce realistic values.

**AWS Vendor Upgrade (Phases 0–3) — now on `main`:**
- **Phase 0** (S3 Gold Parquet + Glue Crawler/Catalog): `glue.tf`, `etl/loaders/s3_loader.py`.
- **Phase 1** (SageMaker Training + Registry + Serverless Inference):
  `sagemaker.tf`, `services/triage/sagemaker/`. Endpoint gated behind
  `enable_sagemaker_endpoint = false`.
- **Phase 2** (Textract fallback): `etl/extractors/textract.py`, `pdf.py` updated.
- **Phase 3** (Bedrock as second CrewAI backend): `agents.py` accepts `bedrock/<id>`.
- **Phases 4–5** not started (Streamlit-on-Athena, streaming + champion-challenger).

**Region: `af-south-1`** across all defaults. af-south-1 is opt-in — enable it in the AWS
console before the first apply.

**Module 11 (AWS) — still never applied. No AWS account has been touched.**
`terraform/aws/` defines budgets ($8/mo ceiling), sentiment + follow-up Lambdas + Function URLs,
the artifacts bucket, Glue Catalog/Crawler, SageMaker Model Registry + gated Serverless
Inference, EventBridge scheduled trigger, and least-privilege IAM roles. Every billable resource
carries `depends_on = [aws_budgets_budget.monthly_cost]`.

**Azure Terraform** — now validated in CI (`terraform-azure` job). Seven issues fixed. Still
designed-never-provisioned.

**Module 10 Parts E & F now implemented:**
- **Part F** — Follow-up analytics page at `/admin/analytics/followups` with sentiment
  distribution, satisfaction ratings, theme breakdown, response rate, recurrence rate,
  monthly volume, and ML readiness banner (7 KPIs + 4 charts).
- **Part E** — Failure-recurrence model scaffold at `ml/training/`:
  `train_recurrence.py` (XGBoost classifier, 100-record training gate, 5-fold CV),
  `score_equipment.py` (writes `risk_score` back to equipment table).
  The model will not train below 100 labelled follow-ups — it writes a skip-marker instead.
- `npx prisma generate` re-run so the Prisma client includes `FollowUp`.

**Architecture documents (2026-10-09) — `docs/architecture/`:** written from a read-only pass.
- `as-built.md` — what runs today (local Compose only), every component tagged
  WIRED / CONFIGURED / DOCS ONLY with a path, plus what the repo cannot prove.
- `target-state.md` — AWS `af-south-1`, **all PLANNED**. Two tiers: a **Core** the business
  would actually need, and a **Practice track** (build once, measure, write up, switch off).
  Its "Skill lanes" tables map controls to the eleven C|CSE (ECCU524) modules and to
  data-security, DevSecOps, AI/ML-engineering and data-science lanes.
- `why.md`, `security-view.md` (secrets by name only), `gaps.md` (66 items in three phases —
  the one-a-day work list; each has a pass/fail check).
- Pictures in `img/` are drawn from the Mermaid blocks by `render-diagrams.sh` — edit the
  block, rerun, commit both.
- The Core is estimated at $40–70/mo; the Terraform budget ceiling is $8
  (`terraform/aws/variables.tf:60`). Raise the ceiling on purpose before building Core.
- The older `README.md`, `data-flow.md`, `database-schema.md` in that folder predate these;
  `README.md` there still says "Next.js 16", "Vercel Deployed" and Railway/Render. Not true.
- Designed ≠ deployed applies to every line of the target. Do not blur it.

**CI on `main` was red from 2026-10-09 to 2026-11-04** — one job, `Test Python`, failing at
collection on the SQLAlchemy 2.1 / psycopg default change described under Conventions. Fixed by
pinning `<2.1` and naming the driver in every default URL. The other eight CI jobs were green
throughout, which is why it went unnoticed.

**Still open:**
- **The cookie card, menus and new pages are built but not live.** They are on a test address
  (Cloudflare Pages, "Preview", commit `d08e344` since 30 December 2026), for the company to read
  `/privacy`, `/terms` and `/accessibility` first. The live site is `8c3e5d0` since 30 December (branch
  `fix/site-lost-file`: the version of 28 December with three repairs, one for the black screen and two for
  the quote form on a slow line).
- **A language model behind the website chat** needs an endpoint on the Manager app that does not
  exist (`docs/integration/website-chat.md`, section 2), the owner's Groq key, `run_eval.py --live`
  and a line in the privacy notice. The chat on the site works without any of it.
- **`next/font` can silently ship a fallback font.** It fetches each weight from Google Fonts
  at build time with a **3s timeout**, and on a slow link the build *succeeds* with only
  `Failed to download 'Inter' from Google Fonts. Using fallback font instead.` Measured on
  this laptop: `fonts.googleapis.com` answers in **~4.4s**, so it is latency, not a block —
  which is worse, because it works often enough to look fine. Weights were trimmed (Inter 7→4,
  Archivo 3) to cut the number of fetches. The served CSP allows `font-src 'self'` only, which
  is correct *because* next/font self-hosts; the build host just has to actually get the files.
  **Check the build log for that warning before shipping a deploy.**
- **16 of 17 frontend API routes have no session check** (no `middleware.ts`; only the
  NextAuth handler imports `auth`). Portal/admin *pages* are gated in layouts — the data
  routes behind them are not, including the seven analytics routes that read Postgres.
  Gap 1 in `docs/architecture/gaps.md`. "Unified auth" is not yet true for the admin APIs.
- **Module 10 ML model** requires a running Postgres with 100+ labelled follow-ups to train.
- **Two coexisting SSM path schemes** in `terraform/aws/main.tf` — needs its own change.
- **`docs/benchmarks/bedrock-vs-groq.md` does not exist yet** — needs real Bedrock credentials.
- **Dependabot security updates are disabled** — enable in Settings → Code security.
- **All 11 photos are stock** — replace with the company's own when available (see Photos above).
- **`packages/db/.env`** still points to port 5433 (another project). Local dev must set
  `DATABASE_URL=postgresql://postgres:postgres@localhost:5432/rams_elec` in shell environment.
- **`docker-compose.yml`** image changed to `postgres:16-alpine` to match existing volume data.

**Assistant permissions:** PR *merging* is blocked by the safety classifier (the user runs it);
PR *creation*, pushing and committing are fine. Never handle AWS keys or any credential.

See `docs/build-journal.md` for the full chronological record and reasoning behind each decision.
