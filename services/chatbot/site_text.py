"""
Answers in the website's own words, put together by plain code. NOT AI.

Two groups of replies live here.

known_reply()   runs in BOTH modes, before any model. Things a rule answers better
                than a model does: a greeting, "are you a person?", "do you come to
                <town>?", a question the site itself asks and answers, and work or
                topics the site does not list (geysers, guarantees, vacancies), which
                get a plain "not on this site".

quoted_reply()  the whole answering step when there is NO model: none configured,
                switched off, failed or timed out. It works out what the question is
                about, retrieves the matching facts (knowledge.py), and quotes their
                lines word for word.

WHAT KEEPS IT HONEST
--------------------
- Every statement about the company is a `line` or `summary` from
  site_knowledge.json, or a value from its `facts`. "We do" goes in front of an
  entry in the site's own list of what a customer can ask for.
- "Yes" is said only to a yes/no question about what the company does, and only if
  every meaningful word of it is accounted for by what the site says about that
  service. "Do you install cold rooms?" gets a yes. "Do you install cold rooms on
  ships?" gets the same fact without one, and "if that doesn't answer it, phone".
- If nothing is recognised with confidence it returns None, and the caller says "I
  don't have that". It never picks the least bad match.
- main.py runs guardrails.check_output on the result, exactly as it does on a
  model's reply.

THE WEBSITE HAS A COPY. The public site has no server, so there the visitor's own
browser does this (frontend/src/lib/chat/engine.ts). The patterns, word lists and
ready-made replies are written here only: build_browser_chat.py hands them over as
data. The steps between them are written twice, and frontend/tests/chat.test.ts fails
if the two ever answer a question differently. Change a step here, change it there.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field, replace

from guardrails import reads_as_statement
from knowledge import Chunk, KnowledgeBase, expand, tokenize
from places import YES, Places
from places import reply as places_reply
from vocabulary import NEUTRAL, STOPWORDS, stem


@dataclass(frozen=True)
class Reply:
    text: str
    sources: tuple[str, ...] = ()
    kind: str = "answer"
    reason: str | None = None
    #: Add the "phone now" line: the visitor stated something, rather than asked, and
    #: it may be a fault that guardrails.py did not recognise.
    needs_safety_net: bool = False


def _rx(*patterns: str) -> re.Pattern:
    return re.compile("|".join(f"(?:{p})" for p in patterns), re.IGNORECASE)


def _stems(words: str) -> frozenset[str]:
    return frozenset(stem(w) for w in words.split())


# ---------------------------------------------------------------------------
# Reading the question
# ---------------------------------------------------------------------------

_YOU = (
    r"(you|u|ya|rams( @?elec)?|"
    r"your (team|company|people|guys|technicians?|electricians?))"
)
_YES_NO = _rx(
    rf"^(so |and |but |also )?(do|does|can|could|will|would|are|is|did) {_YOU}\b",
    rf"^{_YOU} (do|fix|repair|install|service|come|work|cover|open)\b",
    r"^(can|could|may) (i|we) (get|book|have|request|phone|call|visit|come)\b",
)
_WH = _rx(r"^(and |so |but )?(who|what|what's|whats|when|where|which|why|how)\b")

_GREETING = (
    r"(hi+|hello+|hallo|hey+|helo|good ?(morning|afternoon|evening|day)|morning|"
    r"greetings|howzit|heita|"
    # Sepedi, Xitsonga, Tshivenda, isiZulu and Afrikaans. Answered in English.
    r"dumelang|dumela|thobela|le kae|o kae|avuxeni|ndaa|sawubona|sanibonani|molo|"
    r"goeie ?(more|môre|middag|dag|naand))"
)
_LEADING_GREETING = re.compile(
    rf"^{_GREETING}\b(?:[\s,.!:;-]+(?:{_GREETING}|there|team|rams( @?elec)?|sir|madam|"
    r"mam|maam|ma'am|guys|everyone|all|friend|bot)\b)*[\s,.!:;-]*",
    re.IGNORECASE,
)

#: Not an emergency by the rules in guardrails.py, but enough that a statement
#: containing one of these keeps the "phone now" line.
_TROUBLE = _rx(
    r"\b(broke|broken|problems?|issues?|stopped|stops|dead|died|dying|fault\w*|fail\w*|"
    r"leak\w*|trip\w*|dark\w*|noise|noisy|loud|not|cannot|never|nothing|hot|warm|ice|"
    r"icing|off|gone|lost|down)\b|n'?t\b"
)
#: Words the rules below understand, so on their own they do not suggest a fault.
_BENIGN = _stems(
    "open opening close closed closing hours monday tuesday wednesday thursday friday "
    "saturday sunday weekday weekend holiday address location located based pin "
    "directions email mail phone number contact whatsapp area areas town city cover "
    "travel far quote quotation enquiry form process step certificate compliance "
    "coldroom fridge freezer refrigeration airconditioning generator loadshedding "
    "wiring distributionboard electrical threephase surge oven icemachine install "
    "installation installed fix service servicing repair maintenance replace replacing "
    "upgrade recharge gas seal split send pictures build built buy buying sell selling "
    "landlord tenant insurance postal code postcode gps coordinates add added addition "
    "extend extension alter alteration renovate rent renting ready automatic changeover"
)


@dataclass
class Question:
    #: Lower case, greeting removed, spelling slips corrected.
    text: str
    #: `text` in the site's vocabulary ("walk-in" -> coldroom).
    norm: str
    #: Stems that say what is wanted: no stopwords, no "my shop", no "please".
    content: frozenset[str] = field(default_factory=frozenset)

    @property
    def yes_no(self) -> bool:
        return bool(_YES_NO.search(self.text))

    @property
    def wh(self) -> bool:
        return bool(_WH.search(self.text))

    @property
    def may_be_a_fault(self) -> bool:
        """A statement that sounds like trouble, or has words no rule understood."""
        return reads_as_statement(self.text) and (
            bool(_TROUBLE.search(self.text)) or bool(self.content - _BENIGN)
        )


def read(raw: str, kb: KnowledgeBase) -> Question:
    body = _LEADING_GREETING.sub("", raw.strip()).strip()
    text = re.sub(r"[?!.,\s]+$", "", kb.vocabulary.fix_typos(body))
    text = re.sub(r"\b(please|pls|plz|kindly)\b", "", text)
    text = re.sub(r"\b(you|u) (guys|people|all)\b", "you", text)
    norm = kb.vocabulary.normalise(body)
    return Question(
        text=" ".join(text.split()),
        norm=norm,
        content=frozenset(
            stem(w)
            for w in re.findall(r"[a-z0-9]+", norm)
            if not {w, stem(w)} & (STOPWORDS | NEUTRAL) and len(w) > 1
        ),
    )


# ---------------------------------------------------------------------------
# Rules that answer in both modes
# ---------------------------------------------------------------------------

_THANKS = _rx(
    r"^(ok(ay)?|great|cool|perfect|sharp|no|alright)?[\s,.!]*(many )?"
    r"(thanks|thank ?(you|u)|thanx|thx|tnx|dankie|baie dankie|ke a leboga|kea leboga|"
    r"re a leboga|leboga|inkomu|ndo livhuwa|ngiyabonga|enkosi)\b"
    r"(\s+(so much|very much|a lot|again|bye|guys|sir|team|"
    r"for (your|the|all) (your |the )?(help|info|information|time|assistance|answer)))*$",
    r"^(ok(ay)?|alright)?[\s,.!]*(bye+|goodbye|good ?bye|cheers|totsiens|go well)$",
    r"^(ok(ay)?|great|cool|perfect|sharp|alright|got it|noted|fine)$",
)
_HELP = _rx(
    r"^(can|could|will) you (help|assist)( me| us)?( with something| out)?$",
    r"^(i|we) (need|want) (some )?(help|assistance)$",
    r"^(i|we) have (a|some) (question|questions|enquiry|inquiry)$",
    r"^(what|how) can you (do|help|tell)( for)?( me)?( with)?$",
    r"^what can i ask( you)?$",
    r"^how are you( doing| today)*$",
    r"^(ke kgopela thuso|ek soek hulp)$",
)
_COMPLAINT = _rx(
    r"\bcompla(in|int|ints|ining)\b|\b(un|not )happy\b|\b(bad|poor|terrible) service\b",
    r"\bnever (came|come|called|phoned|showed up|pitched)\b",
    r"^(you|this|this (bot|chat|site)|rams)( are| is)?( so)? (useless|rubbish|stupid|terrible)$",
)
_IDENTITY = _rx(
    r"\bare you (a |an )?(real|human|person|robot|bot|machine|computer|ai|chat ?bot|"
    r"chatgpt|automated)\b",
    r"\bam i (talking|speaking|chatting) (to|with)\b",
    r"\bis (this|there) (a |an )?(real |actual |live )?(human|person|robot|bot|ai|machine)\b",
    r"^(who|what) are you$|^what('?s| is) your name$|^who is this$",
)

_DO_YOU = rf"(do|can|could|would|will|does) ({_YOU}|i|we)( also| still| ever)?"

#: Work people ask electricians and fridge companies for that is NOT on this site's
#: list of services: (pattern, how the sentence starts, a related service or None).
_NOT_LISTED: list[tuple[re.Pattern, str, str | None]] = [
    (
        _rx(r"\bgeysers?\b|\bwater heaters?\b|\bheat pumps?\b"),
        "Geysers are",
        None,
    ),
    (
        _rx(
            r"\bplumb\w*\b|\btoilets?\b",
            r"\b(blocked|leaking|leaky|dripping) (drain|tap|toilet|pipe|sink)s?\b",
        ),
        "Plumbing is",
        None,
    ),
    (_rx(r"\bsolar\b|\bpv (panels?|system)\b"), "Solar is", "service.backup-power"),
    (
        _rx(r"\binverters?\b|\bbatter(y|ies)\b|\bups\b"),
        "Inverters and batteries are",
        "service.backup-power",
    ),
    (
        _rx(r"\bcctv\b|\b(security )?cameras?\b|\bsurveillance\b"),
        "Security cameras are",
        None,
    ),
    (
        _rx(
            r"\b(fire|burglar|house|home|security) alarms?\b|\balarm systems?\b",
            r"\bsmoke detectors?\b",
        ),
        "Alarms are",
        None,
    ),
    (_rx(r"\belectric(al)? fenc\w+\b|\bfencing\b"), "Electric fences are", None),
    (
        _rx(
            r"\bgate motors?\b|\bgarage (door|motor)s?\b|\b(electric|sliding) gates?\b",
            r"\bintercoms?\b",
        ),
        "Gate motors, garage doors and intercoms are",
        None,
    ),
    (
        _rx(r"\bdstv\b|\bsatellite\b|\baerials?\b|\btv (install|mount|repair)\w*"),
        "TV and satellite work is",
        None,
    ),
    (
        _rx(
            r"\b(pool|borehole|water|pressure) pumps?\b|\bboreholes?\b",
            r"\bswimming pools?\b",
        ),
        "Pool and borehole pumps are",
        None,
    ),
    (
        _rx(r"\bwashing machines?\b|\btumble dr[iy]ers?\b|\bdryers?\b"),
        "Washing machines and dryers are",
        None,
    ),
    (
        _rx(
            r"\b(fix|repair|mount|install)\b.{0,15}\b(tvs?|televisions?|laptops?|"
            r"computers?|cell ?phones?|kettles?)\b"
        ),
        "TVs, computers and small appliances are",
        None,
    ),
    (
        _rx(
            r"\b(car|vehicle|bakkie|truck|bus) air ?con\w*",
            r"\bair ?con\w* (in|for|on|of) (my|a|the) (car|vehicle|bakkie|truck|bus)\b",
            r"\bcar'?s air ?con\w*",
        ),
        "Vehicle air conditioning is",
        None,
    ),
    (
        _rx(r"\bgas (stove|line|pipe|install\w*|certificate|leak)\b|\blpg\b"),
        "Gas installations are",
        None,
    ),
    (
        _rx(
            r"\b(paint(ing|er)?|tiling|roofing|carpentry|bricklay\w*|paving|welding|"
            r"gardening)\b"
        ),
        "Building work of that kind is",
        None,
    ),
    (_rx(r"\blifts?\b|\belevators?\b|\bescalators?\b"), "Lifts are", None),
]

#: Things a customer reasonably asks that the site is silent about.
_SILENT: list[tuple[re.Pattern, str]] = [
    (_rx(r"\b(guarant\w+|warrant(y|ies|ee|ees))\b"), "guarantees"),
    (
        _rx(
            r"\b(are|r) (you|u) (currently )?(hiring|recruiting|employing)\b",
            r"\b(vacanc(y|ies)|job openings?|learnerships?|internships?|apprentice\w*|"
            r"trainee\w*|in ?service training|employment)\b",
            r"\b(any|have|got|looking for|need) (a )?(jobs?|posts?)$|\bmy cv\b",
            rf"\b{_DO_YOU} (offer |give |do )?(training|courses|lessons)\b",
        ),
        "jobs or training",
    ),
    (
        _rx(
            r"\b(rent|rental|rentals|renting|lease|leasing)\b",
            r"\bfor hire\b|\bhire out\b",
            r"\b(generator|equipment|cold ?room|freezer|chiller) hire\b",
            r"\b(can|could) (i|we) hire (a|an|one|some)\b|\bdo you hire\b",
        ),
        "hiring out equipment",
    ),
    (
        _rx(
            rf"\b{_DO_YOU} (buy|sell|stock|trade)\b",
            r"\b(second ?hand|used|scrap) (fridge|freezer|air ?con|generator|equipment|"
            r"oven|compressor|cold ?room)s?\b",
            r"\bfor sale\b|\b(want|like|looking) to buy\b|\bwhere can i buy\b",
            r"\btrade ?in\b",
        ),
        "buying or selling equipment",
    ),
    (_rx(r"\bhow (often|many times|regularly)\b"), "how often work should be done"),
    (
        _rx(
            # Only as the question itself: "what still runs WHEN load-shedding starts?"
            # is one the site answers.
            r"(^|\b(know|tell me|say|and|so) )(when|what time|what stage|which stage)\b"
            r".{0,30}\bload ?shed\w*",
            r"\bschedule\b.{0,30}\bload ?shed\w*",
            r"\bload ?shed\w*.{0,20}\b(schedule|stage|times?|today|tonight|tomorrow)\b",
        ),
        "load-shedding times",
    ),
    (
        _rx(
            r"\b(b-?bb?ee|bee|(black|woman|women) owned|cidb|vat number|tax clearance)\b"
        ),
        "ownership or registration numbers",
    ),
    (
        _rx(
            rf"\b({_YOU}|anyone|somebody|someone) (speak|talk|praat|understand) "
            r"(afrikaans|sepedi|pedi|tsonga|xitsonga|venda|tshivenda|zulu|isizulu|"
            r"english|sotho|shona|french|portuguese)\b"
        ),
        "which languages our people speak",
    ),
]


_ABOUT_A_CERTIFICATE = r"^(?=.*\b(certificat\w*|compliance)\b).*"
_SALE = r"\b(sell(s|ing)?|sold|sale|buy(s|ing)?|bought|transfer\w*)\b"
#: Somebody selling a house who does not know that the word is "certificate" asks what they
#: need. The home must follow at once, or "sell my cold room at home" would come here too.
_WHAT_A_SALE_NEEDS = (
    rf"^(?=.*{_SALE}( \w+){{0,2}} (house|home|property|flat|apartment|townhouse|farm)s?\b).*"
    r"(\b(what|which) (papers?|paperwork|documents?)\b|"
    r"\bdo (i|we) need an? (electrician|inspection|test)\b|"
    r"\bwhat (do|does|did|must|should|will|would|is|are) ((i|we|the (seller|buyer|owner)) )?"
    r"(need(ed)?|required?|have|get)( to (have|get|do|show))?( from (you|u|an? electrician))?"
    rf"( (to|when|while|before|if|for)\b.*{_SALE}.*)?[?!. ]*$)"
)
#: Questions the site answers in so many words (frontend/src/lib/questions.ts), by how
#: they start, and the other ways people put them. Matched in the site's vocabulary
#: (Question.norm). The rest of that list needs nothing here: a rule or a service
#: already leads to its answer. The flag: end with our number, not "for a quote".
_ASKED: list[tuple[re.Pattern, str, bool]] = [
    (
        # "Can you add a plug and give me a certificate?" is a request for work, so
        # something must also show that a certificate they have, or need, is asked about.
        _rx(
            _ABOUT_A_CERTIFICATE + r"(?=.*\b(old|still|existing|previous|covers?|"
            r"covered|another|new|again|valid|needs?|needed|required?)\b).*"
            r"\b(add(s|ed|ing|itions?)?|extend\w*|extensions?|alter\w*|renovat\w*)\b"
        ),
        "i-had-wiring",
        False,
    ),
    (
        _rx(
            _ABOUT_A_CERTIFICATE + r"\b(sell\w*|sold|sale|buy|buying|bought|"
            r"transfer\w*|(new|change of|changed) owner\w*|expir\w*|validity|"
            r"(still|how long|valid)\b.{0,30}\b(valid|good|for|last))\b",
            _WHAT_A_SALE_NEEDS,
        ),
        "i-am-selling",
        False,
    ),
    (
        _rx(
            _ABOUT_A_CERTIFICATE + r"\b(rent|rents|renting|rented|landlords?|"
            r"tenants?|leas(e|es|ing)|let(ting)? out)\b"
        ),
        "i-rent-my",
        False,
    ),
    (
        # guardrails.py has already sent anything urgent to the phone.
        _rx(
            r"^(?=.*\b(coldroom|fridge|freezer|chiller|evaporator|coil)s?\b).*"
            r"(\b(not|never|no longer|isn'?t|won'?t|doesn'?t)\b.{0,20}"
            r"\b(cold|cool\w*|freez\w*|hold\w*)\b|\bwarm\w*\b|"
            r"\b(iced?|icing|ices) (up|over)\b|\b(block of ice|ice build\w*)\b)"
        ),
        "my-cold-room",
        True,
    ),
    (
        _rx(
            r"^(?=.*\bairconditioning\b)(?=.*\bservic(e|ed|ing)\b).*"
            r"\b(what (do|does|is|are|happens)|how do (you|u))\b"
        ),
        "what-do-you-do",
        False,
    ),
    (
        _rx(
            r"^(?=.*\b(generator|changeover|backup)s?\b).*\b(by (itself|themselves)|"
            r"on (its|their) own|automatically|takes? over|kicks? in|switch(es)? over)\b"
        ),
        "can-the-generator",
        False,
    ),
    (
        _rx(
            r"\b(have|get) ready\b|\bready (when|before) (i|we)\b",
            r"\bwhat (info\w* |details? )?(should|must|do|shall|can) (i|we) "
            r"(need to )?(have|tell|say|give|send|prepare)\b",
            r"\bwhat (info\w* |details? )?(do|will|would) (you|u) need"
            r"( from (me|us)| to know)?[?. ]*$",
        ),
        "what-should-i-have-ready",
        True,
    ),
]

_BRANCH = _rx(
    r"\b(you|u|rams( @?elec)?) (have|got|has|open)\b.{0,20}"
    r"\b(branch(es)?|offices?|shops?|stores?|depots?|workshops?|premises)\b",
    r"\b(is|are) there (a |an |any )?(branch(es)?|offices?|depots?)\b",
    r"\byour( \w+)? (branch(es)?|offices?|shops?|depots?|workshops?)\b",
)


def small_talk(kb: KnowledgeBase) -> dict[str, Reply]:
    phone = kb.facts["phone"]
    return {
        "hello": Reply(
            "Hello. You can ask me what work we do, which towns we come to, when we "
            "are open, or how to get a quote. What do you need?",
            reason="greeting",
        ),
        "thanks": Reply(
            f"You're welcome. If you need anything else, ask here or phone us on {phone}.",
            reason="thanks",
        ),
        "help": Reply(
            "Yes, ask me about our work: what we install and repair, which towns we "
            "come to, when we are open, or how to get a quote.",
            reason="greeting",
        ),
        "identity": Reply(
            "I'm an automated assistant, not a person. I answer from what is "
            f"published on this site. To speak to one of our people, phone {phone}.",
            reason="identity",
        ),
        "complaint": Reply(
            "I'm sorry about that. A person should deal with it, not this chat. Please "
            f"phone us on {phone}, or send an enquiry at /inquire.",
            kind="no_answer",
            reason="complaint",
        ),
    }


def not_listed(kb: KnowledgeBase) -> list[tuple[re.Pattern, Reply]]:
    """Work that is not on the site, and what is said about it."""
    out = []
    for rx, subject, related in _NOT_LISTED:
        text = f"{subject} not on the list of services on this site."
        chunk = kb.by_id(related) if related else None
        if chunk is not None:
            text += (
                f" For {_first_lower(chunk.title)}, {_first_lower(_overview(chunk))}"
            )
        reply = Reply(
            f"{text} Phone us on {kb.facts['phone']} to ask, or send an enquiry at "
            "/inquire.",
            (chunk.id,) if chunk is not None else (),
            kind="no_answer",
            reason="not_listed",
        )
        out.append((rx, reply))
    return out


def silent(kb: KnowledgeBase) -> list[tuple[re.Pattern, Reply]]:
    """Topics the site is silent about, and what is said about them."""
    return [
        (
            rx,
            Reply(
                f"This site doesn't say anything about {topic}, so I'd rather not "
                f"guess. Please phone us on {kb.facts['phone']}, or send an enquiry at "
                "/inquire.",
                kind="no_answer",
                reason="not_on_site",
            ),
        )
        for rx, topic in _SILENT
    ]


def asked(kb: KnowledgeBase) -> list[tuple[re.Pattern, Reply]]:
    """Questions the site itself asks and answers, and its answers, word for word."""
    out = []
    for rx, opening, number in _ASKED:
        page = _site_question(kb, opening)
        end = (
            f"Our number is {kb.facts['phone']}." if number else _for_a_quote(kb.facts)
        )
        out.append((rx, Reply(f"{page.lines[0]} {end}", (page.id,))))
    return out


def known_reply(raw: str, kb: KnowledgeBase, places: Places) -> Reply | None:
    """Rules that answer before retrieval and before any model, in both modes."""
    q = read(raw, kb)
    talk = small_talk(kb)

    if not q.text:
        return talk["hello"]
    if _THANKS.search(q.text):
        return talk["thanks"]
    if _HELP.search(q.text):
        return talk["help"]
    if _IDENTITY.search(q.text):
        return talk["identity"]
    if _COMPLAINT.search(q.text):
        return replace(talk["complaint"], needs_safety_net=bool(_topics(q)))

    for rx, reply in not_listed(kb):
        if rx.search(q.text):
            return replace(reply, needs_safety_net=reads_as_statement(q.text))
    for rx, reply in asked(kb):
        if rx.search(q.norm):
            return replace(reply, needs_safety_net=q.may_be_a_fault)
    for rx, reply in silent(kb):
        if rx.search(q.text):
            return replace(reply, needs_safety_net=q.may_be_a_fault)

    found, rest = places.find(q.text, kb.vocabulary.known)
    # "What areas in Limpopo do you cover?" wants the list of areas, not a yes.
    if found and not (q.wh and {p.name for p in found} <= {"Limpopo", "Gauteng"}):
        branch = _BRANCH.search(q.text)
        text = places_reply(found, kb.facts, say_yes=not (q.wh or branch))
        sources: tuple[str, ...] = ("company.areas",)
        if branch:
            # "Yes, we come to Tzaneen" would read as "yes, we have a branch there".
            text = f"We are at {kb.facts['address']}. {text}"
            sources = ("company.address", *sources)
        if any(p.verdict == YES for p in found):
            more = _about_a_service(read(rest, kb), kb, lead=False)
            if more is not None:
                text, sources = f"{text} {more.text}", sources + more.sources
        left = read(rest, kb)
        return Reply(
            text,
            sources,
            reason="area",
            needs_safety_net=reads_as_statement(q.text) and left.may_be_a_fault,
        )
    return None


# ---------------------------------------------------------------------------
# Quoting: the answering step when there is no model
# ---------------------------------------------------------------------------


def quoted_reply(raw: str, earlier: list[str], kb: KnowledgeBase) -> Reply | None:
    """The best matching published facts, quoted. None if there is no clear match."""
    q = read(raw, kb)
    found = _about_the_company(q, kb) or _about_a_service(q, kb)
    if found is None and earlier and len(q.text.split()) <= 8:
        # A short follow-up ("and for an office?") leans on the last question.
        found = _about_a_service(read(f"{earlier[-1]} {raw}", kb), kb, lead=False)
    if found is None:
        return None
    return replace(found, needs_safety_net=q.may_be_a_fault)


def _first_lower(text: str) -> str:
    # "New cold room" -> "new cold room", but leave "CoC" and "SANS" alone.
    return text if text[1:2].isupper() else text[0].lower() + text[1:]


def _framed(chunk: Chunk, lines: list[str]) -> str:
    """Entries of the site's list as one sentence, word for word."""
    items = [_first_lower(line) for line in lines]
    if len(items) > 1:
        items = ["; ".join(items[:-1]), items[-1]]
    return f"{chunk.frame} {', and '.join(items)}."


def _overview(chunk: Chunk) -> str:
    """The service in the one line the site describes it with."""
    if chunk.summary.startswith("We "):
        return chunk.summary
    return f"We do {_first_lower(chunk.summary)}"


def _sentence(kb: KnowledgeBase, chunk_id: str, opening: str) -> str:
    """A chunk's line from `opening` onwards. Raises if the site drops the wording,
    which a test catches, so a reply can never outlive its source."""
    for line in kb.by_id(chunk_id).lines:
        if opening in line:
            return line[line.index(opening) :]
    raise LookupError(f"{chunk_id} no longer says {opening!r}")


def _site_question(kb: KnowledgeBase, question: str) -> Chunk:
    """One of the site's own questions (lib/questions.ts), by the words it starts with."""
    return next(c for c in kb.chunks if c.id.startswith(f"question.{question}"))


def _for_a_quote(facts: dict) -> str:
    return (
        "For a written quote, use the enquiry form at /inquire or phone "
        f"{facts['phone']}."
    )


def _if_not(facts: dict) -> str:
    return f"If that doesn't answer your question, phone us on {facts['phone']}."


# --- the company: hours, contact, areas, how a job goes ----------------------

_DAYS = {
    **dict.fromkeys(
        "monday tuesday wednesday thursday friday weekday".split(), "Mon – Fri"
    ),
    "saturday": "Saturday",
    "sunday": "Sunday",
}
_DAY = re.compile(rf"\b({'|'.join(_DAYS)})s?\b")
_WEEKEND = re.compile(r"\bweek ?ends?\b")
_HOURS = _rx(
    r"\b(open|opens|opening|close|closes|closed|closing|trading)\b",
    r"^(?!.*\bhow many hours\b).*\bhours\b",
    r"\b(which|what) days\b",
    r"\bwhat time do you (start|begin|finish|stop|knock off|work)\b",
)
_CLOSED = re.compile(r"\bclosed\b")
_HOLIDAY = re.compile(
    r"\b(holidays?|christmas|easter|new year|festive|december|heritage day)\b"
)
_NIGHT = re.compile(r"\b(nights?|midnight|late|evenings?|after hours|24)\b")

_EMAIL = _rx(r"\be ?mails?\b")
_CONTACT = _rx(
    r"\b(phone|telephone|cellphone|contact|call|ring|number|numbers|reach|get hold)\b",
    r"\b(speak|talk|chat) (to|with)\b",
)
_ADDRESS = _rx(
    r"\bwhere (are|r) you( based| located| situated| at)?$",
    r"\bwhere('?s| is) (your|the) (shop|office|offices|workshop|place|company|business|"
    r"store|premises|base)\b",
    r"\bwhere (can|do) (i|we) (find|visit|see) you\b",
    r"\b(address|directions?|location|located|premises|based|postal code|postcode|gps|"
    r"coordinates)\b",
    r"\bvisit (you|your)\b|\byour (office|shop|workshop)\b",
)
_AREA = _rx(
    r"\b(areas?|regions?|provinces?|towns?|city|cities|villages?|township)\b",
    r"\bhow far (do|will|can) you\b|\btravel\b|\bcover\b",
    r"\bwhere do you (work|operate|go|service)\b|\bwhich places\b",
    r"\b(come|go|travel|drive) (out )?(to|in|around) \w+",
)
_WRITING = _rx(
    r"\b(in writing|written|on paper|signed?|sign (anything|something|a contract))\b"
)
_PROCESS = _rx(
    r"\bwhat happens\b|\bhow does (it|this|that) work\b|\bhow do you work\b",
    r"\b(process|procedure|step by step|steps)\b",
    r"\bhow (does|do) (a|the|your) (\w+ ){0,4}(jobs?|projects?) (run|go|work)\b",
    r"\b(after|once) i (send|submit|fill|complete)\b|\bwhat('?s| is) next\b",
    r"\b(inspect|assess|site visit|come (and )?(look|see))\b",
)
_SENT = _rx(r"\b(send|submit|fill|complete|form|enquiry)\b")
_TESTED = _rx(
    r"\b(test|tested|check|checked) (the |your )?(work|job|installation|everything|it)\b"
)
_INSURED = _rx(r"\b(insur\w+|licen[cs]\w+|accredit\w*|registered)\b")
_QUALIFIED = _rx(
    r"\bqualif\w+\b|\btrained\b|\bcertified (people|electricians?|technicians?)\b"
)
_SAFETY = _rx(r"\b(standards?|regulations?|sans)\b")
_SINCE = _rx(
    r"\bhow long (have|has) (you|rams( @?elec)?|your company|the company)\b",
    r"\b(since when|what year|which year|how old|how many years|established|founded)\b",
    r"\bwhen (did|was|were) (you|rams( @?elec)?|your|the) ?(company |business )?"
    r"(start|started|open|begin)",
)
_WHAT_DO = _rx(
    r"^what( exactly| kind of work| type of work| work| services| all| else)* "
    r"(do|can|does) (you|rams( @?elec)?) (do|offer|fix|repair|install|provide|"
    r"specialise in|specialize in|work on|work with|help with)"
    r"( exactly| here| for (me|us|people|customers|shops|businesses))?$",
    r"^what('?s| is| are) your (services|speciality|business|work)$",
    r"\b(list of|your|which|what) services\b|\bwhat you do\b",
    r"^about (you|the company)$|^services$",
)
_WHO_FOR = _rx(
    r"\b(for|in|at) (private )?(homes?|houses?|offices?|shops?|warehouses?|business\w*)$",
    r"\b(residential|domestic|commercial|industrial) (work|jobs?|clients?|customers?)\b",
)


def _hours(q: Question, kb: KnowledgeBase) -> Reply | None:
    facts = kb.facts
    days = list(dict.fromkeys(_DAYS[d] for d in _DAY.findall(q.text)))
    if _WEEKEND.search(q.text):
        days = ["Saturday", "Sunday"]
    asked = _HOURS.search(q.text) or _HOLIDAY.search(q.text)
    if not asked and not (days and (len(q.content) <= 3 or _CONTACT.search(q.text))):
        return None

    times = {
        h["days"]: " to ".join(t.strip() for t in h["time"].split("–"))
        for h in facts["hours"]
    }
    chosen = days or list(times)
    if len(chosen) == 1:
        when = {"Mon – Fri": "Monday to Friday"}.get(chosen[0], f"On {chosen[0]}s")
        text = f"{when} we are open from {times[chosen[0]]}."
    else:
        listed = [
            f"{d.replace('Mon – Fri', 'Monday to Friday')} {times[d]}" for d in chosen
        ]
        text = f"We are open {', '.join(listed[:-1])} and {listed[-1]}."

    holiday = _HOLIDAY.search(q.text)
    # A time in the question ("can I phone after 7?") needs a sum, not a yes.
    if days and q.yes_no and not holiday and not re.search(r"\d", q.text):
        text = f"{'No' if _CLOSED.search(q.text) else 'Yes'}. {text}"
    if holiday:
        text += (
            " Public holidays are not mentioned on this site, so please phone "
            f"{facts['phone']} to check."
        )
    elif _NIGHT.search(q.text):
        text += (
            " Emergencies are handled by phone. This site doesn't say how late we "
            f"take them, so phone {facts['phone']} to ask."
        )
    return Reply(text, ("company.hours",))


_HOW_TO_QUOTE = _rx(r"\b(how|where|who)\b.{0,40}\b(quot(e|es|ation|ations)|estimate)\b")
_HOW_MUCH = _rx(r"\b(much|cost|price|charge|free|long|soon|rate|fee)")


def how_to_get_a_quote(raw: str, kb: KnowledgeBase) -> Reply | None:
    """ "How do I get a quote?" is a question about the process, not about a price."""
    q = read(raw, kb)
    if not _HOW_TO_QUOTE.search(q.text) or _HOW_MUCH.search(q.text):
        return None
    return company_replies(kb)["how_to_quote"]


def company_replies(kb: KnowledgeBase) -> dict[str, Reply]:
    """The answers about the company that do not depend on how it was asked."""
    facts = kb.facts
    phone, email = facts["phone"], facts["email"]
    licensed = _sentence(kb, "company.promises", "We are master licensed")
    qualified = _sentence(kb, "site.process", "Qualified people")
    written = "service.refrigeration.process"
    since = Reply(kb.by_id("company.since").lines[0], ("company.since",))
    steps = kb.by_id("site.process").lines
    return {
        "how_to_quote": Reply(
            f"Use the enquiry form at /inquire, or phone us on {phone}. "
            + _sentence(kb, "site.process", "Someone from our team")
            + " "
            + _sentence(kb, "company.promises", "You see the quote"),
            ("site.quote", "site.process"),
        ),
        "email": Reply(
            f"Our email address is {email}. You can also phone us on {phone}.",
            ("company.contact",),
        ),
        "whatsapp": Reply(
            f"This site doesn't list a WhatsApp number. Our phone number is {phone}, "
            f"and our email address is {email}.",
            ("company.contact",),
        ),
        "address": Reply(
            f"We are at {facts['address']}. {facts['everywhere']}",
            ("company.address", "company.areas"),
        ),
        "since": since,
        "who_for": since,
        "insured": Reply(licensed, ("company.promises",)),
        "qualified": Reply(
            f"{qualified} {licensed}", ("site.process", "company.promises")
        ),
        "written": Reply(
            _sentence(kb, written, "You get a written quote")
            + f" To ask for one, use the enquiry form at /inquire or phone {phone}.",
            (written,),
        ),
        "tested": Reply(qualified, ("site.process",)),
        "process": Reply(" ".join(steps), ("site.process",)),
        # "What happens after I send the form?" starts at the second step.
        "process_sent": Reply(" ".join(steps[1:]), ("site.process",)),
        "safety": Reply(
            _sentence(kb, "company.promises", "Every installation"),
            ("company.promises",),
        ),
        "area": Reply(
            " ".join(kb.by_id("company.areas").lines)
            + " Tell me your town and I can check it.",
            ("company.areas",),
        ),
        "what_do": Reply(
            f"We do {_first_lower(facts['what_we_do'])} Ask me about any of them.",
            ("company.since",),
        ),
        "contact": Reply(
            f"You can phone us on {phone} or email {email}.", ("company.contact",)
        ),
    }


def _about_the_company(q: Question, kb: KnowledgeBase) -> Reply | None:
    topics, replies = _topics(q), company_replies(kb)

    if not topics:
        hours = _hours(q, kb)
        if hours is not None:
            return hours
    if _EMAIL.search(q.text):
        return replies["email"]
    if "whatsapp" in q.text:
        return replies["whatsapp"]
    if not topics and _ADDRESS.search(q.text):
        return replies["address"]
    if _SINCE.search(q.text):
        return replies["since"]
    if _INSURED.search(q.text):
        return replies["insured"]
    if _QUALIFIED.search(q.text):
        return replies["qualified"]
    if _WRITING.search(q.text):
        return replies["written"]
    if _TESTED.search(q.text):
        return replies["tested"]
    if _PROCESS.search(q.text):
        if topics:
            chunk = kb.by_id(f"{topics[0]}.process")
            return Reply(" ".join(chunk.lines), (chunk.id,))
        return replies["process_sent" if _SENT.search(q.text) else "process"]
    if topics:
        return None
    if _SAFETY.search(q.text):
        return replies["safety"]
    if _WHO_FOR.search(q.text):
        return replies["who_for"]
    if _AREA.search(q.text):
        return replies["area"]
    if _WHAT_DO.search(q.text):
        return replies["what_do"]
    if _CONTACT.search(q.text):
        return replies["contact"]
    return None


# --- the services -------------------------------------------------------------

#: What a question can be about, and the service it belongs to, in the site's
#: vocabulary (vocabulary.py). A question with none of these, and no other rule
#: here, is not answered.
_TOPICS: dict[str, tuple[str, ...]] = {
    stem(word): services
    for words, services in (
        (
            "coldroom fridge freezer refrigeration refrigerated chiller condenser "
            "condensing evaporator compressor refrigerant thermostat seal",
            ("service.refrigeration",),
        ),
        (
            "distributionboard wiring wire electrical electric electrician electricity "
            "certificate cert compliance sans earthleakage threephase plug socket light",
            ("service.electrical",),
        ),
        ("airconditioning ducted split", ("service.hvac",)),
        ("generator changeover loadshedding backup", ("service.backup-power",)),
        ("surge", ("service.electrical", "service.backup-power")),
        (
            "oven icemachine stove fryer microwave dishwasher mixer grill cooker",
            ("service.kitchen-equipment",),
        ),
        ("callout breakdown emergency", ("service.emergency",)),
        # Only the cold room list on the site mentions maintenance visits.
        ("maintenance maintain", ("service.refrigeration",)),
    )
    for word in words.split()
}
#: When a question names more than one, the first of these is what it is about.
_ORDER = (
    "service.backup-power",
    "service.kitchen-equipment",
    "service.hvac",
    "service.refrigeration",
    "service.electrical",
    "service.emergency",
)
#: Words that name a whole service, so they do not choose between its entries.
_NAMING = {
    "service.refrigeration": _stems(
        "coldroom fridge freezer chiller refrigeration refrigerated"
    ),
    "service.electrical": _stems("electrical electric electrician electricity"),
    "service.hvac": _stems("airconditioning"),
}
#: Everyday words for a kind of work that knowledge.py matches to the site's word.
_EVERYDAY = _stems(
    "fix fault broken maintain maintenance service fit build built replace upgrade "
    "fridge freezer chiller refrigerated wire electrician electric electricity "
    "certificate cert compliance loadshedding backup"
)
#: Why somebody needs a certificate. It does not change what the certificate is.
_CERTIFICATE_REASONS = _stems(
    "sell selling sold sale transfer buy buying insurance landlord tenant"
)
_SIZE = _rx(r"\b(what|which) size\b|\bhow (big|large)\b|\bsizing\b")
_PART = _rx(
    r"\bwhat (does|do|is|are)\b|\bwhat's\b|\bhow (does|do) (a|an|the|it|cold)\b",
    r"\b(explain|parts? of|inside)\b",
)


def _topics(q: Question) -> list[str]:
    ids = {service for t in q.content for service in _TOPICS.get(t, ())}
    return [service for service in _ORDER if service in ids]


def size_line(chunk: Chunk, kb: KnowledgeBase) -> tuple[str, str] | None:
    """What the site says about sizing one of these, and where it says it."""
    if chunk.id == "service.refrigeration":
        box = "coldroom.an-insulated-box"
        return _sentence(kb, box, "We size a new room"), box
    if chunk.id == "service.hvac":
        page = _site_question(kb, "what-size")
        return page.lines[0], page.id
    steps = kb.by_id(f"{chunk.id}.process")
    return next(((ln, steps.id) for ln in steps.lines if "recommend" in ln), None)


def front_page_answers(kb: KnowledgeBase) -> dict[str, Chunk]:
    """Questions the front page already answers, by what they are about."""
    return {
        "kitchen": _site_question(kb, "our-oven"),
        "emergency": _site_question(kb, "the-power"),
        "certificate": _site_question(kb, "who-can-test"),
        "loadshedding": _site_question(kb, "what-will-still-run"),
    }


def _said_about(chunk: Chunk, kb: KnowledgeBase) -> set[str]:
    """Every word the site uses about a service, on /services and the front page."""
    said: set[str] = set()
    for c in kb.chunks:
        if c.id.startswith(chunk.id) or (
            chunk.id == "service.refrigeration" and c.id.startswith("coldroom.")
        ):
            said |= set(tokenize(f"{c.title} {c.text}"))
    return said | {t for t in _EVERYDAY if expand({t}) & said}


def _about_a_service(q: Question, kb: KnowledgeBase, lead: bool = True) -> Reply | None:
    facts, topics = kb.facts, _topics(q)
    if not topics:
        return None
    chunk = kb.by_id(topics[0])
    quote = _for_a_quote(facts)

    # "the electrical and the aircon" names two services: say what we do in both.
    named = {_TOPICS[t][0] for t in q.content if len(_TOPICS.get(t, ())) == 1}
    both = [s for s in topics if s in named and s != "service.emergency"]
    if len(both) == 2 and re.search(r"\b(and|or)\b|[,&/]", q.text):
        text = " ".join(_overview(kb.by_id(s)) for s in both)
        return Reply(f"{text} {_if_not(facts)}", tuple(both))

    if _SIZE.search(q.text):
        size = size_line(chunk, kb)
        if size is not None:
            return Reply(f"{size[0]} {quote}", (size[1],))
    # What a part of a cold room does: the page's own explanation, by retrieval.
    if chunk.id == "service.refrigeration" and _PART.search(q.text) and not q.yes_no:
        part = kb.search(q.text, k=1, prefix="coldroom.")
        if part:
            return Reply(part[0].chunk.lines[0], (part[0].chunk.id,))

    content = set(q.content)
    if stem("certificate") in content:
        content -= _CERTIFICATE_REASONS
    covered = content <= _said_about(chunk, kb)
    body, sources = _service_body(q, content, chunk, kb)
    opening = "Yes. " if lead and covered and q.yes_no else ""
    return Reply(f"{opening}{body} {quote if covered else _if_not(facts)}", sources)


def summary_says(chunk: Chunk) -> set[str]:
    """The words the one-line description covers, if it is a sentence of its own."""
    if not chunk.summary.startswith("We "):
        return set()
    return expand(tokenize(chunk.summary)) | _EVERYDAY


def _service_body(
    q: Question, content: set[str], chunk: Chunk, kb: KnowledgeBase
) -> tuple[str, tuple[str, ...]]:
    # Where the front page already answers the question, use its answer.
    about = None
    if chunk.id == "service.kitchen-equipment":
        about = "kitchen"
    elif chunk.id == "service.emergency":
        about = "emergency"
    elif chunk.id == "service.electrical" and stem("certificate") in content:
        about = "certificate"
    elif stem("loadshedding") in content and stem("generator") not in content:
        about = "loadshedding"
    if about is not None:
        page = front_page_answers(kb)[about]
        return page.lines[0], (chunk.id, page.id)

    # Otherwise quote the entries of the service's list that the question touches.
    names = _NAMING.get(chunk.id, frozenset())
    wanted = expand(content - names) - names
    if re.search(r"\b(broken|broke|problems?|faulty?|stopped)\b", q.text):
        wanted.add(stem("repair"))
    matches = [len(wanted & set(tokenize(line))) for line in chunk.lines]
    in_one_line = content <= summary_says(chunk)
    if not any(matches) or in_one_line:
        return _overview(chunk), (chunk.id,)
    best = [ln for ln, n in zip(chunk.lines, matches) if n == max(matches)][:2]
    said = _framed(chunk, best)
    named = names & set(tokenize(said))
    if names and not named and (chunk.id != "service.electrical" or content & names):
        # "We do repairs: compressors, ..." has to say what is being repaired.
        said = f"For {_first_lower(chunk.title)}, {_first_lower(said)}"
    return said, (chunk.id,)
