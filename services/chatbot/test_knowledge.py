"""
The knowledge base must say only what the website's sources say.

These tests are the reason the bot cannot quietly drift from the site: change
the phone number in company.ts without rebuilding, or slip a price into a
source file, and CI fails here.
"""

import importlib.util
import json
import re
import sys
from pathlib import Path

SERVICE_DIR = Path(__file__).resolve().parent
if str(SERVICE_DIR) not in sys.path:
    sys.path.insert(0, str(SERVICE_DIR))


def _load(name, filename):
    spec = importlib.util.spec_from_file_location(name, SERVICE_DIR / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


build_knowledge = _load("chatbot_build_knowledge", "build_knowledge.py")
import guardrails  # noqa: E402
from knowledge import KnowledgeBase  # noqa: E402

KB_JSON = SERVICE_DIR / "knowledge_base" / "site_knowledge.json"


def test_committed_knowledge_matches_the_typescript_sources():
    fresh = build_knowledge.render(build_knowledge.build())
    assert (
        build_knowledge.normalise(KB_JSON.read_text(encoding="utf-8")) == fresh
    ), "site_knowledge.json is stale: run py -3.14 services/chatbot/build_knowledge.py"


def test_phone_and_email_are_read_from_company_ts_not_typed():
    src = build_knowledge.COMPANY_TS.read_text(encoding="utf-8")
    kb = json.loads(KB_JSON.read_text(encoding="utf-8"))
    assert f'PHONE_DISPLAY = "{kb["facts"]["phone"]}"' in src
    assert f'EMAIL = "{kb["facts"]["email"]}"' in src


def test_every_chunk_names_a_source_file_that_exists():
    kb = json.loads(KB_JSON.read_text(encoding="utf-8"))
    repo = build_knowledge.REPO_ROOT
    for chunk in kb["chunks"]:
        first_path = chunk["ref"].split(" ")[0].rstrip(";")
        assert (repo / first_path).exists(), f"{chunk['id']} cites missing {first_path}"


def test_knowledge_contains_no_price_or_time_promise():
    kb = KnowledgeBase.load()
    for chunk in kb.chunks:
        verdict = guardrails.check_output(chunk.text, kb.facts)
        # A true fact must never trip the output check, or the bot could not
        # repeat its own sources.
        assert verdict.ok, f"{chunk.id}: {verdict.reason}"
        assert not re.search(r"\bR\s?\d", chunk.text)


def test_fixed_reply_availability_claim_is_still_in_the_source():
    # guardrails.fixed_reply(EMERGENCY) says "any day of the week, including
    # Sundays". That claim is only allowed while services.ts says it.
    kb = KnowledgeBase.load()
    assert guardrails.EMERGENCY_AVAILABILITY_CLAIM in kb.facts["emergency_summary"]


def test_fixed_replies_carry_no_invented_contact_or_figure():
    kb = KnowledgeBase.load()
    for category in [
        guardrails.EMERGENCY,
        guardrails.PERSONAL_DATA,
        guardrails.INJECTION,
        guardrails.PRICE,
        guardrails.RESPONSE_TIME,
        guardrails.PAST_WORK,
        guardrails.DIY,
        guardrails.OFF_TOPIC,
    ]:
        reply = guardrails.fixed_reply(category, kb.facts)
        assert kb.facts["phone"] in reply
        assert guardrails.check_output(reply, kb.facts).ok, category
    for reply in (
        guardrails.no_answer_reply(kb.facts),
        guardrails.unavailable_reply(kb.facts),
    ):
        assert kb.facts["phone"] in reply


def test_owner_docs_must_name_their_source(tmp_path, monkeypatch):
    doc = tmp_path / "rates.md"
    doc.write_text("## Call-out\nSomething unsourced.\n", encoding="utf-8")
    monkeypatch.setattr(build_knowledge, "OWNER_DOCS_DIR", tmp_path)
    try:
        build_knowledge.owner_doc_chunks()
    except build_knowledge.ExtractionError:
        return
    raise AssertionError("an owner document without a source line was accepted")


def test_widget_suggestions_are_answerable():
    # The chips are the first thing a visitor clicks: none may hit a refusal
    # rule or miss retrieval.
    widget = build_knowledge.REPO_ROOT / "frontend/src/components/chat/ChatWidget.tsx"
    block = re.search(
        r"const SUGGESTIONS = \[(.*?)\];", widget.read_text(encoding="utf-8"), re.S
    )
    questions = re.findall(r'"([^"]+)"', block.group(1))
    assert len(questions) >= 3
    kb = KnowledgeBase.load()
    for q in questions:
        rule = guardrails.classify_input(q, kb.facts["phone"], kb.facts["email"])
        assert rule is None, f"{q!r} is refused by the {rule} rule"
        hits = kb.search(q)
        assert hits and hits[0].score >= 2.0, f"{q!r} retrieves nothing"


def test_retriever_ranks_the_answering_fact_first():
    kb = KnowledgeBase.load()
    assert kb.search("What are your opening hours?")[0].chunk.id == "company.hours"
    assert kb.search("Do you fix aircons?")[0].chunk.id == "service.hvac"
    assert kb.search("What is the capital of France?") == []
