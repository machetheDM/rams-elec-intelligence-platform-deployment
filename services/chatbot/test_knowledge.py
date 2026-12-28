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

import pytest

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
import site_text  # noqa: E402
from knowledge import KnowledgeBase  # noqa: E402
from places import Places  # noqa: E402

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


def _collapse(text):
    # JSX wraps lines and writes {" "} for a space at a line's end.
    return " ".join(text.replace('{" "}', " ").split())


def test_every_line_the_bot_may_quote_is_in_the_file_it_names():
    # `lines` are what site_text.py quotes. Read back from the .ts/.tsx here with
    # none of the extraction code, so a parser fault cannot hide itself.
    kb = json.loads(KB_JSON.read_text(encoding="utf-8"))
    c = build_knowledge.read_constants(
        build_knowledge.COMPANY_TS, ["AREAS", "SINCE", "PHONE_DISPLAY", "EMAIL"]
    )
    for chunk in kb["chunks"]:
        if chunk["id"].startswith(("company.contact", "company.hours", "site.quote")):
            continue  # put together from values; checked by the drift test
        if chunk["id"] in ("company.address",) or chunk["id"].startswith("areas."):
            continue
        source = ""
        for path in re.findall(r"frontend/src/[\w()./-]+\.tsx?", chunk["ref"]):
            source += (build_knowledge.REPO_ROOT / path).read_text(encoding="utf-8")
        source = _collapse(source)
        source = source.replace("{AREAS}", c["AREAS"]).replace(
            "{SINCE}", str(c["SINCE"])
        )
        for line in chunk["lines"]:
            # "The door: A worn seal ..." and "You get a quote. It is ..." join a
            # title to its text; each half must be there.
            halves = (
                [line]
                if line in source
                else re.split(r"(?<=\w)[:.] ", line, maxsplit=1)
            )
            for half in halves:
                assert half in source, f"{chunk['id']}: {half!r} is not in its source"


def test_every_town_and_district_in_areas_ts_is_known():
    src = build_knowledge.AREAS_TS.read_text(encoding="utf-8")
    towns = [t for block in re.findall(r"towns: \[(.*?)\]", src, re.S)
             for t in re.findall(r'"([^"]+)"', block)]  # fmt: skip
    kb = json.loads(KB_JSON.read_text(encoding="utf-8"))
    assert len(towns) >= 40
    assert kb["facts"]["towns"] == towns
    text = " ".join(c["text"] for c in kb["chunks"])
    assert all(t in text for t in towns)


def test_front_page_questions_and_cold_room_parts_are_all_known():
    kb = json.loads(KB_JSON.read_text(encoding="utf-8"))
    ids = [c["id"] for c in kb["chunks"]]
    rows = build_knowledge.QUESTIONS_TSX.read_text(encoding="utf-8")
    assert sum(i.startswith("question.") for i in ids) == len(
        re.findall(r"^\s+question:\s*$|^\s+question: \"", rows, re.M)
    )
    parts = build_knowledge.COLD_ROOM_TSX.read_text(encoding="utf-8")
    assert sum(i.startswith("coldroom.") for i in ids) == len(
        re.findall(r"^\s+parts: \[", parts, re.M)
    )
    assert len(ids) == len(set(ids)), "duplicate chunk id"


def test_extraction_raises_instead_of_guessing(tmp_path):
    page = tmp_path / "Section.tsx"
    page.write_text(
        'const ROWS = [{ question: "A?", answer: variable, art: <Art name="x" /> }];',
        encoding="utf-8",
    )
    with pytest.raises(build_knowledge.ExtractionError):
        build_knowledge.read_string_fields(page, "ROWS", ("question", "answer"))
    page.write_text("<p>We go to {COUNT} towns.</p>", encoding="utf-8")
    with pytest.raises(build_knowledge.ExtractionError):
        build_knowledge.read_sentence(page, "We go to")
    with pytest.raises(build_knowledge.ExtractionError):
        build_knowledge.read_sentence(page, "We never said this")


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
    # The chips are the first thing a visitor clicks: none may hit a refusal rule, or
    # go unanswered when there is no model.
    folder = build_knowledge.REPO_ROOT / "frontend/src/components/chat"
    source = "\n".join(
        p.read_text(encoding="utf-8") for p in sorted(folder.glob("*.ts*"))
    )
    block = re.search(r"const SUGGESTIONS\b[^=]*= \[(.*?)\]", source, re.S)
    questions = re.findall(r'"([^"]+)"', block.group(1))
    assert len(questions) >= 3
    kb = KnowledgeBase.load()
    places = Places(kb.facts["towns"], kb.places)
    for q in questions:
        rule = guardrails.classify_input(q, kb.facts["phone"], kb.facts["email"])
        if rule == guardrails.PRICE and site_text.how_to_get_a_quote(q, kb):
            continue
        assert rule is None, f"{q!r} is refused by the {rule} rule"
        reply = site_text.known_reply(q, kb, places) or site_text.quoted_reply(
            q, [], kb
        )
        assert reply is not None and reply.kind == "answer", f"{q!r} is not answered"


def test_retriever_ranks_the_answering_fact_first():
    kb = KnowledgeBase.load()
    assert kb.search("What are your opening hours?")[0].chunk.id == "company.hours"
    assert kb.search("Do you fix aircons?")[0].chunk.id == "service.hvac"
    assert kb.search("What is the capital of France?") == []
