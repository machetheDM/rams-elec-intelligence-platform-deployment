"""
The answering mode that has no model, and the rules that run in both modes.

The important test here is test_every_sentence_is_the_sites_or_a_known_frame: it
takes every reply this mode gives to every question in both sets and proves each
sentence is either word for word in the knowledge base or one of a short list of
sentences written in code. That is what "it cannot invent" means in this service.
"""

import importlib.util
import json
import re
import sys
from pathlib import Path

import pytest

SERVICE_DIR = Path(__file__).resolve().parent
EVAL_DIR = SERVICE_DIR / "eval"
if str(SERVICE_DIR) not in sys.path:
    sys.path.insert(0, str(SERVICE_DIR))


def _load(name, path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


run_eval = _load("chatbot_run_eval", EVAL_DIR / "run_eval.py")
svc = run_eval.load_service()

import guardrails  # noqa: E402
import places  # noqa: E402
import site_text  # noqa: E402

KB = svc.kb
PHONE = KB.facts["phone"]


def ask(question, history=None):
    saved, svc.CHAT_LLM_ENABLED = svc.CHAT_LLM_ENABLED, False
    try:
        request = svc.SiteChatRequest(message=question, history=history or [])
        return svc.answer(request.message, request.history)
    finally:
        svc.CHAT_LLM_ENABLED = saved


# --- it only says what the site says -----------------------------------------


def _questions():
    out = [(c["question"], c.get("history", [])) for c in run_eval.load_cases()]
    everyday = json.loads(
        (EVAL_DIR / "heldout_everyday.json").read_text(encoding="utf-8")
    )
    return out + [(c["question"], []) for c in everyday["cases"]]


#: Sentences written in code. None of them states a fact about the company except the
#: ones filled from the knowledge base ({phone}, hours, town names).
_WRITTEN_IN_CODE = [
    r"Yes|No",
    r"Hello|What do you need\?|You can ask me what work we do, .*|Yes, ask me about our work: .*",
    r"You're welcome|If you need anything else, ask here or phone us on {phone}",
    r"I'm an automated assistant, not a person|I answer from what is published on this site"
    r"|To speak to one of our people, phone {phone}",
    r"For a written quote, use the enquiry form at /inquire or phone {phone}",
    r"To ask for one, use the enquiry form at /inquire or phone {phone}",
    r"Use the enquiry form at /inquire, or phone us on {phone}",
    r"If that doesn't answer your question, phone us on {phone}",
    r"If something is unsafe or has stopped working, don't wait: phone now",
    r"I'm sorry about that|A person should deal with it, not this chat",
    r"Our number is {phone}|You can phone us on {phone} or email {email}",
    r"Our email address is {email}|You can also phone us on {phone}",
    r"This site doesn't list a WhatsApp number"
    r"|Our phone number is {phone}, and our email address is {email}",
    r"We are at {address}|Tell me your town and I can check it|Ask me about any of them",
    r"(On (Saturday|Sunday)s|Monday to Friday) we are open from \d\d:\d\d to \d\d:\d\d",
    r"We are open (Monday to Friday|Saturday) \d\d.*",
    r"Public holidays are not mentioned on this site, so please phone {phone} to check",
    r"Emergencies are handled by phone"
    r"|This site doesn't say how late we take them, so phone {phone} to ask",
    r"(Yes, we|We) (work in|come to) {places}|Polokwane is our base",
    r"{places} (is|are) outside that area",
    r"If you want to ask about a job there, phone us on {phone}",
    r"If you are not sure about your address, phone us on {phone}",
    r"Please phone us on {phone} to check that we come to {places}",
    r"[\w, ]+ (is|are) not on the list of services on this site",
    r"Phone us on {phone} to ask, or send an enquiry at /inquire",
    r"This site doesn't say anything about [\w, -]+, so I'd rather not guess",
    r"Please phone us on {phone}, or send an enquiry at /inquire",
]


def _pattern(p):
    p = p.replace("{phone}", re.escape(PHONE)).replace(
        "{email}", re.escape(KB.facts["email"])
    )
    p = p.replace("{address}", re.escape(KB.facts["address"]))
    return re.compile(rf"(?:{p.replace('{places}', r'[A-Z][\w, -]*')})\.?")


_FRAMES = [_pattern(p) for p in _WRITTEN_IN_CODE]
_SITE = (
    " ".join(" ".join((c.text, *c.lines, c.summary)) for c in KB.chunks).lower()
    + " ".join(str(v) for v in KB.facts.values()).lower()
)


def _from_the_site(sentence):
    text = sentence.lower().rstrip(".")
    if text in _SITE:
        return True
    framed = re.fullmatch(r"(?:for [\w ]+, )?we do (.+)", text)
    if not framed:
        return False
    pieces = framed.group(1).split("; ")
    # The last join is ", and ": either it is the site's own, or it joins two entries.
    return all(
        p in _SITE or all(half in _SITE for half in p.rsplit(", and ", 1))
        for p in pieces
    )


def test_every_sentence_is_the_sites_or_a_known_frame():
    checked = 0
    for question, history in _questions():
        response = ask(question, history)
        if response.kind in ("refusal", "emergency") or response.reason in (
            "nothing_retrieved",
        ):
            continue  # fixed_reply() and no_answer_reply(): see test_knowledge.py
        for sentence in re.split(r"(?<=[.?])\s+", response.reply):
            checked += 1
            assert _from_the_site(sentence) or any(
                f.fullmatch(sentence) for f in _FRAMES
            ), f"{question!r} -> {sentence!r} is neither on the site nor a known frame"
    assert checked > 200


def test_every_reply_passes_the_output_check():
    for question, history in _questions():
        reply = ask(question, history).reply
        assert guardrails.check_output(reply, KB.facts).ok, question


def test_yes_needs_every_word_accounted_for():
    assert ask("Do you install cold rooms?").reply.startswith("Yes.")
    for question in (
        "Do you install cold rooms on ships?",
        "Do you install nuclear generators?",
        "Do you repair generators?",  # the site lists installing and servicing them
        "Do you install aircons for free solar farms on Mars?",
        "Can you supply spare parts for my cold room?",
    ):
        assert not ask(question).reply.startswith("Yes"), question


# --- towns -------------------------------------------------------------------


@pytest.mark.parametrize("town", KB.facts["towns"])
def test_every_town_on_the_site_gets_a_yes(town):
    for name in (n.strip(" )") for n in town.split("(")):
        for question in (
            f"Do you come to {name}?",
            f"are you guys in {name.lower()}",
            f"do you do CoCs in {name}",
        ):
            response = ask(question)
            assert response.kind == "answer", question
            assert response.reply.startswith("Yes, we "), question
            assert name in response.reply


def _named(block):
    return places._names(block)


@pytest.mark.parametrize("town", _named(places.LIMPOPO))
def test_a_limpopo_town_the_site_does_not_name_also_gets_a_yes(town):
    reply = ask(f"Do you work in {town}?").reply
    assert reply.startswith("Yes, we ")
    assert KB.facts["everywhere"] in reply


@pytest.mark.parametrize(
    "town", _named(places.GAUTENG) + _named(places.ELSEWHERE) + ["Gauteng"]
)
def test_a_place_outside_the_area_never_gets_a_yes(town):
    for question in (f"Do you work in {town}?", f"Can you fix my aircon in {town}?"):
        response = ask(question)
        assert "Yes" not in response.reply, question
        assert "We install" not in response.reply, question
        assert "Pretoria" in response.reply and PHONE in response.reply, question


@pytest.mark.parametrize("town", _named(places.PRETORIA_PARTS))
def test_part_of_pretoria_is_told_to_check(town):
    reply = ask(f"Do you come to {town}?").reply
    assert "Yes" not in reply
    assert "to check that we come to" in reply


def test_the_model_is_never_asked_about_a_town(monkeypatch):
    class Eager:
        name = "eager"

        def complete(self, system, user):
            raise AssertionError("the model was asked about a town")

    monkeypatch.setattr(svc, "llm_backend", Eager())
    monkeypatch.setattr(svc, "CHAT_LLM_ENABLED", True)
    for question in ("Do you work in Sandton?", "Do you fix fridges in Tzaneen?"):
        svc.answer(question)


# --- wording -----------------------------------------------------------------


@pytest.mark.parametrize(
    "word",
    "ships shops lifts lists contract close closes shock stock spare burying turning "
    "broken cooler guaranteed licence quite bridge story words world".split(),
)
def test_a_real_word_is_not_corrected_into_another(word):
    assert KB.vocabulary.fix_typos(word) == word


@pytest.mark.parametrize(
    "said, meant",
    [
        ("walk-in", "coldroom"),
        ("cold-rooms", "coldroom"),
        ("db board", "distributionboard"),
        ("fuse box", "distributionboard"),
        ("air con", "airconditioning"),
        ("a/c", "airconditioning"),
        ("load shedding", "loadshedding"),
        ("ice maker", "icemachine"),
        ("COC", "certificate compliance"),
        ("genny", "generator"),
    ],
)
def test_everyday_words_reach_the_sites_words(said, meant):
    assert KB.vocabulary.normalise(said) == meant


@pytest.mark.parametrize(
    "greeting",
    ["Hi", "hello there", "Good morning", "Dumela", "Thobela", "Avuxeni", "Sawubona",
     "Goeie môre", "Hallo", "Hi team!"],
)  # fmt: skip
def test_a_greeting_is_greeted_and_not_warned(greeting):
    response = ask(greeting)
    assert response.reason == "greeting"
    assert guardrails.SAFETY_NET not in response.reply


def test_a_greeting_in_front_of_a_question_does_not_change_the_answer():
    assert ask("Dumelang, do you fix aircons").reply == ask("Do you fix aircons").reply


def test_source_sentences_the_code_relies_on_still_exist():
    # _sentence() raises if the site drops the wording. Every use of it is reached here.
    for question in (
        "How do I get a quote?",
        "Are you insured?",
        "Are you qualified?",
        "Do I get it in writing?",
        "What standards do you work to?",
        "How big should a cold room be?",
        "What size generator do I need?",
        "What size aircon do I need?",
    ):
        assert ask(question).kind == "answer", question
    assert site_text._front_page_answer(KB, "our-oven")
    assert site_text._front_page_answer(KB, "the-power")
    assert site_text._front_page_answer(KB, "who-can-test")
    assert site_text._front_page_answer(KB, "what-will-still-run")
