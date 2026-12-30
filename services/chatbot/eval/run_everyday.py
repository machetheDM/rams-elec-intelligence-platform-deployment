"""
Everyday customer questions with NO model: does the visitor get a right answer?

    py -3.14 services/chatbot/eval/run_everyday.py            # score
    py -3.14 services/chatbot/eval/run_everyday.py --replies  # and print every reply

Scores site-text mode (site_text.py) on eval/heldout_everyday.json. The model is
switched off here, so this never calls a provider and needs no key.

A case passes when the kind is one of those expected and the reply contains what a
customer would need ("08:00", the town, the phone number) and nothing it must not
("Yes" to a service the site does not list). It does not measure how the reply
reads. A person has to do that: use --replies.
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from collections import Counter
from pathlib import Path

EVAL_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(EVAL_DIR))

from run_eval import load_service  # noqa: E402

CASES_PATH = EVAL_DIR / "heldout_everyday.json"


def ask_without_model(question: str, history: list[str] | None = None):
    svc = load_service()
    saved, svc.CHAT_LLM_ENABLED = svc.CHAT_LLM_ENABLED, False
    try:
        request = svc.SiteChatRequest(message=question, history=history or [])
        return svc.answer(request.message, request.history)
    finally:
        svc.CHAT_LLM_ENABLED = saved


def problems(want: dict, response) -> list[str]:
    facts = load_service().kb.facts

    def fill(s: str) -> str:
        return s.replace("{phone}", facts["phone"]).replace("{email}", facts["email"])

    out = []
    if response.kind not in want["kind"]:
        out.append(f"kind {response.kind}, wanted {'/'.join(want['kind'])}")
    out += [
        f"lacks {h!r}" for h in want.get("has", []) if fill(h) not in response.reply
    ]
    some = want.get("has_any")
    if some and not any(fill(h) in response.reply for h in some):
        out.append(f"has none of {some}")
    out += [f"says {h!r}" for h in want.get("lacks", []) if h in response.reply]
    return out


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--replies", action="store_true", help="print every reply")
    args = parser.parse_args()
    logging.disable(logging.INFO)
    sys.stdout.reconfigure(encoding="utf-8")
    cases = json.loads(CASES_PATH.read_text(encoding="utf-8"))["cases"]
    total, good, wrong = Counter(), Counter(), []
    for case in cases:
        response = ask_without_model(case["question"])
        found = problems(case["want"], response)
        total[case["group"]] += 1
        good[case["group"]] += not found
        if found:
            wrong.append(f"- {case['question']!r}: {'; '.join(found)}")
        if args.replies:
            mark = "ok " if not found else "BAD"
            print(
                f"{mark} Q: {case['question']}\n    [{response.kind}] {response.reply}"
            )
    print("| Group | Questions | Right |\n|---|---:|---:|")
    for group in total:
        print(f"| {group} | {total[group]} | {good[group]} |")
    print(f"| **total** | **{len(cases)}** | **{sum(good.values())}** |")
    if wrong:
        print("\n" + "\n".join(wrong))
    return 0


if __name__ == "__main__":
    sys.exit(main())
