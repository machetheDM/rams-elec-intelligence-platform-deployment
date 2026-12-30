# Build Journal

Maintained per `CONTRIBUTING.md` — updated after each module with what was built, key decisions, challenges, and lessons learned.

---

## Structural Foundation Fix — 2026-07-25

### What was built

`docker-compose.yml`, CI (`.github/workflows/ci.yml`), and the security scan pipeline (`.github/workflows/security.yml`) were fixed to match the repo's real layout and to actually run end-to-end, instead of silently failing:

- `docker-compose.yml`'s `web` and `streamlit` services pointed at empty scaffold directories (`apps/web`, `apps/dashboard`) left over from an earlier structure; real code lives in `frontend/` and `dashboard/`. Build contexts corrected.
- `services/triage` and `services/dispatch` import the repo-root `security/` package (Module 2 hardening — JWT auth, rate limiting, input validation, audit logging) via a relative `sys.path.insert`, but their Dockerfiles built from a per-service context that didn't include `security/`. Both Dockerfiles now build from repo root, mirroring the on-disk layout inside the image so the existing relative-import logic in `main.py` keeps working unmodified. Added a root `.dockerignore` since this widens the build context.
- `security/auth/api_key_middleware.py` exempted the literal path `/health` from API-key checks, but every service mounts its health check under its own prefix (`/triage/health`, `/dispatch/health`, etc.) — so the API-key gate was silently blocking Docker's own `HEALTHCHECK` on every hardened service. Changed to a suffix match.
- `security/auth/jwt_middleware.py`'s dependency, PyJWT, was missing from `triage` and `dispatch`'s `requirements.txt` — `security.setup` imports it unconditionally, so both services would have failed to start regardless of the Docker fix above. Added.
- `ci.yml` and `security.yml` both referenced `apps/web` (empty) instead of `frontend`, and built two dead/orphaned Dockerfiles (`docker/Dockerfile.web`, `docker/Dockerfile.fastapi`) that hardcoded the same wrong paths. Deleted both files; CI and the Trivy container-security scan now build the seven real images (`frontend`, `triage`, `dispatch`, `loadshedding`, `chatbot`, `dashboard`, `airflow`) directly — so the container security scan that's part of the Module 3 DevSecOps story now actually scans what would be deployed, not two placeholder images.
- `pytest services/` was collecting zero tests (none existed) and failing non-zero by default. Added a `test_health.py` smoke test per service (FastAPI `TestClient` against each real health endpoint) — minimal, but for `triage`/`dispatch` it doubles as a regression guard that the app still imports and mounts `security/` correctly. Added a root `pytest.ini` (`--import-mode=importlib`) since all four services share the basename `test_health.py` and aren't Python packages.
- `test-python` in `ci.yml` only installed `triage`/`loadshedding` requirements; added `chatbot`/`dispatch` so the full `services/` tree can actually be collected and run.

### Key decisions

- Kept `loadshedding` and `chatbot` on their existing per-service Docker build context — they don't import `security/` yet, so widening their context wasn't needed for this pass. Wiring them into the Module 2 hardening is next.
- Chose explicit `docker build` commands over a single `docker compose build` in CI, matching how the pre-existing Trivy scan step needed individually tagged images anyway — one build definition per artifact, mirrored identically between `ci.yml` and `security.yml`.

### Lessons learned

The five graded coursework modules were internally consistent (audit → hardening code → CI → cloud docs → doc pass), but nobody had exercised the full pipeline end-to-end against the actual repo layout — the `apps/` vs `frontend/`/`dashboard/` split happened after the compose/CI files were written and was never propagated. "The security middleware exists and is imported" and "the container that ships actually starts up with it" turned out to be two different claims — worth a real `docker-compose up` + `scripts/integration_test.py` run as a standing check going forward, not just code review.

---

## Security Hardening — chatbot & loadshedding, and a real bug in the existing middleware — 2026-07-25

### What was built

Extended the Module 2 security pattern (already live on `triage`/`dispatch`) to the two remaining services, and fixed a defect in the shared middleware that testing this properly for the first time surfaced:

- `chatbot` and `loadshedding` now call `security.setup.apply_security_middleware` instead of a wildcard-CORS `CORSMiddleware`. `chatbot`'s `ChatRequest.message` — the highest-risk field in the repo, since it's injected straight into an LLM prompt — is now routed through `sanitize_prompt_input`, and its `conversation_history` is filtered to `role in {"user","assistant"}` with sanitised content only (previously a client could inject a fake `"role": "system"` message to override the system prompt). `loadshedding`'s `/subscribe` body is now `extra="forbid"` with SA-phone and area-zone whitelist validation.
- Both services' Dockerfiles/build contexts widened to repo root, same reasoning as `triage`/`dispatch`'s fix above (they now import `security/` too). `pyjwt` added to both `requirements.txt` (same latent gap as before — `security.setup` imports it unconditionally).
- **`sec_log = SecurityLogger(...)` was dead code in `triage`/`dispatch`** — instantiated, never called anywhere, despite both services' docstrings claiming "Audit logging: SecurityLogger emits structured JSON to stdout + DB." Rather than copy that gap into two more services, `security/setup.py` now accepts a `security_logger` param and wires it into every middleware: `APIKeyMiddleware` and `JWTAuthMiddleware` now log `AUTH_FAILURE`/`AUTH_SUCCESS`/`API_KEY_USAGE`, `RateLimiterMiddleware` logs `RATE_LIMIT_HIT`, and a new `RequestValidationError` handler logs `VALIDATION_FAILURE` on every Pydantic rejection. All four services construct `sec_log` before calling `apply_security_middleware` and pass it through.
- **Found via testing, not review**: raising `HTTPException` from inside a `BaseHTTPMiddleware.dispatch()` (the pattern all three middleware classes used) does not get converted to a proper error response by Starlette — `ExceptionMiddleware`, which does that conversion, sits *inside* user-added middleware in the stack, so the exception propagates past it and would have surfaced as an unhandled 500 in production instead of 401/429. `api_key_middleware.py`, `rate_limiter.py`, and `jwt_middleware.py` now return `JSONResponse` directly. Caught by a new test (`test_recommend_rejects_requests_without_api_key`) that actually asserted on the status code instead of just checking the endpoint was "protected."
- A second bug in my own new validation-failure handler, caught the same way: `RequestValidationError.errors()` can contain a raw `ValueError` object (in `ctx.error`), which isn't JSON-serializable — `JSONResponse(content={"detail": exc.errors()})` crashed with a 500 the first time a validator actually rejected something. Fixed with `jsonable_encoder`, the same way FastAPI's own default handler does it.
- Also fixed: `RateLimiterMiddleware`'s exempt-path check had the identical `/health` vs `/triage/health` suffix bug as `api_key_middleware.py` (fixed in the prior entry) — Docker's `HEALTHCHECK` could eventually have been rate-limited.
- Real security-behavior tests added per service (not just health checks): API-key rejection on a real business endpoint for all four services, area-zone validator rejection for `loadshedding`, prompt-injection sanitisation for `chatbot`.

### Key decisions

- Centralised `security_logger` wiring in `security/setup.py` rather than duplicating call sites in each service — one place to get right, four services get it for free.
- Reused `log_auth_failure(source_ip, email, reason)` for API-key rejections (passing `email=""`) rather than adding a new `SecurityLogger` method — `SecurityLogger`'s method set was designed around user auth events; API keys don't have an email, but the shape (who/why) still fits well enough that a new near-duplicate method wasn't justified.

### Lessons learned

Every middleware bug in this entry was invisible from reading the code — `apply_security_middleware(app, enable_api_key=True, ...)` looks correct, the 401 `HTTPException` looks correct, the JSON response construction looks correct. All three only broke at the point a real HTTP request actually hit them. This is the same lesson as the previous entry, one layer deeper: passing code review and "the middleware is wired in" are not the same claim as "a request to this endpoint gets the response the code says it gets" — the only way to know the latter is to send the request.

---

## Flagship ML Feature — Quote Estimator, real metrics, published Result — 2026-07-25

### What was built

The AI Triage Engine's XGBoost quote estimator already existed (`services/triage/train_model.py`, `services/triage/main.py`'s `/triage/estimate-cost`) but its evaluation metrics only ever went to MLflow — nowhere a case study, dashboard, or recruiter could see them. This pass made the metrics real, traceable, and published:

- **`services/triage/feature_encoding.py`** (new): single source of truth for `FEATURE_COLS`, `CATEGORY_MAP`, `ZONE_MAP`. Before this, `train_model.py` and `main.py`'s `_build_features()` each hardcoded their own copy of the same maps — harmless only by coincidence, since a model's category/zone encoding at training time must exactly match inference-time encoding or predictions are silently wrong (the model never learns "3 means electrical", it just learns column-value-3 correlates with certain costs). The ETL Gold layer (`etl/transformers/gold.py`) encodes the same columns independently by sorting whatever categories appear in a given batch — that encoding is only self-consistent within one run, and is *not* used for this model; `encode_features()` maps through the fixed dict instead.
- **`train_model.py`**: `load_training_data()` now falls back to running the real synthetic-data generator (`etl/scripts/generate_seed_data.py`) through the actual Bronze→Silver→Gold ETL pipeline when no database is reachable or no completed jobs exist yet — reused, not duplicated. Added a synthetic `install_date` (the generator only produces job records, not an equipment registry) so `equipment_age_years` carries real variance instead of silently being an all-zero feature. Writes `services/triage/model/metrics.json` after every run — the one artifact in `model/` that *is* meant to be committed (`.gitignore` excludes `*.pkl`; the trained binary is a build artifact, the metrics are the published claim).
- **`GET /triage/model-metrics`** (new, `main.py`): read-only, serves `metrics.json` — never trains or recomputes. Behind the same API-key gate as every other triage endpoint.
- **Frontend logic layer** — deliberately zero markup, since v0.dev owns the UI layer separately: `frontend/src/lib/api/triage.ts` (typed fetch client), `frontend/src/hooks/useModelMetrics.ts` (headless state hook), `frontend/src/app/api/model-metrics/route.ts` (Next.js route handler holding the server-only `INTERNAL_API_KEY` — the triage service's API key must never reach the browser via a `NEXT_PUBLIC_*` var, so the browser calls this same-origin route, which calls triage server-side).

### Real result (synthetic data — see disclosure below)

Trained on 135 completed synthetic jobs (108 train / 27 test) via the offline ETL fallback:

| Metric | Value |
|---|---|
| MAE | R11,280.65 |
| RMSE | R17,949.38 |
| R² | 0.5121 |
| CV MAE (5-fold) | R10,393.38 |

Top feature by XGBoost gain: `service_category_encoded`, well ahead of `month`/`urgency_flag`. R² of ~0.51 is honest, not impressive — `generate_synthetic_jobs()` draws cost from a wide `np.random.uniform` range per service type with no other structure, so a large share of the variance is irreducible noise by construction. This will read very differently once real client job data lands in `gold_jobs`; the `data_source` field in `metrics.json` (`"synthetic_etl_pipeline"` vs `"postgres:gold_jobs"`) makes which regime produced a given number unambiguous, always.

### Challenges

- SHAP's `numba` dependency rejected the NumPy version pip resolved for an unpinned `numpy>=1.26.0` (`numba needs NumPy 2.4 or less`) — real, reproducible on a fresh install, not a one-off. Already non-fatal (SHAP init is in its own `try/except` in both `train_model.py` and `main.py`), but pinned `numpy<2.5` in `services/triage/requirements.txt` anyway rather than leave it to chance which numpy pip happens to resolve.
- `etl/extractors/__init__.py` eagerly imports `PDFExtractor`, which needs `pdfplumber`, even though the fallback path only needs `ExcelExtractor` — added `openpyxl`/`pdfplumber` to `services/triage/requirements.txt` (mirroring `etl/requirements.txt`) rather than restructure the ETL package's `__init__.py` for one caller.
- The `test_health.py` harness (importlib-loaded, not a normal package import) didn't put the service directory on `sys.path`, so `main.py`'s new `from feature_encoding import ...` — its first-ever sibling-module import — broke test collection even though the identical import works fine under a real `uvicorn main:app`. Fixed in the harness, not the app code, since the app code is correct for how it's actually deployed.

### Lessons learned

Same theme as both prior entries: the parts of this that were hardest to get right were never the ML — they were the seams between systems written independently (main.py vs train_model.py's duplicated encoding maps, ETL package boundaries, a test harness that didn't fully replicate a real process's import context). None of that shows up in a training log that says "R² = 0.51, done." Verification has to include *loading the artifact the way the running system actually loads it*, not just confirming the training script exits zero.

---

## CrewAI Multi-Agent Triage (`services/crew`) — 2026-07-25

### What was built

A fourth service running the same triage as three collaborating CrewAI agents rather than three
sequential function calls, **alongside** the existing endpoints rather than replacing them.

- `services/crew/` — `tools.py` (three `@tool`s wrapping `/triage/classify`,
  `/triage/estimate-cost`, `/dispatch/recommend` over HTTP with `X-API-Key`), `agents.py`,
  `tasks.py` (chained via CrewAI `context=[...]`), `crew.py`, `main.py` (FastAPI :8005).
- `benchmark.py` — runs identical inquiries down both paths, recording latency, LLM calls,
  tokens, and whether the crew's narrated cost matched the model's actual output.
- Isolated `test-crew` CI job, crew image added to `docker-build` and the Trivy scan matrix.
- `docs/crewai-integration.md`.

### Key decisions

**Separate service, not `services/triage/crew/`.** Two hard blockers made the in-place version
the wrong call. First, `services/triage/main.py` builds its app, applies middleware, connects the
DB and calls `load_model()` at *import* time — a `crew/` package importing its helpers is a
circular import, so it would have forced a `core/` refactor of a working service just to add a
feature. Second, `ci.yml`'s `test-python` job installs all services' requirements into **one**
interpreter, so CrewAI's litellm/instructor tree would have had to reconcile with triage's
`numpy<2.5` pin (required by `shap`'s numba) in CI even though the containers are isolated. The
separate service dodges both, at the cost of one network hop per tool call — which the benchmark
measures rather than hides.

**Alongside, not replacing.** Keeping the sequential path gives a baseline to benchmark against,
and means a Groq outage degrades one path instead of taking triage down. The crew is slower and
more expensive per inquiry; presenting it as a straight upgrade would have been dishonest.

**Delegation disabled.** With `allow_delegation=True` an agent that struggles can hand its task
to another — which would let the classifier produce cost estimates without ever calling the
XGBoost tool. The deterministic work has to stay deterministic.

**`def`, not `async def`, for `/crew/process`.** `crew.kickoff()` blocks; FastAPI runs plain
`def` handlers in a threadpool. Every existing triage endpoint is `async def` while doing
entirely synchronous I/O — already blocking the event loop. Worth not copying.

### Two things worth keeping

**Inter-agent sanitisation.** The existing services sanitise input once at the HTTP boundary.
That is insufficient for a crew: Task 1's *output* becomes Task 2's *prompt*, so a payload that
survives classification is injected into the next agent's context without ever crossing the
boundary again. A `task_callback` now re-runs `sanitize_prompt_input()` on every task output and
logs when it changed something. It mutates `TaskOutput.raw` **in place** — returning a cleaned
copy would leave the downstream agent reading the original, which is subtle enough to warrant its
own test.

**The determinism guard.** `/triage/estimate-cost` returns an exact XGBoost figure; an agent that
narrates it can round R11,280.65 to "about R11,000". Tools now stash their untouched responses in
thread-local storage (thread-local, not a module global, because kickoff runs in FastAPI's
threadpool and concurrent requests would read each other's results), and after kickoff the
service compares the crew's reported cost against ground truth. On disagreement the tool's value
wins, `cost_estimate_overridden` is set, and a `SecurityLogger` event fires — turning an
invisible hallucination into a counted metric.

### Challenges

**CrewAI 1.15.6 requires Python <3.14; the dev box runs 3.14.** `pip install crewai` there
silently resolves to **0.11.2** — a 2024-era API with a completely different surface. The
containers are `python:3.12-slim`, so this only bites local work. I wrote the integration against
the real 1.x API by extracting the wheel and reading `crewai/__init__.py`, `crew.py`, `task.py`
and `tools/base_tool.py` directly, rather than from memory. Local verification is genuinely
impossible; container/CI verification is the only honest check.

**The shared `security` package required sqlalchemy to emit a log line.**
`security/logging/security_logger.py` imported `create_engine` and `text` at module scope, but
every service constructs `SecurityLogger(engine=None)` and only ever logs to stdout — the
database path is unreachable without an engine. That made the shared package unusable by any
service without a database, which the crew is. Moved the import into `_persist_to_db()`;
`create_engine` turned out to be imported and never used at all. Regression-tested dispatch and
loadshedding afterwards.

### Lessons learned

The interesting failure mode with agents is not that they break — it is that they *succeed
plausibly*. A crew that returns "approximately R11,000" for a job the model priced at R11,280.65
looks entirely correct in a demo and is wrong in a way no exception surfaces. Wrapping
deterministic components in an LLM means the determinism is now a claim you have to actively
verify, not a property you still get for free. That is the whole reason the guard and the
benchmark exist rather than just the crew.

---

## Module 10 — Post-Service Follow-up Agent (Parts A, B, C, D, G) — 2026-07-26

### What was built

A pipeline that captures equipment-failure signal from customers instead of sensors:

- **`FollowUp` table** (`packages/db/prisma/schema.prisma`) + a hand-authored migration in the
  existing house style. Also `Equipment.riskScore`/`riskScoredAt` for the future model to write
  into, and `Customer.followUpConsent`/`followUpConsentAt`. **Migration written, not applied.**
- **`etl/dags/followup_trigger_dag.py`** — daily DAG selecting completed jobs past their
  threshold (3 days urgent / 7 standard), creating `follow_ups` rows and calling n8n. Added
  `httpx` to `etl/requirements.txt`, which it needed and did not have.
- **`services/sentiment`** (:8006) — scores free-text comments and tags them against a fixed,
  closed taxonomy.
- **`n8n/workflows/followup_conversation_workflow.json`** — the YES/NO conversation, explicitly
  labelled as designed-not-provisioned.
- **`docs/followup-agent.md`**, plus README rows and a roadmap cross-reference.

### Five bugs in the original spec, found by checking it against the schema

None of these would have surfaced until runtime:

1. `status = "Complete"` matches **zero rows** — `Job.status` values are lowercase
   (`open | assigned | in_progress | complete | cancelled`).
2. `Inquiry.assignedJobId` is `@unique`, i.e. 1:1. The spec's "create a new Inquiry linked to
   the original job" would violate that constraint — the original job already consumed it. The
   join path is `Job <- FollowUp -> Inquiry` via the spec's own `followUpInquiryId`, so no
   schema change to `Inquiry` was needed.
3. `Inquiry` has no string `urgency` column; it has `urgencyScore Float?`. `urgency: "high"`
   doesn't map — follow-up issues use `urgency_score = 0.8`.
4. The proposed `FollowUp` model carried no `@map`/`@@map`/`@@index`, so it would have created
   camelCase columns in a database where every other table is snake_case.
5. `Equipment` had no risk field at all, though Part E writes `risk_score` back to it.

### Key decisions

- **POPIA consent is a schema field and a SQL precondition, not documentation.** `alertSubscribed`
  already existed but is scoped to load-shedding alerts; reusing it to justify satisfaction
  surveys is the consent-creep POPIA prohibits. The new `follow_up_consent` is filtered in the
  DAG's selection query, so a customer without consent is never *selected* — no downstream bug,
  replay, or refactor can message them, because there is no code path that skips the check.
- **The sentiment service does not trust its own LLM.** Themes outside the fixed taxonomy are
  discarded rather than coerced to `other` (a hallucinated theme is not evidence of that theme),
  the score is clamped to [-1.0, 1.0], and an `analyzed: false` flag distinguishes a real neutral
  score from a fallback one — so a Groq outage can't quietly write fabricated 0.0s into the
  database as though they were measurements.
- **Reused rather than rebuilt**: `NotificationLog` for message logging, `MaintenanceSchedule` as
  the risk-flagging target. Neither needed a parallel table.
- **The n8n workflow sends `X-API-Key`**, which the three pre-existing workflows do not — those
  predate the Module 2 hardening and would 401 today. Left them alone: fixing them is a separate
  change with its own testing, and burying it inside an unrelated module would hide it.

### Lessons learned

The spec was thoughtful — it even anticipated the cold-start problem with a 100-record training
guard. It was still wrong in five places, every one of which came from writing against a
*remembered* schema rather than the actual one. `status = "Complete"` is the sharpest example: it
would have deployed cleanly, run daily, found nothing, and reported success forever. A silent
zero-row query is much worse than a crash, because nothing ever tells you.

The other recurring theme: this module's honest output is a *pipeline*, not a model. The roadmap
already refuses to train on fabricated sensor data; training a failure-recurrence model on zero
follow-ups would be the same error wearing a different hat. What's shippable today is the thing
that generates valid labels — and saying exactly that, in the README and the docs, is the part
that keeps the rest of the claims credible.

---

## Fix: every Docker healthcheck was broken — 2026-07-26

### What was found

First time the stack ran on a real Docker daemon, all four services returned
`{"status":"healthy"}` from their own endpoints while `docker compose ps` reported every one as
`unhealthy`. Cause: all seven healthchecks were `["CMD", "curl", "-f", ...]`, and neither
`python:3.12-slim` nor `node:20-alpine` ships curl.

```
$ docker compose exec -T triage sh -c "command -v curl || echo 'CURL NOT FOUND'"
CURL NOT FOUND
$ docker inspect rams-elec-triage --format '{{range .State.Health.Log}}{{.ExitCode}}{{end}}'
-1   # exec: "curl": executable file not found in $PATH
```

Fixed by probing with the interpreter already in each image — `python -c` for the six FastAPI
services, `node -e` for `web` — rather than adding an apt layer to six images for a liveness check.

### Why it mattered more than it looked

`depends_on: condition: service_healthy` can never be satisfied if the probe can't execute. So
`docker compose up -d postgres triage loadshedding chatbot dispatch` started nothing and sat there.
The workaround at the time was `--no-deps`, which skips dependency ordering entirely — i.e. the
broken probe disguised itself as a startup-ordering problem, and the workaround hid the real cause.

After the fix, exit codes are `0` and both `dispatch` and `loadshedding` report `(healthy)` —
a state that was previously unreachable.

### Lessons learned

This is the **third** instance of the same bug class in this project: an operation that fails or
does nothing while reporting success. The other two were `status = "Complete"` matching zero rows
against lowercase data, and `/loadshedding/subscribe` returning `{"status":"subscribed"}` without
checking `rowcount`. All three were invisible in code review and only appeared when something
actually ran. The pattern is now recorded at the top of `CLAUDE.md` so it gets looked for first.

Also worth noting: I introduced one of the seven broken healthchecks myself, by copying the
existing pattern when adding `services/sentiment`. A wrong convention propagates silently, which is
why the fix carries an explanatory comment above the first healthcheck rather than just working.

### Project context persisted

Added `CLAUDE.md` at the repo root — architecture, the conventions that get violated, the
silent-no-op bug class, verification commands, and current open threads. Claude Code loads it
automatically each session, so returning to this project after a long gap (or handing it to
someone else) no longer depends on reconstructing intent from the diff.

---


## Module 11 (AWS): the two things that had to happen before any deployment — 2026-07-26

Module 11 puts the sentiment service on a Lambda Function URL. A Function URL is a public
HTTPS endpoint on the open internet — the first genuinely public surface this project has had.
Two prerequisites were identified while scoping it, and both were addressed before writing a
single line of deployment code, because both stop being fixable the moment they are exercised.

### Prerequisite 1: the API key middleware fell open, not closed

`security/auth/api_key_middleware.py` read `API_KEY_HASHES` from the environment and, when it
was unset, fell back to the SHA-256 hashes of three keys hardcoded in the file:

```python
API_KEY_HASHES_RAW = os.getenv("API_KEY_HASHES", ",".join([
    _hash_key("rams-elec-frontend-2026"), ...
]))
```

On a laptop this is a convenience — `docker compose up` works with no setup. On a Function URL
it is an open endpoint, because those three strings are committed to a public repository: in
that file, in `.env.example`, in `docker-compose.yml`, in `ci.yml`, and in five service test
files. Anyone who has read the repo can authenticate.

The instinct is to delete the defaults. That breaks local development and every service test,
which is presumably why they were there. The actual problem is not the defaults — it is that
the *absence of configuration* selected the permissive branch. So the branch is now selected by
`APP_ENV` instead:

- `development` (the default): unchanged behaviour, plus a warning.
- anything else: `API_KEY_HASHES` is required, and the module raises `RuntimeError` **at import**
  without it. A service that refuses to boot is a visible failure. A service quietly accepting a
  published key is not — which is the same silent-success bug class this project keeps finding,
  just pointed at authentication.

Two details worth keeping:

**Only the literal string `development` is permissive.** `staging`, `production`, a typo like
`prodution`, and an empty string all fail closed. An unrecognised environment must never be the
open branch — that is precisely the case nobody tests.

**Supplying a committed key's hash explicitly also fails.** Hashing a public string does not make
it a secret; the hash is as computable as the key. Without this check the natural deployment
mistake — copying `.env.example` forward and setting `API_KEY_HASHES` to what was already there —
would satisfy the new requirement while changing nothing. The check exists because the fix would
otherwise have been theatre.

`tests/test_api_key_env_gate.py` covers all of it, including end-to-end through the middleware:
with `APP_ENV=production`, `rams-elec-frontend-2026` gets a 401 through both the header and the
query-parameter path. This is the first test in the repo that belongs to no single service, hence
the new root `tests/` directory — added to `pytest.ini`'s `testpaths` *and* to the `ci.yml`
invocation, which passes paths explicitly and would otherwise have ignored `testpaths` and never
run them. A test that silently never runs is the same bug class again.

### Prerequisite 2: Terraform state was committable

`.gitignore` had no `*.tfstate`, `.terraform/`, `*.tfvars`, or `*.tfplan` patterns — the repo
predates having any Terraform that gets applied. `terraform apply` writes every attribute of
every resource into `terraform.tfstate` in plaintext, including generated passwords and anything
passed through a variable. One routine `git add -A` after the first apply would have committed
them to a public repository. Fixed before the first apply rather than after, because the remedy
afterwards is key rotation and a history rewrite.

The related rule, written into `terraform/aws/README.md`: nothing secret goes into a `.tfvars`
file, a variable, or an output. Runtime secrets go to SSM Parameter Store as `SecureString`,
created out of band. A secret routed through Terraform to keep it out of the repo lands in state
in plaintext instead — which is the same exposure with more steps.

### What was actually built: the budget, and deliberately nothing else

`terraform/aws/` currently contains two `aws_budgets_budget` resources and no billable
infrastructure at all. That is the finished state of this step, not a stopping point. A budget
created after a runaway resource tells you what you already owe.

The ordering is enforced twice, because Terraform's dependency graph has no concept of a
guardrail: procedurally via `terraform apply -target=aws_budgets_budget.monthly_cost` as its own
step, and structurally by requiring every billable resource added later to carry
`depends_on = [aws_budgets_budget.monthly_cost]`.

Two budgets, not one. The `$5` monthly ceiling is blind to the *shape* of the spend — `$5` spread
evenly across a month and `$5` burned in one afternoon by a misconfigured loop trip it at exactly
the same moment, but only one of those is still recoverable. A `$1` daily tripwire catches the
second case about a day in. The monthly budget's forecast alert does similar work from the other
direction: it fires on trajectory, days before the money is gone, which is the only alert that
arrives while there is still something to do about it.

Stated plainly in the README, because it is the kind of thing a cost guardrail is assumed to do
and does not: **AWS Budgets alerts on spend, it does not cap it.** Nothing in that module will
stop a charge. `aws_budgets_budget_action` can attach a deny-all IAM policy at 100%, which is the
only mechanism that genuinely halts spending — deliberately not used, on the grounds that locking
oneself out of the account has a larger blast radius than a $5 overrun on a portfolio project.
Recorded as a trade-off rather than silently omitted.

### Note on the repository's two Terraform roots

`terraform/` is Azure, designed for ECCU524 and **never provisioned**. `terraform/aws/` is
intended to actually run. Keeping them as separate root modules is partly mechanical — one state
file cannot sensibly hold two providers — but mostly it is to keep the claim honest. The Azure
config is an architecture document written in HCL, the README says so, and adding a directory
next to it that *does* get applied is exactly the situation where that distinction quietly erodes.
Both READMEs now name the difference explicitly.

Nothing has been applied. No AWS account has been touched.

### Lessons learned

Both prerequisites share a shape with the silent no-op class already catalogued in `CLAUDE.md`,
inverted: not an operation that fails while reporting success, but a *missing* configuration that
succeeds while providing no protection. Unset `API_KEY_HASHES` authenticated everyone. Absent
gitignore patterns protected nothing. Neither would have produced an error, a failed test, or a
line in a log — and both would have been discovered from the outside.

---

## Module 11: packaging the sentiment service for Lambda — 2026-07-26

### Mangum, not a native handler

The endpoint could have been rewritten as a plain `def handler(event, context)` — less code,
no adapter dependency. It would also have silently dropped the entire `security/` middleware
stack: API key auth, rate limiting, security headers, input sanitisation, audit logging. On a
public Function URL that is the wrong trade in every direction, so the FastAPI app is wrapped
with Mangum and requests still traverse the full stack.

`test_lambda_handler.py` asserts that rather than assuming it: a synthetic Function URL event
(payload format 2.0) for `POST /sentiment/analyze` with no key returns **401**, and the health
response carries `X-Frame-Options` and a CSP. Without those tests "requests still go through
the middleware" is an intention, not a fact.

### The import order is load-bearing

`VALID_API_KEY_HASHES` resolves at *import*. SSM configuration therefore has to be in
`os.environ` before `main` is imported — not before the handler is invoked. So
`lambda_handler.py` imports `main` at the **bottom** of the file, after `_load_ssm_config()`.

Moving that import up to join the others is the natural tidy-up, and it would produce a Lambda
that raises on every single request: `APP_ENV=production` with `API_KEY_HASHES` not yet loaded.
The docstring says so in as many words, because the failure is invisible in review.

Related: the SSM loader deliberately does not catch exceptions. If the execution role is
missing `ssm:GetParametersByPath`, the function must fail on *that*, not boot and then fail
later in the API key gate with a message about configuration. Fail on the actual cause.

### Two things Windows quietly does wrong to a Linux artifact

The dev machine is Windows and Lambda is Linux, which breaks a naive `pip install -t`:

1. **Wheel platform.** Plain `pip install -t` resolves `win_amd64` wheels for anything with
   compiled extensions — `pydantic_core` above all — and the function dies at cold start with
   `ModuleNotFoundError: pydantic_core._pydantic_core`. Pinning
   `--platform manylinux2014_x86_64 --python-version 3.12 --only-binary=:all:` moves that from
   a deploy-time failure to a build-time one. Verified in the artifact:
   `pydantic_core/_pydantic_core.cpython-312-x86_64-linux-gnu.so`.

2. **Windows `.exe` launchers.** pip generates console-script shims from the *local* platform
   even under `--platform`, so the package contained `bin/fastapi.exe`, `bin/httpx.exe`, and
   friends — Windows binaries, in a Linux Lambda, that nothing can execute.

The second only surfaced because reproducibility was tested rather than assumed. The zip writer
already pinned every entry's timestamp to 1980-01-01 specifically so `source_code_hash` would be
stable, and the comment saying so was wrong: two consecutive builds of identical source produced
different hashes. The diff pointed at the `.exe` files — pip embeds something non-reproducible in
each one — and at the `*.dist-info/RECORD` files that record their hashes. Pruning all of it made
the build byte-identical across runs and dropped 0.2MB of Windows executables that could never
have run.

That matters beyond tidiness: a `source_code_hash` that changes on every build means Terraform
reports a Lambda update on every `plan`, which is exactly how people learn to stop reading plan
output.

Final artifact: 3.5MB, flat layout (`main.py`, `lambda_handler.py`, `security/` at the root,
because Lambda puts `/var/task` on `sys.path`), boto3 excluded since the runtime provides it.

### Cost controls are structural, not just alerts

The budgets from the previous entry notify; they cannot stop anything. So the ceiling is mostly
held by design decisions in the Terraform:

- `reserved_concurrent_executions = 5` — a retry loop scales to five, not to the account limit.
  Budget alerts are evaluated on a schedule and would arrive long after that spend.
- `timeout = 30s` — a hung upstream call cannot bill for minutes.
- An **explicitly created** log group with 14-day retention. A log group that Lambda creates
  implicitly on first invocation has retention "Never expire" and accrues storage forever. This
  is probably the most common way a free-tier AWS project starts costing money.
- `noncurrent_version_expiration` on the artifacts bucket, so versioning does not turn a few MB
  into unbounded growth.
- SSE-S3 rather than a customer-managed KMS key: a CMK is $1/month, 20% of the entire budget, to
  encrypt a model artifact that contains no personal data and is already private.

### Function URL auth: NONE, and why that is defensible

`authorization_type = "NONE"` means AWS performs no authentication and authorisation is entirely
the application's job. `AWS_IAM` was the alternative and was rejected: the caller is an n8n
workflow that would have to implement SigV4 signing, and the realistic outcome of that friction
is a long-lived IAM access key pasted into an n8n credential — a worse secret to hold than an API
key hash in SSM.

This is only a defensible choice *because* the API key middleware now fails closed. It did not,
until earlier the same day. The two decisions are load-bearing on each other, which is why the
reasoning sits in `lambda.tf` next to the resource rather than only here.

### Still not applied

Nothing has been provisioned. No AWS account has been touched. The Terraform is written and CI
validates it; the first `terraform apply` has not been run.

---

## The Dependency Review job was never a check — 2026-07-31

`Dependency Review` had failed on every pull request since the day it was added. It was
diagnosed early as a repository setting rather than a code problem, written into CLAUDE.md
as such, and thereafter mentioned in every CI summary as "the known pre-existing failure."
That diagnosis was correct. The conclusion drawn from it was not.

The failure took about six seconds and said:

```
Dependency review is not supported on this repository.
Please ensure that Dependency graph is enabled
```

It had never evaluated a single dependency.

### What changed

Enabling **Settings → Code security → Dependency graph** took one click. The next run failed
again — but differently:

```
Dependency review detected vulnerable packages.
lambda/followup_trigger/requirements.txt » pg8000@1.31.2
  – pg8000 SQL injection vulnerability via a specially crafted Python list input (high)
```

That is CVE-2025-61385 / GHSA-wq2g-r956-j8cc: a SQL injection affecting `pg8000 <= 1.31.4`,
first patched in 1.31.5. The pin had been added two days earlier, in the follow-up Lambda —
a function whose entire job is running SQL against the customer database.

### Assessing it honestly rather than just bumping it

The vulnerable path is reached by passing a Python **list** as a bound query parameter. Every
parameter this handler binds is a scalar: `urgent_days` and `standard_days` are module
constants, and `job_id` / `customer_id` / `equipment_id` / `days` are values read back out of
the database. No list is ever passed, so the vulnerability is not reachable in this code as
written.

It was bumped anyway. The cost is one digit, and the alternative is leaving a known
high-severity advisory in a security-coursework repository on the theory that nobody will
later add a list-valued parameter. 1.31.5 is still a `py3-none-any` wheel, so the pure-Python
constraint that made pg8000 preferable to psycopg2 for cross-platform Lambda packaging is
unchanged — checked, not assumed, because that constraint is the whole reason the driver was
chosen.

After the bump: `Dependency review did not detect any vulnerable packages with severity level
"high" or higher.` First fully green run on this repository.

### Lessons learned

**This is the fourth instance of the silent no-op, and the first that hid something real.**
The earlier three were a query matching zero rows, an UPDATE ignoring `rowcount`, and a
healthcheck binary that did not exist. All three reported success while doing nothing. This
one reported *failure* while doing nothing — which is the same defect wearing the opposite
mask, and considerably better camouflaged, because a red check looks like it is working.

**A permanently failing check is indistinguishable from a working one that found something.**
That is the actual lesson. Once a job fails every single time, its signal is gone: the only
way to tell a config error from a genuine finding is to read the log every time, which nobody
does past the second week. The job had degraded from a security control into decoration, and
the degradation was invisible precisely because it looked like vigilance.

**"Known issue" is a decision, not an observation.** Writing "pre-existing, repo setting, not
code" into CLAUDE.md was accurate and it was also the moment the job stopped being fixed. The
note explained the red X well enough that nobody needed to look again. Documenting why
something is broken is not a substitute for fixing it, and on a ten-second fix it is strictly
worse — the note cost more effort than the toggle.

**Fix it or delete it.** A check nobody can act on should not be in the pipeline. Either
outcome would have been better than the one we had; the one thing that must not happen is
learning to read past a red mark.

---

## Fix: the Azure Terraform module had never been type-checked — 2026-07-30

`terraform/*.tf` (main, variables, outputs, security) is the ECCU524 cloud-security architecture:
deliberately designed and never provisioned. Because it is never applied, it had also never been
run through any tool — no `fmt`, no `validate`, ever. PR #14 added a `terraform-aws` job scoped to
`terraform/aws/` only, explicitly excluding this root so CI would fail on changed code rather than
on whatever was already latent here. This closes that thread.

`terraform` is not installed on the dev machine, so before opening the PR I verified what could be
verified locally: an HCL parse of all four files with `python-hcl2`, an alignment checker
approximating `terraform fmt`, and a script that extracted all 151 argument and block identifiers
and checked each against the azurerm **v4.81.0** documentation (the version `~> 4.0` resolves to).
That turned a guess-and-push loop into one CI run.

### What was actually broken

Four hard `validate` errors, one deprecation, and two things `validate` cannot catch:

| Where | Problem |
|---|---|
| `main.tf` | `delegated_zone_id` — **not an azurerm argument at all**. Correct: `delegated_subnet_id` |
| `security.tf` ×2 | `log` / `metric` / `retention_policy` blocks on `azurerm_monitor_diagnostic_setting` were **removed in azurerm 4.0** |
| `security.tf` | `rate_limit_duration_in_min = 1` — no such argument; it is `rate_limit_duration`, an enum (`OneMin`) |
| `security.tf` | `setting_name = "SENTINEL"` — the enum value is case-sensitive `Sentinel` |
| `main.tf` | `enable_rbac_authorization` deprecated → `rbac_authorization_enabled` (removed in provider v5) |
| `main.tf` | `delegated_subnet_id` requires `private_dns_zone_id`; no private DNS zone existed anywhere |
| `main.tf` | `password_auth_enabled = false` while also setting `administrator_login` — mutually exclusive |

The `delegated_zone_id` line was the known suspect and it was real. The diagnostic-settings breakage
was larger: two resources, four blocks, all silently invalid since the provider went to 4.x.

### The contradiction worth dwelling on

The PostgreSQL server declared `password_auth_enabled = false` *and* an `administrator_login` fed by
a generated `random_password`, which was then stored in Key Vault. The provider refuses an
`administrator_login` unless password auth is enabled, so this could never have applied — but
`validate` does not catch it, because it is enforced in the provider's create function, not the
schema. It would only have surfaced on a `plan` against a real subscription, which is exactly what
a designed-never-provisioned module never gets.

Two coherent ways out: enable password auth, or commit to Entra ID only. I went with Entra ID only,
because `terraform/README.md` already claims "Managed Identity (not passwords) — no hardcoded
credentials" in its security-decisions table. When code and documented security posture disagree,
changing the code keeps the claim true; editing the README to match broken code weakens a real
claim to accommodate a bug. So `administrator_login`, `administrator_password`, the
`random_password`, the Key Vault secret holding it, the now-dead `db_admin_username` variable, and
the `random` provider requirement are all gone, and `authentication.tenant_id` was added (required
whenever AAD auth is on).

The removed Key Vault secret is worth a note: it could not have applied either. The vault sets
`default_action = "Deny"` with RBAC authorization and no role assignment for the Terraform
principal, so writing a secret into it would have failed on network ACL and again on authorization.
Deleting it removed a second latent apply failure rather than losing working functionality.

Retention also moved. azurerm 4.0 deleted the per-diagnostic-setting `retention_policy` block, and
the README's "90-day log retention → POPIA Section 19" row depended on it. Retention is now a
property of the Log Analytics workspace, which was already set to 90 days — so the claim still
holds, but it now holds in one place instead of three, and `main.tf` says so in a comment.

### CI

Added a `terraform-azure` job rather than widening `terraform-aws` to both roots. PR #14 is still
open, so the two changes were written against `main` independently; separate jobs at different
points in the file merge cleanly in either order, whereas editing #14's job would have forced a
merge order. The job is `fmt -check -recursive` → `init -backend=false` → `validate`, matching #14's
shape, and is wired into `security-gate`.

One deliberate asymmetry: `fmt -recursive` from `terraform/` descends into `terraform/aws/` too.
That is redundant with #14's job but leaves no `.tf` file under `terraform/` unchecked.

### Lessons learned

**"Never run" quietly means "never checked."** The whole justification for not validating this
module was that it is never applied — which is precisely why nothing ever told us it was wrong. Five
errors accumulated in a directory that is public portfolio evidence, one of which (`delegated_zone_id`)
would have failed on the first command any reviewer typed. Cost to close: one CI job.

**This is the silent no-op again, at the level of a whole directory.** The first three instances were
a query matching zero rows, an UPDATE ignoring `rowcount`, and a healthcheck binary that did not
exist. This is the fourth: a module that reported nothing because nothing ever asked it. Same shape
— no failure signal, because there was no check.

**Validated is not deployed, and the README now says so in a table.** Making this module type-check
creates a real temptation to describe it as verified infrastructure. `validate` proves the HCL
matches the provider schema offline; it proves nothing about quotas, globally-unique name
collisions, regional SKU availability, or RBAC. `terraform/README.md` now states exactly which
claims CI supports and which it does not, so the next session cannot honestly upgrade the wording.

---

---

## CI was red for a month because a dependency's default changed — 2026-11-04

### Symptom

`Rams @Elec CI` had failed on every push to `main` since 2026-10-09. One job of nine,
`Test Python (pytest + coverage)`, exiting 2 before running a single test:

```
collected 46 items / 4 errors
ERROR services/chatbot/test_health.py
ERROR services/dispatch/test_health.py
ERROR services/loadshedding/test_health.py
ERROR services/triage/test_health.py
  /opt/.../sqlalchemy/dialects/postgresql/psycopg.py:497: in import_dbapi
      import psycopg
  E   ModuleNotFoundError: No module named 'psycopg'
```

The obvious reading — "psycopg is missing from requirements" — is wrong, and acting on it would
have installed a second Postgres driver the project does not use.

### Cause

`psycopg2-binary` *was* installed, and the log confirms it: `Successfully installed
... psycopg2-binary-2.9.13 ...`. The missing module is `psycopg`, which is psycopg **v3** — a
different package.

Nothing in the repo asks for psycopg v3. SQLAlchemy did, on its own:

| SQLAlchemy | `sqlalchemy/dialects/postgresql/__init__.py` |
|---|---|
| 2.0.49 | `base.dialect = dialect = psycopg2.dialect` |
| 2.1.8  | `base.dialect = dialect = psycopg.dialect` |

Verified by reading both wheels rather than trusting the changelog. **SQLAlchemy 2.1 changed
which DBAPI the bare `postgresql://` scheme resolves to.** Every requirements file said
`sqlalchemy>=2.0.0`, so the 2026-10-09 CI run picked up 2.1 and `create_engine()` went looking
for a driver that was never installed. `create_engine` imports the DBAPI eagerly, so this lands
at module import — which is why pytest died in *collection* and took four unrelated service test
files with it.

### Why it survived a month

It is invisible locally. This machine holds SQLAlchemy 2.0.49, so `py -3.14 -m pytest` was green
the whole time — 41 passed, 8 skipped — while `main` was red. An unpinned `>=` range does not
mean "any version works"; it means "tested on whatever the resolver felt like that day", and the
laptop and the runner had quietly diverged onto different sides of a breaking change.

The other eight CI jobs stayed green throughout, so the repo looked broadly healthy. That is the
same shape as the `Dependency Review` entry above: a gate reporting something other than the
truth about the thing it is supposed to gate.

### Fix

Two halves, deliberately.

**1. Pin `sqlalchemy>=2.0.0,<2.1`** in the six requirements files that carry it. This is what
actually turns CI green, because CI supplies `DATABASE_URL` from workflow env and no code change
can reach that string.

**2. Name the driver in every hard-coded default URL** — `postgresql+psycopg2://` across nine
call sites in `services/`, `etl/`, `ml/` and `dashboard/`. This is not what fixes CI; it removes
the reliance on a silent default everywhere the repo *does* control the string, so those paths
survive the pin being lifted later.

`lambda/followup_trigger/handler.py` already did the right thing and was the model for the second
half — it pins `SQLAlchemy==2.0.36` exactly and rewrites whatever URL it reads to
`postgresql+pg8000://`, with a comment saying why. That discipline existed in one corner of the
repo and had never been applied to the services.

### What was deliberately not done

- **Not migrating to psycopg v3.** It is the forward path and it is a real migration — different
  driver, different connection handling, six services and the ETL to re-verify. Unblocking CI is
  not the moment. Recorded as an open thread instead of half-done.
- **Not making `ci.yml`'s `DATABASE_URL` explicit.** It still says bare `postgresql://` on
  purpose. That keeps CI the canary: if someone lifts the pin without migrating the driver, CI
  fails rather than only other people's laptops. Fixing the canary would have been the easiest
  way to make the symptom disappear without fixing anything.
- **Not bundling the Trivy finding.** The weekly security scan went red on 2026-11-02 with
  CRITICAL findings in the Airflow image. Unrelated cause, needs its own verification, and a base
  image bump does not belong in a dependency-pin PR.

### Lessons learned

Fifth instance of the project's signature bug class, and the first where the drifting thing was
not in the repository at all. The previous four were a wrong string, an unchecked `rowcount`, a
missing binary, and a disabled repo setting. This one was an upstream library's *default* — code
that was correct when written and became wrong while nobody edited it.

The practical rule that came out of it: a `>=` range on anything that resolves a driver, a
backend, or a transport is not a pin, it is a bet that the maintainers will not change their
default. They are allowed to, and SemVer permits it at a minor bump when the project's own
compatibility promise scopes it that way.

---

## Splitting one Next app into a public export and a private app — 2026-11-05

### The requirement

The public site is now hosted as a static export on the Manager app's Cape Town server, and
its deploy script **refuses** any build containing `/admin`, `/dashboard`, `/equipment`,
`/service-history`, `/compliance`, `/chatbot`, `/login` or `/api` — those pages run on
invented seed data. Hiding a nav link is not enough; the files must not exist in `out/`.

### Why this was not a one-line config change

`output: "export"` is **app-wide**. Running it against the app as it stood failed:

```
Error: export const dynamic = "force-static"/export const revalidate not configured
on route "/api/analytics/equipment" with "output: export"
```

17 route handlers, 7 of them POST (which cannot be exported at all), plus NextAuth and six
pages calling `auth()`. The nine GET handlers could technically take `force-static`, but they
read Prisma at request time, so freezing them at build would serve numbers frozen on build
day — a wrong answer wearing a fix's clothes.

The same probe surfaced something quieter and worse:

```
⚠ Specified "headers" will not automatically work with "output: export"
```

A **warning, not an error**. A static build would have succeeded and shipped with no CSP and
none of the eight security headers, while `next.config.ts` still listed all of them and still
read as correct. That is the project's silent-no-op class again, this time deleting a
documented ECCU510 control.

### What was chosen: pageExtensions

Three options were real:

| | Approach | Why not |
|---|---|---|
| a | A second Next app for the public site | Duplicate `package.json` and `node_modules`, second CI install, shared code behind an `externalDir` alias |
| b | A build script that renames directories and restores them | Mutates the working tree mid-build; a crash leaves the repo broken |
| **c** | **`pageExtensions`** | chosen |

Next treats a file as a route only when its name matches `page.<ext>` for an extension in
`pageExtensions`. Public routes are therefore named `page.site.tsx`, and the site build lists
only the `site.*` extensions. `admin/page.tsx`, `(portal)/**`, `login/page.tsx` and every
`api/route.ts` are then **not routes at all** — so `output: "export"` never has to reject a
route handler it cannot render. The private build lists both sets and still serves everything.

Cost: one naming convention, one config branch, and a rule that a folder must never hold both
`page.tsx` and `page.site.tsx`. No duplication, no file moves, nothing at runtime.

Verified rather than assumed, on a throwaway branch before committing to it: the probe build
produced exactly the `.site.tsx` routes and an `out/` with none of the eight forbidden paths.

### Three things the work turned up

**The custom 404 was free.** `not-found.site.tsx` exports to `out/404.html`, which is what the
server returns for unknown paths. Without one the visitor gets nginx's default — no way back,
no phone number.

**`eslint-plugin-security` fought the verifier.** Probing each forbidden path with
`existsSync` drew three `detect-non-literal-fs-filename` warnings, and CI fails on warnings.
Restructuring to a single `readdirSync` of a constant directory plus pure string comparison
removed them without a disable comment — and is the better implementation anyway, since it
handles the folder form and the `.html` form from one listing.

**`out/` was not in eslint's ignores.** Only `.next/**` was. Running the site build and then
`eslint .` reported **3,928 problems** from the minified export. Nobody had hit it because
nobody had produced an `out/` before. Added, with a comment.

### What guards it now

`npm run build:site` runs the same forbidden-path assertion the deploy does, so a laptop build
fails the way the deploy would, three minutes earlier. `ci.yml`'s `public-site-export` job runs
the build and then re-checks `out/` **independently of the script**, so weakening the script
does not quietly weaken the gate.

Nothing is deployed. The command that produces the folder is `npm run build:site` in
`frontend/`, and shipping it remains the owner's step.

---

## 2026-12-28 — The website gets its own pictures

The brief was a site that could only belong to this company, never plain, and realistic. Stock
photographs fail the first test (any electrician could have them) and flat drawings fail the last.

**Decision: model the equipment ourselves in 3D and render it.** Seventeen objects, one camera, one
light. Because each model is built from named parts, the same work also gives the scroll scenes: a
cold room, a map of Limpopo and five machines that assemble as the visitor scrolls. The page loads
pictures and moves them with CSS; there is no 3D engine in the browser and no new dependency.

| Option | Why not, or why |
|---|---|
| Stock 3D models | Licences, and they show real makes |
| WebGL in the page | Hundreds of kilobytes of script, poor on cheap phones, nothing without JavaScript |
| **Pre-rendered parts moved by CSS** | chosen: works without scripts, still under reduced motion |

### What measuring found that looking did not

The page scored zero for layout shift on every warm run. A cold run, a first visit, showed 0.08: the
opening paragraph's width was set in `ch`, which is a different length in the stand-in font, so the
text took one line more until the web font arrived. The same check then found the slideshow moving
everything under it every five seconds on phones, because captions differ in length. Both are gone.

An earlier entry in `CLAUDE.md` had put the 0.08 down to the act of taking screenshots. That
explanation fitted and was wrong. It lasted because warm runs kept agreeing with it.

---

## 2026-12-28 — The chat that was finished and never shipped

The website went live today without the chat the owner had asked for. The chat was finished four days
earlier and every check passed. It asked a server for its answers; that server had never been built,
so the public build left the chat out, and CI even checked that it was absent. Three facts, each
correct and each written down, in two sessions that did not read each other.

**Decision: answer in the visitor's browser.** The chat service already had a mode without a model:
rules, word lists and sentences from the site. That needs no server.

| Option | Why not, or why |
|---|---|
| Add the endpoint to the Manager app | The chat would stop whenever that server does. Needed only for a language model |
| A small function at the web host | Somewhere new to deploy, watch and secure, for work a browser can do |
| **Run the same rules in the browser** | chosen: nothing to run or pay for, no key, no question leaves the device |

The price is a second copy of the steps, in TypeScript. Patterns, word lists and replies stay in the
Python service and are exported as data; only the steps between them are written twice. Two copies
drift, so a test puts 344 questions to the browser's copy and wants the service's answers word for
word. A one-off run of 12,000 generated messages found no difference.

### What it turned up

- **Python and JavaScript disagree on what a letter is.** "spárking" was a word to one and two
  fragments to the other, and neither saw the danger in it. Both copies now reduce a message to plain
  keyboard letters first, which closed that hole in the service as well.
- **A pattern that works on this laptop can stop the whole chat on an older iPhone.** Look-behind
  arrived in Safari in 2023. The exporter now refuses it.
- **The first version of the new check failed a good build.** It looked for "I don't have that", and
  the bundler writes the apostrophe as `\'`. A check has to be seen to pass and to fail.

---

## 2026-12-28 — What well-known sites have, and ours did not

The owner asked for the site to be held against those of world-known companies, and for what is
missing to be built; their own example was the cookie window. Ten sites were looked through, and the
full table is in [design/site-comparison.md](design/site-comparison.md). Added: a cookie card with
two equal buttons, a services menu, a page for each of the six services, a town finder, a site
search, a page of questions, privacy, terms and accessibility pages, breadcrumbs, an open sign, and
the data search engines read.

**Decision: leave out whatever needs a fact only the company has.** Reviews, guarantees,
certificates, client names, offers and social accounts are what makes those sites look established.
Made up, they would do the opposite the first time a customer asked about one.

**Decision: a cookie card that asks for something.** The site kept nothing on anybody's device, so
there was nothing to accept. Copying the window without the reason would have been decoration, and
untrue. So there is now something worth asking: may we remember your town, and an enquiry you have
not finished?

### What checking turned up

- **The site sent the town a visitor typed to its host, while the privacy page said it did not.**
  The town travelled in the next page's address (`/inquire?town=…`), and Next fetches the pages it
  sees links to, before anybody presses them. It now travels behind a `#`, which browsers keep to
  themselves. Reading the code did not show this; listing every request the browser made did.
- **The chat said "this site doesn't say anything" to a question printed on the front page.** The
  site had grown answers the chat could not find. Both now read one list, and a test asks the chat
  every question on it.
- **"Closed now" stood beside "Power out? Phone us, any day of the week".** True, and it would have
  sent an emergency caller to somebody else. The sign now says when we open.
- **The same trap twice.** A text width in `ch` changes when the web font arrives, so lines re-wrap
  and the page jumps. This journal and `CLAUDE.md` both said so already, and the new pages did it
  again. Running text is now in `rem` everywhere.
- **A hint in the town box had 2.5 to 1 contrast**, where 4.5 is the least allowed. It looked fine
  to the eye that had chosen it.
- **The new link checker failed a good build** over an address written as `%5Bservice%5D`. As with
  the chat check above: a check has to be seen to pass and to fail.
- **Reading it all again before committing found what the tests had not.** On the evening before a
  public holiday the open sign said "Closed tomorrow", which the company never told us. A remembered
  town was kept anew on every visit, so its 30 days never ended, while the privacy page said they
  did. A button that shows "Call us" was announced as "Phone Rams @Elec on…", so somebody who speaks
  to their phone could not press it by its name. `/questions#%` broke the page. Each has a test now.

---

## 2026-12-29 — Opening a page contacts nobody else

The photographs were links to Unsplash. So Unsplash saw the internet address of everybody who opened a
page with a photograph on it, and the new privacy page had to say so.

**Decision: our own copies, made by a tool and never by hand.**

| Option | Why not, or why |
|---|---|
| Keep the links and say so in the privacy page | Honest, and still a stranger looking on for no gain to the visitor |
| An image service at the web host | Another thing to set up, for eleven pictures that do not change |
| **Copies in this repository, in six widths** | chosen: 66 files, 4.6 MB, and a screen fetches only the size it needs |

The tool (`tools/site-photos/publish.py`) matters more than the copies. A phone writes the place into
every photo, and at a job that place is a customer's address. The company's own photos will come from
phones. The tool keeps the picture and nothing else; tried with a made-up phone photo that carried a
place, the copies carried none.

The build now fails if a page would load anything from another company, or if a size of a picture is
missing. It was seen to pass, and to fail for each of three planted faults.

### What checking turned up

- **Five things did not work on phones from before 2022.** The end of the menu could not be reached, the
  search broke the page, a misspelt town got no answer, the chat said "I can't answer right now", and its
  panel opened above the top of the screen. The reasons were three: `.at()` on a piece of text, heights in
  `dvh`, and `<dialog>`. They were found by taking those away from Chrome, in scripts and in styles.
  Nobody had complained, and nobody would have: such a visitor leaves. This was an imitation. The site has
  still not been opened in Safari or on an older phone.
- **The chat could not tell a person selling a house what they need.** It knew the answer if they said
  "certificate", which is the word they were asking for. Eleven ways of asking now get it. Ten questions
  that only look alike keep the answers they had.
- **The dark band under the slideshow's words covered half of each photo**, and most of it on a tablet. It is
  now a shade that eases out, and on a tablet the words stand under the photo.
- **The first contrast check of those words said 1.2 to 1.** It was reading the colour wrongly: the browser
  gave it as `oklab()`, and the check took the three numbers for red, green and blue. A number that bad on
  text one can plainly read is a fault in the measuring.
- **One file that did not arrive turned the whole page black, phone number and all.** The chat's code is
  fetched a moment after the page opens. When it was lost, React gave up on everything, and Next's own
  error screen says "Application error" and nothing else. An optional extra had been given the power to
  take down the page it decorates, on the kind of phone connection this company's customers have. It
  went live with the chat on 28 December. Found by luck: a script of ours asked for `//privacy`, the page
  came up black, and the question "what else does that?" led to blocking one file at a time. Now an optional part that does not
  arrive is asked for again and then done without, a test refuses the old way of writing it, and
  anything else that breaks shows a page with the phone number on it.
- **`ramsatelec.co.za//services` was black too.** Two slashes are a common slip in a link. The host serves
  the page, and Next takes `//services` for another website. One line now straightens the address first.
- **The safety net itself drew a page twice.** With the new error page in place, about one load in twenty
  of the privacy page (8 of 174, on one laptop) was drawn, thrown away and drawn again. The first suspect
  was a small script added the same day, and the first count agreed: none in 56 loads without it. That
  was luck. A note planted in React, at the place where it complains, gave the real answer: React had
  reached `<main>`, had to wait for the error page's own file, and then compared `<main>` with its own
  first child. It is a known fault (react issue 37584), fixed in React 19.3, and Next 15 brings its own
  19.2. A Fragment with a key now does the waiting: none in 90 loads. At one in twenty, 56 clean loads in a
  row happen about one time in fourteen, so that first count had proved very little.
- **The site keeps working when a browser translates it**, which often breaks pages made with React, because
  the translator swaps every piece of text for elements of its own. Two things needed a mark: the slide
  counter, which would have stopped counting, and the logo, where "Rams" are sheep.

---

## 2026-12-29 — The machines that stopped putting themselves together

On 28 December every machine on the Services page put itself together as a visitor scrolled. Then that page
became one page per service, and the new one showed the same machines as still pictures. Every link worked,
every picture was there, no test failed. A person with a phone saw it within a day.

| | Site of 28 December | New version, before | After |
|---|---|---|---|
| `/services`: machines that build themselves | 5 of 5 | 0 of 5 | 5 of 5, and the bakkie drives in |
| Front page, besides the cold room and the map | 0 | 0 | 8 of 8 |
| Seconds a machine there moves: four clicks of a mouse wheel, a pause, and so on (one run each) | 0.1 to 0.2 | – | 1.3 to 1.5 |
| A service page: how far built when it opens | – | 44 to 79% | 0%, then it builds itself |

**Decision: one way to show a machine, and it cannot leave one out quietly.** `<Machine>` looks up how a
machine is put together and stops the build when nobody has said. The build counts the machines on each page.
Three that had never moved, the ice machine, the island freezer and the control panel, got their parts
photographed too.

### The bakkie drives in

It got parts as well, and for one evening it fell into place like the machines. Then came the request to take the
vehicle out of that and give it a movement of its own, and that is right: people wonder how a chiller is made, but
everybody knows what a car does. It now comes out of the haze at the edge of its patch of ground, brakes, and stands.

- **It is not a film** but five pictures and a formula: the ground, the shadow, the car behind and in front of its near
  wheels, and one sheet with the wheels at twelve angles. The finished picture takes over at the end.
- **Speed, wheels and springs come from one formula** (`drive.ts`): an even speed, even braking at 0.4 g, a nose that
  dips one degree and rocks back. A test checks that it never goes backwards and that the wheels turn exactly as
  far as the car moves. A wheel too fast to see is shown as the average of its twelve pictures, which is what a
  camera would have seen.
- **Every layer of the car was photographed with the whole car present**, the rest only hidden from the camera. So the
  light and the shadows on it are the ones in the finished picture, and nobody should see that one take over. The film
  showed that one still could: the ground had been photographed without the soft shadow of its own edge, so it was too
  light there and darkened in the last tenth of a second.
- **It does not follow the scroll.** A half-built machine is interesting, a car that stops halfway looks broken.

### What measuring turned up

- **The movement had been too fast to see, also on the live site.** It followed the scroll exactly, and one
  flick of a wheel covers the whole distance in a few pictures. It now takes at least 1.7 seconds.
- **On a service's own page the machine stood there half to three quarters built.** It is on the first screen, so the
  distance it measures itself by was already behind it. It now builds itself when the page opens.
- **The large chiller on the front page waited for pictures nobody had asked for.** A browser does not fetch a
  lazy picture that is still outside the edge of its panel, and a part on its way is exactly that.
- **Two finished pictures no longer fitted their parts**, by 3 and 4%. The ground had been changed between the
  two, and the machine would have jumped at the end. Seen by laying one beside the other. A test now compares
  their shapes.
- **A part nobody can see yet could lie over the phone button.** On a phone, the chiller's fans wait above the
  machine, invisible, exactly where "Phone" stands, and on a slow line that could last for seconds. Found by
  holding every machine at each stage and pressing everything on the page. Parts no longer catch a tap.
- **An iPhone below iOS 17 fetched 433 KB of parts it never shows.** It does not know `@media (scripting)`, so it
  shows finished pictures, but the script asked for the parts all the same. Now none.
- **On paper most machines would have been missing**, with 102 loose parts instead. The movement is now for
  screens only.
- **The first version of the width check looked at nothing** and reported that all was well: the shell had
  rewritten the addresses. It now refuses to run on a page without content.

### The quote form that could be sent too early

On a busy laptop one check of the quote form failed: it had pressed "Send" before the page's script was there.
Repeated, it passed eight times out of eight, and "the laptop was slow" would have been a true explanation. But a
customer's phone is slow too. So the scripts were held back and the form filled in with made-up details:

- Sent before the script was there, the browser sent the form by itself: name, phone number and message in the
  address of the page, to the host, against what the privacy page says. The form came back empty and said nothing.
- When the script came late, everything typed until then was wiped.

It had been so since the form was first written. Now the button is off until the form can really send, what was typed
early is kept, and if the script never comes a line says to phone and that nothing was sent. The fields have no names
any more, so whatever a browser does with this form, nothing can get into the address.

Two mistakes on the way, both found by trying the thing on what it was made for:

- The first version of the build's check let the faulty page through: the word it looked for is also in the names of
  the button's styles.
- The first version of the repair broke a promise on the privacy page. When somebody comes back to the form, the
  browser itself puts some of the text back. The repair took that for typing and kept a ten-day-old enquiry as if
  it were new, so its 30 days would have started again on every visit.

## 2026-12-30 — The form's repair goes live by itself

The new version waits on its test address until the company has read the privacy, terms and accessibility pages.
The quote form could not wait for that: on a slow line it could lose a customer's enquiry. So two versions went up:

| | Live site | Test address |
|---|---|---|
| Version | `a1ecde4`: the version of 28 December with two repairs, for the black screen and now for the form | `b80b6bb`: everything |
| New against the day before | the form's script, the styles, one line of text; 142 of 155 files are the same byte for byte | machines that build themselves, the bakkie, the form |
| Tried online, one run each | the form with its script held back, and late; the front page without each of its 12 script files; the chat | the form with its script late; the chat; every machine at phone size; five pages, which talk to one server, our own |

Found on the evening of 29 December, repaired and tested that night, live on 30 December at 18:19, after the yes.

- **"Success!" is not "online".** Every file was compared with the build (DSO-4). Half a minute after Cloudflare's
  dashboard had said so, 45 of the new version's 371 files were not there and 6 were still yesterday's. After
  three quarters of a minute 8 were missing, after one minute none. Whoever opens the site in that minute can
  miss a picture. It does no lasting harm: a "not found" is not kept by the browser (`no-store`), and a script file
  that is missing no longer takes the page with it.
- **Three machines on the front page seemed to stand still on a phone.** They stand in a row that is swiped sideways,
  and one that is still beside the screen waits. The script that measures it had only looked up and down. With a
  finger swiping that row, all five move for 1.2 to 1.9 seconds, online and on the laptop alike.

### The same evening: what the checks online brought up

Three faults, all repaired in the new version. The live site had the second one as well.

- **The cookie card covered what moves.** On a phone it came at once, over the opening house and over the first
  machine on the service pages. Every film before that had been made with the question answered beforehand, so
  nobody saw it. The question now waits four seconds. A first visit has to be filmed as a first visit.
- **On a slow line the first words typed into the quote form disappeared.** One check of many got back "n| freezer
  hums." and the next runs were fine, which is no reason to let it go. Each of the 17 script files the page fetches
  was then held back in turn while somebody typed: in 5 of 17 cases letters were missing. The first explanation, that
  React writes an old value back into a field, was true and not the cause. React's own list of open work showed that
  it was *waiting*, and for a style file: the chat's, 1.9 kB, which came with the chat and so after the page. Until
  that is there React draws nothing, and puts every field back to what it last drew. The styles now come with the
  page. The build fails when a style file comes after it; run on three older builds, the check stops each of them.

  Measured (ALL-5) on this laptop on 30 December, somebody typing 52 letters from the moment the form's button is on:

  | Line, as Chrome's own tools imitate it | Live version `a1ecde4` | With the repair |
  |---|---|---|
  | 3G, 2 rounds | 19 and 18 letters gone, for up to 2.3 seconds | none |
  | Slow 4G, 3 rounds | 4, 4 and 1 gone, for up to 0.5 seconds | none |
  | One of 17 script files late, one round each | letters gone in 5 (on the new version before the repair: same cause) | none in 17 |

- **The last words were not kept when somebody left at once.** An unfinished enquiry is written to the device half a
  second after the last letter, so typing without a pause and then leaving lost that whole stretch, although the
  visitor had pressed Accept. It is now also written at the moment the page is left.

Moving the styles changed nothing that can be seen: all 15 pages were photographed in both versions, at 390 and at
1366 pixels, and compared point by point. Only photographs differ, in 30 and in 15 points.

After the yes both went up the same evening: `8c3e5d0`, the live version with nothing but the repair for the typing,
at 20:28, and `d08e344`, everything, to the test address at 20:29. Tried on the two sites themselves:

| | Live site | Test address |
|---|---|---|
| Files compared with the build, after a minute (DSO-4) | 153, none missing; in 5 pages Cloudflare hides the email address | 371, all the same byte for byte |
| 52 letters typed on the two slow lines (ALL-5) | none gone in 5 rounds | none gone in 4 rounds |
| The form with its script held back, and late | nothing sent, nothing lost | the same |
| A first visit on a phone, filmed | | the house has opened and the bakkie stands before the cookie card comes |

## 2026-12-30 — A check turned red by itself

The container scan passed on the evening of 29 December and failed the next day on the same Airflow image. Nothing of
ours had changed: the public lists had. It said "1 CRITICAL" and not which.

- **It names what it finds now**, and the version that repairs it, so nobody has to download a report to learn it.
- **It was `pyarrow` 25.0.1** (CVE-2026-111497: a crafted Brotli stream writes out of bounds). Its entry was extended to
  `pyarrow` three hours after the last green scan. `etl/requirements.txt` asked for 16 or newer, and 25.0.1, which the Airflow
  image brings itself, satisfied that, so pip never fetched a repaired one. The lower bound is 26.0.1 now.
- **The same hole is in Node.js, and there the scan is blind.** The web image said 0 while it ran Node 20: that line
  ended on 30 April 2026, so it never got the repair, and the scan does not see Node, which is a bare program in that
  image and no package. The image and four check runs are on Node 24 now, maintained until April 2028.
- None of this is on the public site, which is files only: no container, no Node, no Python.

## 2026-12-30 — The new version is live, and what a test address cannot show

After the yes, the package that stood on the test address went to the live site at 22:13: commit `d08e344`, the same
372 files, not built again. Pull request 24 was merged at 22:10, with 18 to 21 and 23 inside it. Tried on ramsatelec.co.za itself:

| | |
|---|---|
| Files compared with the package (DSO-4) | 371: 7 were missing after 15 seconds, none after 40. 355 are the same byte for byte, 16 pages were changed on the way (below) |
| Pages that React had to draw twice | none in 60 visits: all 15 pages, as a new visitor and as a returning one |
| 52 letters typed into the quote form on two slow lines (ALL-5) | none gone in 9 rounds |
| The form with its script held back, late, after a reload and after going back | nothing sent, nothing lost |
| Chat, cookie card, menus, search, town finder | 119 of 132 checks pass. 12 of the others are Cloudflare's visitor counter, which our CSP blocks, and one is the test's own clock |
| Servers contacted by a page | one, on all 15 |

The form once took 37.8 seconds to wake on a slow line, right after the upload; in ten more rounds it took 3 to 4.

**The 16 changed pages were worth a look.** Cloudflare hides email addresses in the pages of a domain it looks after, and
adds a script that brings them back. A test address is not such a domain, so nothing of this showed there. The script
stands after the bar at the top, and it blocks, although Cloudflare's own page says that it is put in with `defer`:

| The script | Headline on the screen, phone, slow 4G |
|---|---|
| comes normally | after 0.9 to 2.8 seconds, no different from the test address |
| is held back for 12 seconds | after 13.2 seconds; until then the bar and an empty page |
| never comes | after 1.9 seconds |

So one late file of somebody else could keep a whole page away. The hiding protected nothing: the address stands in plain text in the page's own scripts. `build:site` now puts Cloudflare's own
comments around every email address, `<!--email_off-->`, which tell it to leave that one alone, and fails if one is
left outside them. That check found the address in the terms, which is text and not a link. The first try also put the
comments at the start of 12 of the page's own scripts, where `<!--` switches the line off; comparing the two builds
file by file showed it before anything went online. Scripts are now left as they are.

Tried on this laptop behind an imitation of what Cloudflare does (ALL-5): with its script held back for 12 seconds the headline
came after 14.5 seconds before, and after 3.4 now. All 111 behaviour checks pass, and React draws no page twice in 60 visits.
