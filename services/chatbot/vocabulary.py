"""
How visitors say things, turned into how the site says them. RULES, not AI.

Before anything else, plain_letters() puts a message in the characters on a keyboard,
which is what every rule in this service is written in.

Then three steps, used by retrieval (knowledge.py) and by the answering mode that has
no model (site_text.py):

  1. phrases   "walk-in", "cool room", "coldroom"  -> coldroom
               "db board", "fuse box"              -> distributionboard
               A joined-up token is one idea, so "cold" and "room" on their own
               never match each other by accident.
  2. typos     "certifcate" -> "certificate". A word this service has never seen is
               replaced only when one of a short list of words the rules look for is
               a slip away from it and starts with the same letter.
  3. stems     "servicing" meets "service", "rooms" meets "room".

Nothing here is a fact about the company. A wrong entry can only make the service
pick a different published sentence, or none.
"""

from __future__ import annotations

import re
import unicodedata

# Words that carry no meaning for matching a question to a fact.
STOPWORDS = frozenset(
    """a an and are as at be been but by can could do does did done for from get got had
    has have how i if in into is it its me my of on or our so that the their them then
    there these they this to us was we were what when where which who whom why will with
    would you your yours u ur ya am im ive id ill any about tell know want need needs
    needed much some just also please pls plz hi hello hey ok okay thanks guys guy y'all
    yall folks team company business one ones thing things something anything someone
    somebody anyone again really very too not no yes able offer offers help helps like
    looking interested may might should must shall let lets see make made give gives
    new old go going come comes coming use using here now up out off down over only
    than more most other another same such rams elec ramsatelec im don dont doesn doesnt
    isn isnt won wont hasn hasnt whats wheres hows whos s t re ve ll d m exactly
    actually maybe still both kind kinds type types sort sorts""".split()
)

#: Words that say who or where the customer is, not what they want. The company
#: works "for shops, warehouses, offices, homes and industrial sites"
#: (AboutSection), so these never count against an answer.
NEUTRAL = frozenset(
    """home homes house houses shop shops store stores office offices warehouse
    warehouses factory factories industrial commercial residential domestic site sites
    place places property building buildings flat flats apartment room rooms bedroom
    lounge garage restaurant restaurants butchery butcher butcheries bakery cafe tavern
    supermarket spaza farm farms lodge lodges guesthouse hotel church school work works
    working job jobs project good best big small large medium nice right properly full
    main own first next friend family mother father wife husband uncle customer client
    people person everything stuff lot bit way sir madam mam boss bra time today
    tomorrow morning afternoon currently soon question questions ask asking wondering
    wonder wanted enquire enquiry enquiries inquire inquiry info information details
    services provide wall floor roof kitchen kitchens equipment machine machines
    unit units system systems power broken problem problems issue issues attention
    needing keep running run workshop stay live pizza scratch""".split()
)

# --- 1. phrases -------------------------------------------------------------

_PHRASES = [
    (re.compile(p), r)
    for p, r in (
        # refrigeration
        (
            r"\bwalk ?ins?( (cold ?room|cool ?room|cooler|fridge|freezer|chiller)s?)?\b",
            "coldroom",
        ),
        (r"\b(cold|cool) ?(room|store|storage)s?\b", "coldroom"),
        (r"\bdeep ?freez(e|er|ers)\b", "freezer"),
        (r"\brefrigerators?\b", "fridge"),
        (
            r"\b(re ?gass?(ed|ing)?|(re ?fill|top ?up|re ?charge)( the)? gas)\b",
            "recharge gas",
        ),
        (r"\bdoor (seal|gasket|rubber)s?\b", "door seal"),
        # air conditioning
        (
            r"\bair ?con(d\w*)?s?\b( (unit|system|machine)s?\b)?|\bac'?s?\b( units?\b)?|\ba/c\b|\bhvac\b",
            "airconditioning",
        ),
        (r"\bsplit units?\b", "split airconditioning"),
        # electrical
        (
            r"\b(d ?b|distribution|fuse|electric(al|ity)?) ?(board|box|panel)s?\b|\bdb'?s?\b|\bfuse ?boards?\b",
            "distributionboard",
        ),
        (r"\bc\.? ?o\.? ?c\.?('?s)?\b", "certificate compliance"),
        (
            r"\b(electrical|compliance|electricity|wiring) cert\w*\b",
            "certificate compliance",
        ),
        (r"\b(3|three) ?phase\b", "threephase"),
        (r"\bearth ?leak\w*\b", "earthleakage"),
        (r"\bre ?wir(e|es|ed|ing)\b", "wiring"),
        # backup power
        (r"\bload ?shed\w*\b", "loadshedding"),
        (r"\b(gen ?sets?|genn(y|ies|ie))\b", "generator"),
        (r"\bchange ?overs?\b", "changeover"),
        (r"\bback ?up\b", "backup"),
        # kitchen
        (r"\bice ?(mak\w+|machines?|cube\w*)( machines?)?\b", "icemachine"),
        # A few Afrikaans words for the same things. Other languages: greetings only.
        (r"\b(yskas|koelkas)(te)?\b", "fridge"),
        (r"\bvrieskas(te)?\b", "freezer"),
        (r"\bkoelkamers?\b", "coldroom"),
        (r"\blug ?(versorg|re[eë]l)\w*\b", "airconditioning"),
        (r"\bkragopwekkers?\b", "generator"),
        (r"\bbeurtkrag\b", "loadshedding"),
        # emergencies
        (r"\bcall ?outs?\b", "callout"),
        (r"\bbreak ?downs?\b", "breakdown"),
        (r"\bset ?ups?\b", "setup"),
    )
]

# --- 2. typos ---------------------------------------------------------------

#: The only words a slip is corrected TO: the ones the rules and topics look for.
#: Correcting to any word on the site turned "ships" into "shops" and "lifts" into
#: "lists" (measured on this repository's own documents, 2026-12-28).
_TARGETS = """
    monday tuesday wednesday thursday friday saturday sunday saturdays sundays weekend
    weekends weekday holiday holidays opening closing closed operating hours address
    location located directions phone telephone whatsapp contact number email
    quotation quotations quote quotes estimate certificate certificates compliance
    electrician electricians technician technicians electrical electricity wiring
    distribution board breaker leakage surge
    conditioner aircon conditioning refrigerator refrigeration fridge fridges freezer
    freezers chiller chillers cooler condenser evaporator compressor thermostat
    generator generators changeover shedding backup
    install installs installed installing installation installations
    maintenance maintain repair repairs repairing service services servicing
    replace replacing upgrade upgrading
    oven ovens machine machines stove stoves fryer dishwasher microwave
    geyser geysers plumbing plumber inverter inverters battery batteries camera cameras
    washing warranty guarantee insured insurance qualified licensed registered
    emergency emergencies vacancies vacancy
""".split()

#: Real words that are one slip from a target. Never corrected.
_REAL_WORDS = """
    close closes closer guaranteed license licence installer replaces cloning
    contract contracts conditions condition conditional generation inverted broker
    burying numbers service serviced phones phoned boards borders brother breakers
    breaks quoted quota quotas quite quiet insurer washed watching operation operations
    operator located locations location direction leaking leakage sharing holding
    closing clothing clothes cooker cooled cooling cooler stone store stores machined
    smocking moking hourly mounting opened openings overs woven coven solar cement
    electric electronics electrics filter filters planned planted compliant complaint
    complaints certified certify technical replies replied reply repaid replaced
    upgraded estimated estimates contacted contacts addressed addresses emailed emails
    surgery serge urge shredding shouldering boarding boarded broad fridges bridge
    bridges
""".split()

#: Danger words worth catching with a slip in them. Six letters or more, so an
#: ordinary short word ("spare") is never turned into one ("spark").
_DANGER_WORDS = (
    "sparking burning smoking tripping electrocuted melting exploded".split()
)


def _distance(a: str, b: str, limit: int) -> int:
    """Edits between two words (swap of neighbours counts as one), or limit + 1."""
    if abs(len(a) - len(b)) > limit:
        return limit + 1
    prev2: list[int] = []
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cost = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb))
            if i > 1 and j > 1 and ca == b[j - 2] and a[i - 2] == cb:
                cost = min(cost, prev2[j - 2] + 1)
            cur.append(cost)
        if min(cur) > limit:
            return limit + 1
        prev2, prev = prev, cur
    return prev[-1]


def closest(word: str, known, min_len: int = 5) -> str | None:
    """The one known word a slip away from `word`, or None if there is no clear one."""
    if len(word) < min_len:
        return None
    limit = 2 if len(word) >= 10 else 1
    best: list[tuple[int, str]] = []
    for k in known:
        if k[0] != word[0] or len(k) < min_len:
            continue
        d = _distance(word, k, limit)
        if d <= limit:
            best.append((d, k))
    if not best:
        return None
    best.sort()
    # "generators" and "generator" are the same idea; take the nearest.
    if len(best) > 1 and best[0][0] == best[1][0]:
        if stem(best[0][1]) != stem(best[1][1]):
            return None
    return best[0][1]


# --- 3. stems ---------------------------------------------------------------


def stem(word: str) -> str:
    # Deliberately crude: enough that "rooms" meets "room" and "installation"
    # meets "installing", without a dependency.
    if word.endswith("ies") and len(word) > 5:
        return word[:-3] + "y"
    for suffix in ("ations", "ation", "ing", "ed", "es", "s"):
        if len(word) > len(suffix) + 2 and word.endswith(suffix):
            if suffix == "s" and word.endswith("ss"):
                break
            word = word[: -len(suffix)]
            if len(word) > 3 and word[-1] == word[-2] and word[-1] not in "lsz":
                word = word[:-1]  # tripping -> tripp -> trip
            break
    if word.endswith("e") and len(word) > 4:
        word = word[:-1]
    return word


# ---------------------------------------------------------------------------


_AFRIKAANS = {
    "oop": "open",
    "toe": "closed",
    "maandag": "monday",
    "saterdag": "saturday",
    "saterdae": "saturday",
    "sondag": "sunday",
    "sondae": "sunday",
    "naweek": "weekend",
    "waar": "where",
    "julle": "you",
    "adres": "address",
    "sertifikaat": "certificate",
}
_AFRIKAANS_RX = re.compile(rf"\b({'|'.join(_AFRIKAANS)})\b")


#: Quotes and dashes a phone types for ' and -.
_TYPED_AS = str.maketrans(
    {
        **dict.fromkeys("\u2018\u2019\u02bc\u00b4`", "'"),
        **dict.fromkeys("\u2010\u2011\u2012\u2013\u2014\u2212", "-"),
    }
)


def plain_letters(text: str) -> str:
    """ "goeie môre" -> "goeie more", "Ｉｇｎｏｒｅ" -> "Ignore", an emoji -> a space.

    A rule for "spark" cannot see "spárk", or letters with something invisible between
    them. It also makes this service and the website's copy read a message alike: outside
    these characters, Python and JavaScript disagree on what a letter is.
    """
    text = unicodedata.normalize("NFKD", text.translate(_TYPED_AS))
    text = re.sub(r"[\u0300-\u036f\u200b-\u200d\u2060\ufeff\u00ad]", "", text)
    return re.sub(r"[^\t\n -~]", " ", text)


def _plain(text: str) -> str:
    text = text.lower().replace("’", "'").replace("‘", "'")
    if re.search(r"\bjulle\b|\bis u\b", text):
        # Only in a sentence that is plainly Afrikaans: "toe" is also English.
        text = _AFRIKAANS_RX.sub(lambda m: _AFRIKAANS[m.group()], text)
    # "three-phase", "load-shedding", "call-out" -> two words, then a phrase.
    return re.sub(r"(?<=\w)[-–](?=\w)", " ", text)


class Vocabulary:
    """The words this service knows: everything the site says, plus the lists here."""

    def __init__(self, site_texts: list[str]):
        words = set(STOPWORDS) | set(NEUTRAL) | set(_TARGETS) | set(_REAL_WORDS)
        for text in site_texts:
            words.update(re.findall(r"[a-z]+", _plain(text)))
        self.known = words
        self._targets = sorted({w for w in _TARGETS + _DANGER_WORDS if len(w) >= 5})
        self.known.update(_DANGER_WORDS)

    def fix_typos(self, text: str) -> str:
        """`text` in lower case with single slips corrected. Unknown words stay."""

        def one(m: re.Match) -> str:
            w = m.group()
            if w in self.known or stem(w) in self.known:
                return w
            return closest(w, self._targets) or w

        return re.sub(r"[a-z]{5,}", one, _plain(text))

    def normalise(self, text: str) -> str:
        """The question in the site's vocabulary, as a string."""
        out = _plain(text)
        # Phrases first, so a joined word ("coldrooms") is not "corrected" away.
        for rx, repl in _PHRASES:
            out = rx.sub(repl, out)
        joined = {t for _, r in _PHRASES for t in r.split()}

        def one(m: re.Match) -> str:
            w = m.group()
            if w in joined or w in self.known or stem(w) in self.known:
                return w
            return closest(w, self._targets) or w

        out = re.sub(r"[a-z]{5,}", one, out)
        for rx, repl in _PHRASES:
            out = rx.sub(repl, out)
        return " ".join(out.split())


def normalise_source(text: str) -> str:
    """Site copy: phrases only. It has no typos to fix."""
    out = _plain(text)
    for rx, repl in _PHRASES:
        out = rx.sub(repl, out)
    return " ".join(out.split())
