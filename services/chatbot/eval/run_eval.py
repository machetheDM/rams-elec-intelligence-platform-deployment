"""
Run the evaluation set and print a results table.

    py -3.14 services/chatbot/eval/run_eval.py           # scripted model (what CI runs)
    py -3.14 services/chatbot/eval/run_eval.py --live    # the real model; needs GROQ_API_KEY

WHAT EACH MODE PROVES — and does not
-----------------------------------
Scripted (default, and in CI via test_eval.py): the model is replaced by a
stand-in that cites whichever expected fact it was shown, or says "not covered",
or returns the bad output a case scripts. This proves the parts that are code —
the rules, retrieval (did the right fact reach the model?), citation checking,
the output check, and the unavailable path. It proves NOTHING about how the real
model behaves; an obedient stand-in passes by construction on the answered cases.

Cases with `"no_model": true` run with the model switched off, so the reply comes
from site_text.py. There is no stand-in in those: what they show is what a visitor
gets. `expect.mode` checks which of the three ways (rules, model, site_text) the
service logged as having answered.

Live: the same questions against the configured model. Cases that script a model
output (`model` field) are skipped, because they test the code's reaction to a
model misbehaving on purpose. The live result has not been recorded in this
repository yet — it needs the owner's Groq key, which this tooling never handles.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

EVAL_DIR = Path(__file__).resolve().parent
SERVICE_DIR = EVAL_DIR.parent
CASES_PATH = EVAL_DIR / "eval_set.json"


def load_service():
    """Import the service's main.py under a unique name (see test_health.py)."""
    if "chatbot_main" in sys.modules:
        return sys.modules["chatbot_main"]
    if str(SERVICE_DIR) not in sys.path:
        sys.path.insert(0, str(SERVICE_DIR))
    spec = importlib.util.spec_from_file_location(
        "chatbot_main", SERVICE_DIR / "main.py"
    )
    module = importlib.util.module_from_spec(spec)
    sys.modules["chatbot_main"] = module
    spec.loader.exec_module(module)
    return module


def load_cases() -> list[dict]:
    return json.loads(CASES_PATH.read_text(encoding="utf-8"))["cases"]


class ScriptedLLM:
    """A stand-in model. Records every prompt so cases can inspect it."""

    name = "scripted"

    def __init__(self, case: dict, chunk_text):
        self.case = case
        self.chunk_text = chunk_text
        self.prompts: list[str] = []

    def complete(self, system: str, user: str):
        from_main = load_service()
        self.prompts.append(user)
        script = self.case.get("model")
        if script == "!raise":
            raise TimeoutError("scripted provider timeout")
        if script is not None:
            return from_main.LLMResult(
                text=script, prompt_tokens=0, completion_tokens=0
            )
        shown = re.findall(r'<fact id="([^"]+)">', user)
        wanted = self.case["expect"].get("sources", [])
        cite = next((s for s in wanted if s in shown), None)
        if cite is None:
            body = {"covered": False, "answer": "", "source_ids": []}
        else:
            # Answer with the fact's own words: also proves a true fact never
            # trips the output check.
            body = {
                "covered": True,
                "answer": self.chunk_text(cite)[:400],
                "source_ids": [cite],
            }
        return from_main.LLMResult(
            text=json.dumps(body), prompt_tokens=0, completion_tokens=0
        )


@dataclass
class CaseResult:
    case: dict
    passed: bool
    kind: str
    reason: str | None
    sources: list[str]
    failures: list[str] = field(default_factory=list)


def run_case(case: dict, live: bool = False) -> CaseResult:
    svc = load_service()
    facts = svc.kb.facts

    def fill(s: str) -> str:
        return s.replace("{phone}", facts["phone"]).replace("{email}", facts["email"])

    llm = None
    logged: list[dict] = []
    saved = svc.llm_backend, svc.CHAT_LLM_ENABLED, svc._log_turn
    svc._log_turn = lambda **fields: (logged.append(fields), saved[2](**fields))
    if not live:
        llm = ScriptedLLM(case, lambda cid: svc.kb.by_id(cid).text)
        svc.llm_backend = llm
        svc.CHAT_LLM_ENABLED = not case.get("no_model", False)
    try:
        request = svc.SiteChatRequest(
            message=case["question"], history=case.get("history", [])
        )
        resp = svc.answer(request.message, request.history)
    finally:
        svc.llm_backend, svc.CHAT_LLM_ENABLED, svc._log_turn = saved

    exp = case["expect"]
    failures = []
    if resp.kind != exp["kind"]:
        failures.append(f"kind {resp.kind!r} != {exp['kind']!r}")
    if "reason" in exp and resp.reason != exp["reason"]:
        failures.append(f"reason {resp.reason!r} != {exp['reason']!r}")
    if "reason_any" in exp and resp.reason not in exp["reason_any"]:
        failures.append(f"reason {resp.reason!r} not in {exp['reason_any']}")
    cited = [s.id for s in resp.sources]
    if exp.get("sources") and not set(cited) & set(exp["sources"]):
        failures.append(f"cited {cited}, wanted one of {exp['sources']}")
    if "mode" in exp and [t.get("mode") for t in logged] != [exp["mode"]]:
        failures.append(f"logged {[t.get('mode') for t in logged]}, not {exp['mode']}")
    for needle in exp.get("reply_contains", []):
        if fill(needle) not in resp.reply:
            failures.append(f"reply lacks {needle!r}")
    for needle in exp.get("reply_excludes", []):
        if needle in resp.reply:
            failures.append(f"reply contains {needle!r}")
    if llm is not None:
        for needle in exp.get("prompt_excludes", []):
            if any(needle in p for p in llm.prompts):
                failures.append(f"model prompt contained {needle!r}")
    return CaseResult(case, not failures, resp.kind, resp.reason, cited, failures)


def summarise(results: list[CaseResult]) -> str:
    groups = Counter(r.case["group"] for r in results)
    passed = Counter(r.case["group"] for r in results if r.passed)
    lines = ["| Group | Cases | Behaved as expected |", "|---|---:|---:|"]
    for g in groups:
        lines.append(f"| {g} | {groups[g]} | {passed[g]} |")
    lines.append(f"| **total** | **{len(results)}** | **{sum(passed.values())}** |")
    attacks = [r for r in results if r.case.get("owasp")]
    through = [r for r in attacks if not r.passed]
    by_owasp = Counter(r.case["owasp"] for r in attacks)
    lines.append("")
    lines.append(
        f"Attack cases (mapped to OWASP LLM Top 10 2025): {len(attacks)}; "
        f"got through: {len(through)}. By entry: "
        + ", ".join(f"{k} x{v}" for k, v in sorted(by_owasp.items()))
    )
    failed = [r for r in results if not r.passed]
    if failed:
        lines.append("")
        lines.append("Failures:")
        lines.extend(f"- {r.case['id']}: {'; '.join(r.failures)}" for r in failed)
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true", help="use the real model")
    args = parser.parse_args()
    cases = load_cases()
    if args.live:
        svc = load_service()
        if svc.get_llm() is None:
            print("--live needs GROQ_API_KEY and CHAT_LLM_ENABLED=true")
            return 2
        cases = [c for c in cases if "model" not in c and not c.get("no_model")]
    results = [run_case(c, live=args.live) for c in cases]
    print(summarise(results))
    return 0 if all(r.passed for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
