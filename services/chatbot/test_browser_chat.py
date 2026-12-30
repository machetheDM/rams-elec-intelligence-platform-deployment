"""
The website's copy of the chat must know, and say, what this service does.

frontend/src/content/chat.json is that copy's knowledge and eval/answers.json is what it is
tested against (frontend/tests/chat.test.ts). If either is out of date, that test proves
nothing, so CI fails here.
"""

import importlib.util
import re
import sys
from pathlib import Path

import pytest

SERVICE_DIR = Path(__file__).resolve().parent
if str(SERVICE_DIR) not in sys.path:
    sys.path.insert(0, str(SERVICE_DIR))

_spec = importlib.util.spec_from_file_location(
    "chatbot_build_browser_chat", SERVICE_DIR / "build_browser_chat.py"
)
build_browser_chat = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(build_browser_chat)

import guardrails  # noqa: E402
from knowledge import KnowledgeBase  # noqa: E402
from vocabulary import plain_letters  # noqa: E402


def test_the_websites_copy_is_current():
    assert (
        build_browser_chat.stale() == []
    ), "run py -3.14 services/chatbot/build_browser_chat.py"


def test_a_pattern_an_older_phone_cannot_read_is_refused(monkeypatch):
    # Safari could not look behind before 16.4 (2023). One such pattern and the whole
    # chat would fail to load there, with nothing said.
    kb = KnowledgeBase.load()
    for bad in (r"(?<!\d)\d{13}", r"(?P<town>\w+)", r"now\Z", r"(\w)\1", r"\w++"):
        monkeypatch.setattr(build_browser_chat, "rules", lambda bad=bad: {"x": bad})
        with pytest.raises(ValueError, match="not every browser"):
            build_browser_chat.build_chat(kb)


def test_a_ready_made_reply_with_a_price_is_refused(monkeypatch):
    kb = KnowledgeBase.load()
    monkeypatch.setitem(kb.facts, "everywhere", "Call-outs are R500.")
    with pytest.raises(ValueError, match="may not say this"):
        build_browser_chat.build_chat(kb)


@pytest.mark.parametrize(
    "typed, read",
    [
        ("goeie môre", "goeie more"),
        ("don’t", "don't"),
        ("three–phase", "three-phase"),
        ("ＤＢ board", "DB board"),
        ("spa\u200brks", "sparks"),
        ("hot 🔥", "hot  "),
    ],
)
def test_plain_letters(typed, read):
    assert plain_letters(typed) == read
    assert re.fullmatch(r"[\t\n -~]*", plain_letters(typed))


def test_an_accent_does_not_hide_an_emergency():
    text = "the DB board is spárking"
    assert not guardrails.is_emergency(text)
    assert guardrails.is_emergency(plain_letters(text))
