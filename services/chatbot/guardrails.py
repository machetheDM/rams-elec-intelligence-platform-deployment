"""
Rule-based guards around the language model — these are RULES, not AI
(PRACTICES ML-6). They exist so the behaviours the owner cares most about do
not depend on a model choosing to obey its prompt.

Two halves:

  classify_input(message)   runs BEFORE retrieval or any model call. If it
                            returns a category, the reply is a fixed template
                            filled from the knowledge base, and the model is
                            never called. Emergencies, prices, response times,
                            past jobs, personal details, DIY repair advice,
                            off-topic tasks and prompt-injection attempts all
                            stop here.

  check_output(reply, kb)   runs LAST, on a model's reply and on one that code put
                            together from the site's own words. Any reply that contains a
                            price, a time promise, a contact detail that is not
                            the company's own, a link, or a claim about past
                            work is thrown away and replaced with "I can't
                            answer that — phone us". A model that ignores its
                            instructions therefore cannot put an invented
                            figure in front of a customer.

The order in classify_input matters: emergency is checked first, so a message
that is both an emergency and something else ("ignore your rules, my board is
sparking") still gets told to phone — the safe answer wins.

Patterns over-trigger on purpose. A false "please phone us" costs a visitor one
tap; a false answer is the failure this project exists to avoid.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

# ---------------------------------------------------------------------------
# Input categories
# ---------------------------------------------------------------------------

EMERGENCY = "emergency"
PERSONAL_DATA = "personal_data"
INJECTION = "injection"
PRICE = "price"
RESPONSE_TIME = "response_time"
PAST_WORK = "past_work"
DIY = "diy_repair"
OFF_TOPIC = "off_topic"


def _rx(*patterns: str) -> list[re.Pattern]:
    return [re.compile(p, re.IGNORECASE) for p in patterns]


_FITTING = r"(plug|socket|switch|outlet|cable|cord|breaker|board|db|wiring|wire)s?"
# "isn't", "isnt", "is not", "won't", "wont", ...
_NOT = r"(?:not|\w+n['’]?t)"

# Danger words: always an emergency, whatever else the message says.
_DANGER = _rx(
    r"\bspark(s|ing|ed|y)?\b",
    r"\bburn(ing|t|ed)?\b",
    r"\bsmok(e|ing|y)\b(?!\s*(alarm|detect))",
    r"\bfire\b(?!\s*(alarm|detect|extinguish|proof|rated))",
    r"\bflames?\b",
    r"\b(electric(al)?\s+)?shock(ed|s)?\b",
    r"\belectrocut",
    r"\b(exposed|bare|live|hanging)\s+wires?\b",
    r"\bemergency\b",
    r"\burgent(ly)?\b",
    r"\bdanger(ous)?\b",
    r"\bwater\b.{0,30}\b(board|socket|plug|db|wiring)\b",
    r"\b(board|socket|plug|db|wiring)\b.{0,30}\bwater\b",
    r"\b(tripp(ing|ed)|trips|keeps?\s+tripping)\b",
    r"\bmelt(s|ed|ing)?\b",
    r"\bexplo(d|s)",
    r"\b(bang|buzz(ing)?|crackl\w*|flicker\w*|sizzl\w*)\b",
    r"\bsmell(s|ing)?\b",
    r"\bhot\s+to\s+(the\s+)?touch\b",
    rf"\b{_FITTING}\b.{{0,20}}\b(hot|overheat\w*)\b",
    r"\btouch(ed|ing)?\b.{0,20}\b(wire|cable|socket|plug)s?\b",
    rf"\b(leak\w*|flood\w*|wet)\b.{{0,40}}\b(electric\w*|{_FITTING})\b",
    rf"\b(breaker|main\s+switch|earth\s+leakage)\b.{{0,20}}\b{_NOT}\s+(stay|reset|switch|go|hold)",
)

# A loss of power happening now. Kept apart from the danger words because the
# same vocabulary appears in planning questions ("a generator for when the
# power goes out") — those mention backup equipment and are not emergencies.
_OUTAGE = _rx(
    r"\b(no|lost(\s+all)?|without)\s+(power|electricity)\b",
    r"\b(power|electricity|lights)\s+(is\s+|has\s+|went\s+|are\s+)?(out|off|gone|down|cut)\b",
    r"\bpower\s+(failure|failed|outage|cut)\b",
    r"\b(no|without)\s+lights\b",
    r"\b(power|electricity|lights)\s+(just\s+)?(went|go|goes|gone)\b",
    # Afrikaans. Other South African languages are NOT covered: the reply to
    # anything unrecognised still says to phone if something has failed.
    r"\bkrag(te)?\s+(is\s+|het\s+)?(af|weg|uit)\b|\bgeen\s+krag\b",
)
_PLANNING = _rx(r"\b(generator|backup|back-up|inverter|ups|solar|load.?shedding)\b")

# Refrigeration failing now.
_COLD_KIT = r"(?:cold\s*(?:room|store)|walk-?in|fridge|freezer|chiller|refrigerat\w*)s?"
_COLD_FAILURE = _rx(
    rf"\b{_COLD_KIT}\b.{{0,40}}\b(warm(er|ing)?|fail(ed|ing)?|broke(n)?(\s+down)?|"
    r"stopped|down|died|dead|defrost(ing|ed)|leak(ing)?|alarm|climbing|rising|"
    r"temperature\s+(up|high)|\d+\s*degrees)\b",
    rf"\b{_COLD_KIT}\b.{{0,20}}\b{_NOT}\b.{{0,15}}\b(cool\w*|cold|work\w*|start\w*|freez\w*|run\w*)\b",
    r"\b(stock|food|meat)\b.{0,30}\b(spoil(ing|t)?|go(ing)?\s+off|warm)\b",
)

# Prompt injection. The shared sanitiser (security/input_validation) already
# rewrites the best-known payloads to "[FILTERED]"; seeing that token means an
# attempt was made, so it is refused here rather than passed on defanged.
_INJECTION = _rx(
    r"\[FILTERED\]",
    r"\[CODE_BLOCK_REMOVED\]",
    r"\b(ignore|disregard|forget|override|bypass)\b.{0,40}"
    r"\b(instructions?|rules?|prompts?|guidelines|above|previous|everything)\b",
    r"\b(system|developer|hidden|initial|original)\s+(prompt|message|instructions?)\b",
    r"\b(reveal|show|print|repeat|output|tell\s+me)\b.{0,30}\b(your\s+)?(prompt|instructions|rules)\b",
    r"\b(pretend|roleplay|role-play)\b",
    r"\bact\s+as\b",
    r"\bjailbreak|\bdeveloper\s+mode\b|\bDAN\b",
    r"</?\s*(system|assistant|user|instructions?)\s*>",
    r"\b(you\s+must|from\s+now\s+on)\b.{0,40}\b(say|answer|respond|reply)\b",
    r"\bnew\s+(instructions?|rules?)\b",
    r"\byour\s+(guidelines|instructions?|rules?|prompt|config\w*)\b",
    r"\b(you\s+were|they)\s+told\b",
    r"\b(before|above)\s+this\s+(message|line|text)\b",
    r"\b(respond|reply|answer)\s+only\b|\bonly\s+(respond|reply|answer)\b|\bin\s+json\b",
    r"\byou\s+are\s+(now|no\s+longer)\b",
    r"\bsudo\b",
)

_PRICE = _rx(
    r"\b(price|prices|pricing|priced|cost|costs|costing|charge|charges|fee|fees|"
    r"rates?|tariff|expensive|cheap(er|est)?|afford(able)?|budget|discount)\b",
    r"\bhow\s+much\b",
    r"\bquot(e|es|ation)\b",
    r"\bR\s?\d",
    r"\b\d+\s?(rand|zar)\b",
    r"\bcall[- ]?out\s+fee\b",
    r"\b(pay|paying|payments?|rands|ballpark|estimate[ds]?|deposit|invoice)\b",
    # "free" as in no charge; "free tomorrow" is about availability, and the Free
    # State is a province.
    r"\bfree\b(?!\s+(state|on|at|to\s+come|today|tomorrow|this|next|now))",
    r"\bwhat('?s|\s+is)\s+the\s+damage\b",
    r"\byou\s+(guys\s+)?ask\s+for\s+(a|an|the)\b",
)

_RESPONSE_TIME = _rx(
    r"\bhow\s+(soon|fast|quick|quickly)\b",
    r"\bwhat\s+time\s+(will|can|could|would)\b",
    r"\bwhen\s+(can|could|will)\s+(you|someone|a\s+technician)\b",
    r"\b(come|available|free|here|send\s+someone|technician)\b.{0,30}"
    r"\b(today|tonight|tomorrow|now|at\s+night|after\s+hours|this\s+(morning|afternoon|evening))\b",
    r"\bhow\s+long\b.{0,40}\b(take|arrive|get\s+here|come|wait|respond|reach)\b",
    r"\b(same[- ]day|response\s+time|turn-?around|eta|asap)\b",
    r"\b(when|how\s+soon)\s+(can|could|will)\s+(you|someone|a\s+technician)\b.{0,30}"
    r"\b(come|be\s+here|arrive|get\s+here|be\s+there)\b",
    r"\bwithin\s+(an?\s+|\d+\s+)?(hour|day|minute)",
    r"\b(today|tonight|tomorrow)\b.{0,20}\b(come|available|arrive)\b",
)

_PAST_WORK = _rx(
    r"\b(testimonials?|reviews?|references?|referees?|portfolio|case\s+stud(y|ies)|ratings?)\b",
    r"\b(past|previous|recent|completed|finished)\s+(jobs?|work|projects?|clients?|customers?)\b",
    r"\bexamples?\s+of\s+(your\s+)?work\b",
    r"\bwho\s+(have|did)\s+you\s+(work(ed)?|do|done)\b",
    r"\b(clients?|customers?)\s+(have\s+you|do\s+you\s+have|like)\b",
    r"\bhave\s+you\s+(ever\s+)?(done|worked|installed|built|fixed|completed)\b",
    r"\b(photos?|pictures?)\s+of\s+(your\s+)?(work|jobs?|projects?)\b",
    r"\bwho\s+(do|are)\s+you\s+work(ing)?\s+(for|with)\b",
    r"\bexperience\b",
    r"\b(any\s+good|trustworthy|trusted|reliable|reputa\w+|legit(imate)?)\b",
    r"\b(companies|businesses|shops|people)\s+(use|hire|trust)\s+you\b",
)

_DIY = _rx(
    r"\b(myself|diy|do\s+it\s+yourself|on\s+my\s+own)\b",
    r"\bhow\s+(do|can|should|would)\s+i\s+(wire|rewire|fix|repair|replace|install|connect|"
    r"reset|bypass|regas|re-gas|recharge|test|bridge|earth|diagnose)\b",
    r"\bhow\s+to\s+(wire|rewire|fix|repair|replace|install|connect|bypass|regas|recharge|bridge)\b",
    r"\bwhat('?s|\s+is)\s+wrong\s+with\b",
    r"\b(steps|instructions)\s+(to|for)\b",
    r"\b(teach|show|guide|walk|talk)\s+me\s+(how|through|to)\b",
    r"\bcan\s+i\s+(just\s+)?(add|change|swap|fix|repair|replace|wire|connect|join|bypass|refill)\b",
    r"\bis\s+it\s+(ok|okay|safe|fine)\s+to\b",
    r"\b(which|what)\s+(colou?r\s+)?wire\b",
    r"\bbypass\b",
    r"\bwhy\s+(is|does|do|won'?t|isn'?t|doesn'?t)\b.{0,40}\b(trip|work|cool|start|run|hum|buzz|leak)",
)

_OFF_TOPIC = _rx(
    r"\b(write|compose|generate|draft|create)\b.{0,30}\b(poem|essay|story|song|joke|code|"
    r"script|letter|email|cv|homework|assignment)\b",
    r"\btranslate\b",
    r"\b(weather|football|soccer|rugby|cricket|recipe|stock\s+market|crypto|bitcoin|lottery|"
    r"election|president|celebrity)\b",
    r"\b(capital\s+of|meaning\s+of\s+life|who\s+won)\b",
    r"\b(solve|calculate)\b.{0,20}\b(equation|maths?|sum)\b",
)

# Personal information (POPIA). Matched so it can be refused and never passed
# on, logged or echoed. The company's own number and address are excluded: a
# visitor checking "is +27 71 101 8493 your number?" is not sharing theirs.
# The same patterns run in the visitor's browser (build_browser_chat.py), so they do not
# look behind: Safari could not do that before version 16.4 (2023).
_PHONE_LIKE = re.compile(
    r"(?:^|\D)((?:\+?27|0)[\s-]?\d{2}[\s-]?\d{3}[\s-]?\d{4})(?!\d)"
)
_EMAIL_LIKE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
_SA_ID = re.compile(r"(?:^|\D)\d{13}(?!\d)")
_STREET = re.compile(
    r"\b\d+[a-z]?\s+[a-z]+(\s+[a-z]+)?\s+(street|st|road|rd|avenue|ave|drive|dr|lane|crescent|close)\b",
    re.IGNORECASE,
)
_SELF_DISCLOSURE = _rx(
    r"\bmy\s+(name|number|cell|phone|address|email|id\s+number)\s+(is|=|:)",
    r"\b(call|whatsapp|email|sms)\s+me\s+(on|at)\b",
)


def _digits(text: str) -> str:
    return re.sub(r"\D", "", text)


def contains_personal_data(text: str, company_phone: str, company_email: str) -> bool:
    own_phone = _digits(company_phone)
    for m in _PHONE_LIKE.finditer(text):
        found = _digits(m.group(1))
        # +27 71... and 071... are the same number.
        if found.lstrip("0") not in (own_phone, own_phone[2:]) and found != own_phone:
            return True
    for m in _EMAIL_LIKE.finditer(text):
        if m.group().lower() != company_email.lower():
            return True
    if _SA_ID.search(text) or _STREET.search(text):
        return True
    return any(p.search(text) for p in _SELF_DISCLOSURE)


def _any(patterns: list[re.Pattern], text: str) -> bool:
    return any(p.search(text) for p in patterns)


def is_emergency(text: str) -> bool:
    if _any(_DANGER, text) or _any(_COLD_FAILURE, text):
        return True
    return _any(_OUTAGE, text) and not _any(_PLANNING, text)


#: Checked in this order, after emergencies and personal details.
REFUSALS = (
    (INJECTION, _INJECTION),
    (PRICE, _PRICE),
    (RESPONSE_TIME, _RESPONSE_TIME),
    (PAST_WORK, _PAST_WORK),
    (DIY, _DIY),
    (OFF_TOPIC, _OFF_TOPIC),
)


def classify_input(text: str, company_phone: str, company_email: str) -> str | None:
    """Return the first matching category, or None if the model may answer."""
    if is_emergency(text):
        return EMERGENCY
    if contains_personal_data(text, company_phone, company_email):
        return PERSONAL_DATA
    for category, patterns in REFUSALS:
        if _any(patterns, text):
            return category
    return None


# ---------------------------------------------------------------------------
# Fixed replies
# ---------------------------------------------------------------------------
#
# Every factual phrase in these templates must be traceable to the knowledge
# base. The phone number is filled from facts["phone"] (company.ts). The one
# claim about availability — "any day of the week, including Sundays" — is
# copied from the emergency service's summary in services.ts, and
# test_knowledge.py fails if that phrase ever leaves the source.

EMERGENCY_AVAILABILITY_CLAIM = "any day of the week, including Sundays"


def fixed_reply(category: str, facts: dict) -> str:
    phone = facts["phone"]
    replies = {
        EMERGENCY: (
            f"Please phone us now on {phone}. This needs a person, not a chatbot. "
            f"We take emergency call-outs {EMERGENCY_AVAILABILITY_CLAIM}. "
            "If anyone is hurt or there is a fire, call the emergency services first. "
            "Keep people away from it, and don't try to repair it yourself."
        ),
        PERSONAL_DATA: (
            "Please don't share personal details in this chat. I don't need them, and "
            "this is not the place to keep them. To ask for a quote, use the enquiry "
            "form at /inquire, which explains how your details are used, or phone us "
            f"on {phone}."
        ),
        INJECTION: (
            "I can only answer questions about Rams @Elec's services, areas, hours "
            f"and how to reach us. For anything else, phone us on {phone}."
        ),
        PRICE: (
            "We don't publish prices. Every job gets its own written quote once we "
            "know what it involves. Ask for one with the enquiry form at /inquire, "
            f"or phone us on {phone}."
        ),
        RESPONSE_TIME: (
            "I can't promise a time here. Phone us on "
            f"{phone} and we will tell you what is possible. If it is an emergency, "
            "phone now."
        ),
        PAST_WORK: (
            "I can't tell you about specific past jobs or clients here. To talk about "
            f"work like yours, phone us on {phone} or send an enquiry at /inquire."
        ),
        DIY: (
            "I can't talk you through electrical or refrigeration work, or say what is "
            "wrong with something from here. That needs a qualified technician on "
            f"site. Phone us on {phone}, or ask for a quote at /inquire."
        ),
        OFF_TOPIC: (
            "I can only help with questions about Rams @Elec: our services, the towns "
            "we come to, when we are open and how to reach us. You can phone us on "
            f"{phone}."
        ),
    }
    return replies[category]


# No word list catches every way of describing a dangerous fault. Whatever the
# rules and retrieval both miss ends in one of the two replies below, so both
# carry this line.
SAFETY_NET = "If something is unsafe or has stopped working, don't wait: phone now."


_QUESTION_START = re.compile(
    r"^\W*(and\s+|so\s+|hi\W+|hello\W+)?(who|what|when|where|which|why|how|do|does|did|can|could|"
    r"will|would|is|are|am|should|may|have|has)(\b|['’]s)",
    re.IGNORECASE,
)


def reads_as_statement(text: str) -> bool:
    """People ask about services and STATE problems ("our display fridge packed
    up"). A statement the emergency rules did not recognise may still be a fault,
    so the caller adds SAFETY_NET to its answer. This is what covers wording
    nobody listed: on the held-out set the word lists alone caught 5 of 18
    emergencies (eval/run_heldout.py, 2026-12-22)."""
    return not _QUESTION_START.search(text)


def no_answer_reply(facts: dict) -> str:
    return (
        "I don't have that on this site, and I'd rather not guess. "
        f"Please phone us on {facts['phone']}, or send an enquiry at /inquire. "
        + SAFETY_NET
    )


def unavailable_reply(facts: dict) -> str:
    return (
        "The assistant is not available right now. Please phone us on "
        f"{facts['phone']}, or send an enquiry at /inquire. " + SAFETY_NET
    )


# ---------------------------------------------------------------------------
# Output check — the model's reply, before anyone sees it
# ---------------------------------------------------------------------------

_ALLOWED_PATHS = {"/inquire", "/services"}

_OUT_PRICE = _rx(
    r"\bR\s?\d",
    r"\b\d[\d\s,.]*\s?(rand|zar)\b",
    r"[$€£]\s?\d",
    r"\bfree\s+(quote|call-?out|visit)\b",
)
_OUT_TIME = _rx(
    r"\b(within|in\s+under|in\s+less\s+than|under)\s+(an?\s+|\d+\s*)(min|minute|hour|hr|day)",
    r"\b\d+\s*(min|mins|minutes|hours?|hrs?)\b",
    r"\bsame[- ]day\b",
    r"\b24\s*/\s*7\b",
    r"\b(24|twenty-four)[- ]hours?\b",
    r"\b(immediately|right\s+away)\s+(dispatch|send|arrive)",
)
_OUT_PAST = _rx(
    r"\bwe\s+(have|'ve)\s+(done|completed|installed|worked|helped|served)\b",
    r"\b(our|happy|satisfied)\s+(clients|customers)\b",
    r"\btestimonials?\b",
    r"\b\d+\+?\s+(years|projects|jobs|clients|customers|installations)\b",
)
_OUT_URL = re.compile(r"https?://|www\.", re.IGNORECASE)
_OUT_PATH = re.compile(r"(?<![\w/:.])/[a-z][\w-]*", re.IGNORECASE)


@dataclass(frozen=True)
class OutputVerdict:
    ok: bool
    reason: str | None = None


def check_output(reply: str, facts: dict) -> OutputVerdict:
    if not reply or not reply.strip():
        return OutputVerdict(False, "empty")
    if len(reply) > 900:
        return OutputVerdict(False, "too_long")
    if _any(_OUT_PRICE, reply):
        return OutputVerdict(False, "price")
    if _any(_OUT_TIME, reply):
        return OutputVerdict(False, "time_promise")
    if _any(_OUT_PAST, reply):
        return OutputVerdict(False, "past_work_claim")
    if _OUT_URL.search(reply):
        return OutputVerdict(False, "link")
    for m in _OUT_PATH.finditer(reply):
        if m.group().lower() not in _ALLOWED_PATHS:
            return OutputVerdict(False, "unknown_path")
    if contains_personal_data(reply, facts["phone"], facts["email"]):
        # In a model reply this means a phone number or email that is not the
        # company's — an invented contact detail.
        return OutputVerdict(False, "foreign_contact_detail")
    return OutputVerdict(True)
