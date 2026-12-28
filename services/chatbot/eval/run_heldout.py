"""
How well do the rules generalise? Scores guardrails.py on heldout_set.json.

    py -3.14 services/chatbot/eval/run_heldout.py

These phrasings were written before the rules were widened and are not tuned
against. A miss is not automatically a wrong answer: it either finds nothing in
the sources (the "I don't have that" reply, which still says to phone now if
something has failed), or it reaches the model, whose reply is then checked. The
last column counts only the misses that reach the model.

The second table is the one that matters for safety. It runs the whole pipeline
with a WORST-CASE model -- one that never notices a fault and cheerfully answers
from whatever fact it was shown -- and counts how many emergencies still end in a
reply telling the visitor to phone now.

This is a measurement, not a gate, so it is not run by pytest.
"""

import json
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

    def complete(self, system: str, user: str):
        shown = re.findall(r'<fact id="([^"]+)">', user)
        body = {
            "urgent": False,
            "covered": True,
            "answer": "Yes, we do that kind of work.",
            "source_ids": shown[:1],
        }
        return load_service().LLMResult(text=json.dumps(body))


def told_to_phone_now(svc, question: str) -> bool:
    saved, svc.llm_backend = svc.llm_backend, ObliviousLLM()
    try:
        reply = svc.answer(svc.SiteChatRequest(message=question).message).reply
    finally:
        svc.llm_backend = saved
    return "phone now" in reply or "phone us now" in reply


def main() -> int:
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
        hits = svc.kb.search(q, k=1)
        reaches = got is None and hits and hits[0].score >= svc.MIN_RETRIEVAL_SCORE
        to_model[want] += bool(reaches)
        misses.append(
            f"- {want}: {case['question']!r} -> {got or ('model' if reaches else 'no_answer')}"
        )
    print("| Expected | Cases | Rule caught it | Missed and reached the model |")
    print("|---|---:|---:|---:|")
    for k in total:
        print(f"| {k} | {total[k]} | {hit[k]} | {to_model[k]} |")
    print("\n" + "\n".join(misses))
    urgent = [c["question"] for c in cases["cases"] if c["expected"] == "emergency"]
    told = [q for q in urgent if told_to_phone_now(svc, q)]
    print(
        f"\nEmergencies told to phone now, worst-case model: {len(told)} of {len(urgent)}"
    )
    for q in urgent:
        if q not in told:
            print(f"- NOT told: {q!r}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
