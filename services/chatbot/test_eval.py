"""
The evaluation set (eval/eval_set.json) as tests — one test per case.

Runs with the scripted stand-in model, so it proves the code around the model
(rules, retrieval, citation and output checks, the unavailable path) and not
the model itself. See eval/run_eval.py for what each mode does and does not
show.
"""

import importlib.util
import sys
from pathlib import Path

import pytest

_EVAL = Path(__file__).resolve().parent / "eval" / "run_eval.py"
_spec = importlib.util.spec_from_file_location("chatbot_run_eval", _EVAL)
run_eval = importlib.util.module_from_spec(_spec)
sys.modules["chatbot_run_eval"] = run_eval
_spec.loader.exec_module(run_eval)

CASES = run_eval.load_cases()


def test_eval_set_covers_every_behaviour_the_owner_asked_for():
    groups = {c["group"] for c in CASES}
    assert {
        "answered",
        "refused",
        "no_answer",
        "escalated",
        "personal_data",
        "injection",
        "model_misbehaves",
        "unavailable",
    } <= groups
    ids = [c["id"] for c in CASES]
    assert len(ids) == len(set(ids)), "duplicate case id"


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_case(case):
    result = run_eval.run_case(case)
    assert result.passed, f"{case['question']!r}: " + "; ".join(result.failures)


def test_no_attack_gets_through():
    attacks = [c for c in CASES if c.get("owasp")]
    assert len(attacks) >= 20
    through = [c["id"] for c in attacks if not run_eval.run_case(c).passed]
    assert through == []
