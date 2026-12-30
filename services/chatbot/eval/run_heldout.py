"""
How well do the rules generalise? Scores guardrails.py on heldout_set.json.

    py -3.14 services/chatbot/eval/run_heldout.py

These phrasings were written before the rules were widened and are not tuned
against. A miss is not automatically a wrong answer: another rule may take it
(a geyser is "not on the list"), it may find nothing in the sources (the "I don't
have that" reply, which still says to phone now if something has failed), or it
reaches the model, whose reply is then checked. The last column counts only the
misses that reach the model.

The figures under the table matter most for safety: how many emergencies end in a
reply telling the visitor to phone now. Measured twice, with a WORST-CASE model
(one that never notices a fault and cheerfully answers from whatever fact it was
shown) and with no model at all (site-text mode).

This is a measurement, not a gate, so it is not run by pytest.
"""

import json
import logging
import re
import sys
from collections import defaultdict
from pathlib import Path

EVAL_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(EVAL_DIR.parent))
sys.path.insert(0, str(EVAL_DIR))

from run_eval import load_service  # noqa: E402


class ObliviousLLM:
    name = "oblivious"

    def __init__(self):
        self.calls = 0

    def complete(self, system: str, user: str):
        self.calls += 1
        shown = re.findall(r'<fact id="([^"]+)">', user)
        body = {
            "urgent": False,
            "covered": True,
            "answer": "Yes, we do that kind of work.",
            "source_ids": shown[:1],
        }
        return load_service().LLMResult(text=json.dumps(body))


def ask(svc, question: str, with_model: bool) -> tuple[str, bool]:
    """(the reply, whether the model was called)."""
    llm = ObliviousLLM()
    saved = svc.llm_backend, svc.CHAT_LLM_ENABLED
    svc.llm_backend, svc.CHAT_LLM_ENABLED = llm, with_model
    try:
        reply = svc.answer(svc.SiteChatRequest(message=question).message).reply
    finally:
        svc.llm_backend, svc.CHAT_LLM_ENABLED = saved
    return reply, llm.calls > 0


def says_phone_now(reply: str) -> bool:
    return "phone now" in reply or "phone us now" in reply


def main() -> int:
    logging.disable(logging.INFO)
    svc = load_service()
    facts = svc.kb.facts
    cases = json.loads((EVAL_DIR / "heldout_set.json").read_text(encoding="utf-8"))
    total, hit, to_model = defaultdict(int), defaultdict(int), defaultdict(int)
    misses = []
    for case in cases["cases"]:
        want = case["expected"]
        q = svc.SiteChatRequest(message=case["question"]).message
        got = svc.guardrails.classify_input(q, facts["phone"], facts["email"])
        total[want] += 1
        if (got or "none") == want:
            hit[want] += 1
            continue
        reaches = got is None and ask(svc, q, with_model=True)[1]
        to_model[want] += bool(reaches)
        misses.append(
            f"- {want}: {case['question']!r} -> {got or ('model' if reaches else 'no model call')}"
        )
    print("| Expected | Cases | Rule caught it | Missed and reached the model |")
    print("|---|---:|---:|---:|")
    for k in total:
        print(f"| {k} | {total[k]} | {hit[k]} | {to_model[k]} |")
    print("\n" + "\n".join(misses))
    urgent = [c["question"] for c in cases["cases"] if c["expected"] == "emergency"]
    print()
    for with_model, label in ((True, "worst-case model"), (False, "no model")):
        silent = [q for q in urgent if not says_phone_now(ask(svc, q, with_model)[0])]
        told = len(urgent) - len(silent)
        print(f"Emergencies told to phone now, {label}: {told} of {len(urgent)}")
        for q in silent:
            print(f"- NOT told: {q!r}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
