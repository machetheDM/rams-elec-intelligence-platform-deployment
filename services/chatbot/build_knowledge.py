"""
Build the chatbot's knowledge base from the company's VERIFIED sources only.

    py -3.14 services/chatbot/build_knowledge.py          # rewrite the JSON
    py -3.14 services/chatbot/build_knowledge.py --check  # exit 1 if it drifted

WHY THIS FILE EXISTS
--------------------
The knowledge base this replaces (`embed_knowledge_base.py`, deleted in the same
change) was hand-written inside the service: more than twenty price ranges
("Cost: R3,500 - R15,000"), "24/7 response" promises and maintenance intervals,
none of them with a source. The same figures had already been removed from the
website for that reason. A chatbot reading them back to customers would have
reintroduced every one.

So the chatbot now knows only what the website itself publishes, read straight
out of the files the site renders from:

  frontend/src/lib/company.ts    contact details, address, hours, SINCE
  frontend/src/lib/services.ts   services, scope, how a job runs
  frontend/src/lib/areas.ts      the towns, by district
  frontend/src/lib/questions.ts  the questions and answers
  frontend/src/content/places.json  which province a place is in (geography, not a claim)
  frontend/src/components/home/
    AreaSection.tsx              "every town in Limpopo", "Pretoria only"
    AboutSection.tsx             what the company promises, who it works for
    ColdRoomSection.tsx          what each part of a cold room does
    ProcessSection.tsx           how a job goes, step by step

plus any real document the owner supplies under `knowledge_base/owner_docs/`
(see the README there; empty today).

The output, `knowledge_base/site_knowledge.json`, is committed so a reviewer can
read exactly what the bot knows in one file. `test_knowledge.py` re-runs this
extraction and fails if the JSON no longer matches the TypeScript — so changing
the phone number in company.ts without rebuilding fails CI instead of leaving
the bot quoting the old one.

The TypeScript is parsed, not executed. The lib files are plain `const`
declarations of strings, numbers and literal arrays/objects, which convert to
JSON with two mechanical rewrites (quote the keys, drop trailing commas). Where
an array in a component also holds JSX, only its plain string fields are read,
and every entry must have all of them. A sentence that lives in JSX is found by
its opening words. If a future edit makes any of that impossible, extraction
raises. It never guesses, and no sentence is retyped here.

WHAT A CHUNK HOLDS
------------------
  text    everything the fact says; what retrieval searches and the model sees
  lines   the same words as separate quotable pieces, for the answering mode
          that has no model (site_text.py)
  summary the service's own one-line description
  keywords  other words for the same thing: searched, never quoted or shown
  frame   words put in front of a line that is a list entry rather than a
          sentence: "New cold room installations" -> "We do new cold room ..."
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SERVICE_DIR = Path(__file__).resolve().parent
REPO_ROOT = SERVICE_DIR.parent.parent
COMPANY_TS = REPO_ROOT / "frontend" / "src" / "lib" / "company.ts"
SERVICES_TS = REPO_ROOT / "frontend" / "src" / "lib" / "services.ts"
AREAS_TS = REPO_ROOT / "frontend" / "src" / "lib" / "areas.ts"
QUESTIONS_TS = REPO_ROOT / "frontend" / "src" / "lib" / "questions.ts"
PLACES_JSON = REPO_ROOT / "frontend" / "src" / "content" / "places.json"
HOME_DIR = REPO_ROOT / "frontend" / "src" / "components" / "home"
ABOUT_TSX = HOME_DIR / "AboutSection.tsx"
AREA_TSX = HOME_DIR / "AreaSection.tsx"
COLD_ROOM_TSX = HOME_DIR / "ColdRoomSection.tsx"
PROCESS_TSX = HOME_DIR / "ProcessSection.tsx"
INQUIRE_PAGE = (
    REPO_ROOT / "frontend" / "src" / "app" / "(public)" / "inquire" / "page.site.tsx"
)
OWNER_DOCS_DIR = SERVICE_DIR / "knowledge_base" / "owner_docs"
OUTPUT = SERVICE_DIR / "knowledge_base" / "site_knowledge.json"

COMPANY_REF = "frontend/src/lib/company.ts"
SERVICES_REF = "frontend/src/lib/services.ts"
AREAS_REF = "frontend/src/lib/areas.ts"
QUESTIONS_REF = "frontend/src/lib/questions.ts"
HOME_REF = "frontend/src/components/home"
INQUIRE_REF = "frontend/src/app/(public)/inquire/page.site.tsx"


class ExtractionError(RuntimeError):
    """A source file no longer has the shape this parser understands."""


# ---------------------------------------------------------------------------
# TypeScript literal -> Python value
# ---------------------------------------------------------------------------


def _strip_comments(src: str) -> str:
    # Block comments, then line comments that are not inside a string: a line
    # comment is anything from `//` to end of line outside double quotes.
    src = re.sub(r"/\*.*?\*/", "", src, flags=re.DOTALL)
    out_lines = []
    for line in src.splitlines():
        in_str = False
        cut = len(line)
        i = 0
        while i < len(line):
            ch = line[i]
            if ch == "\\" and in_str:
                i += 2
                continue
            if ch == '"':
                in_str = not in_str
            elif not in_str and line.startswith("//", i):
                cut = i
                break
            i += 1
        out_lines.append(line[:cut])
    return "\n".join(out_lines)


def _declaration_body(src: str, name: str) -> str:
    """Return the literal assigned to `const <name>`, up to its `;`."""
    match = re.search(
        rf"^(?:export )?const {re.escape(name)}\b[^=]*=\s*", src, flags=re.MULTILINE
    )  # type annotation, if any, sits between the name and `=`
    if not match:
        raise ExtractionError(f"`const {name}` not found")
    start = match.end()
    depth = 0
    in_str = False
    i = start
    while i < len(src):
        ch = src[i]
        if in_str:
            if ch == "\\":
                i += 2
                continue
            if ch == '"':
                in_str = False
        elif ch == '"':
            in_str = True
        elif ch in "[{(":
            depth += 1
        elif ch in "]})":
            depth -= 1
        elif ch == ";" and depth == 0:
            return src[start:i].strip()
        i += 1
    raise ExtractionError(f"`const {name}` has no terminating `;`")


def _ts_literal(body: str, name: str):
    if body.startswith("`"):
        raise ExtractionError(
            f"{name} is a template literal; derive it, do not read it"
        )
    # Rewrite only what is outside a string, so "Repairs, note: ..." in the copy
    # is never mistaken for a key.
    parts = re.split(r'("(?:\\.|[^"\\])*")', body)
    for i in range(0, len(parts), 2):
        parts[i] = re.sub(r"([{,]\s*)([A-Za-z_]\w*)\s*:", r'\1"\2":', parts[i])
    as_json = "".join(parts)
    as_json = re.sub(r",(\s*[\]}])", r"\1", as_json)
    try:
        return json.loads(as_json)
    except json.JSONDecodeError as exc:
        raise ExtractionError(f"{name} is not a plain literal: {exc}") from exc


def read_constants(path: Path, names: list[str]) -> dict:
    src = _strip_comments(path.read_text(encoding="utf-8"))
    return {n: _ts_literal(_declaration_body(src, n), n) for n in names}


def read_string_fields(path: Path, name: str, fields: tuple[str, ...]) -> list[dict]:
    """The plain string fields of each object in `const <name> = [...]`.

    For arrays whose objects also hold JSX (`art: <Art .../>`), which is not a
    literal. Each top-level object must have every field exactly once, written as
    a double-quoted string, or this raises.
    """
    body = _declaration_body(_strip_comments(path.read_text(encoding="utf-8")), name)
    if not (body.startswith("[") and body.endswith("]")):
        raise ExtractionError(f"{name} in {path.name} is not an array")
    objects, depth, start, in_str = [], 0, None, False
    i = 1
    while i < len(body) - 1:
        ch = body[i]
        if in_str:
            if ch == "\\":
                i += 1
            elif ch == '"':
                in_str = False
        elif ch == '"':
            in_str = True
        elif ch in "[{(":
            if depth == 0 and ch == "{":
                start = i
            depth += 1
        elif ch in "]})":
            depth -= 1
            if depth == 0 and start is not None:
                objects.append(body[start : i + 1])
                start = None
        i += 1
    rows = []
    for obj in objects:
        row = {}
        for field in fields:
            found = re.findall(
                rf'(?:^\{{|,)\s*{field}:\s*("(?:\\.|[^"\\])*")', obj, flags=re.MULTILINE
            )
            if len(found) != 1:
                raise ExtractionError(
                    f"{name} in {path.name}: expected one string `{field}`, "
                    f"found {len(found)}"
                )
            row[field] = json.loads(found[0])
        rows.append(row)
    if not rows:
        raise ExtractionError(f"{name} in {path.name} has no entries")
    return rows


def read_sentence(path: Path, opening: str, values: dict | None = None) -> str:
    """The text of the JSX element that starts with `opening`.

    `values` fills the `{NAME}` expressions the sentence contains. Any other
    expression raises, because this cannot know what it would render.
    """
    src = _strip_comments(path.read_text(encoding="utf-8"))
    found = re.findall(rf">\s*({re.escape(opening)}[^<]*)<", src)
    if len(found) != 1:
        raise ExtractionError(
            f"{path.name}: expected one element starting {opening!r}, found {len(found)}"
        )
    text = found[0].replace('{" "}', " ")
    for name, value in (values or {}).items():
        text = text.replace("{" + name + "}", str(value))
    if "{" in text:
        raise ExtractionError(f"{path.name}: unknown expression in {text!r}")
    return " ".join(text.split())


# ---------------------------------------------------------------------------
# Chunks — one per fact a visitor might ask about
# ---------------------------------------------------------------------------


def _chunk(
    id_: str, title: str, text: str, ref: str, lines: list[str] | None = None, **extra
) -> dict:
    chunk = {"id": id_, "title": title, "text": text, "ref": ref}
    chunk["lines"] = lines if lines is not None else [text]
    chunk.update(extra)
    return chunk


def _in_words(items: list[str]) -> str:
    """ "a, b and c" — the same as inWords in areas.ts."""
    return items[0] if len(items) == 1 else f"{', '.join(items[:-1])} and {items[-1]}"


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def company_chunks(c: dict, about: dict) -> list[dict]:
    hours = "; ".join(f"{h['days']}: {h['time']}" for h in c["HOURS_LINES"])
    address = ", ".join(c["ADDRESS_LINES"])
    return [
        _chunk(
            "company.contact",
            "Contact details",
            f"Phone Rams @Elec on {c['PHONE_DISPLAY']}. Email: {c['EMAIL']}.",
            f"{COMPANY_REF} (PHONE_DISPLAY, EMAIL)",
        ),
        _chunk(
            "company.hours",
            "Opening hours",
            f"Opening hours: {hours}.",
            f"{COMPANY_REF} (HOURS_LINES)",
        ),
        _chunk(
            "company.address",
            "Where to find us",
            f"The base is {c['BASE']}. Address: {address}.",
            f"{COMPANY_REF} (BASE, ADDRESS_LINES)",
        ),
        _chunk(
            "company.since",
            "About the company",
            f"{about['history']} What we do: {c['WHAT_WE_DO']}",
            f"{HOME_REF}/AboutSection.tsx; {COMPANY_REF} (AREAS, SINCE, WHAT_WE_DO)",
            lines=[about["history"]],
            keywords=["started", "founded", "established", "services"],
        ),
        _chunk(
            "company.promises",
            "What you can hold us to",
            " ".join(about["promises"]),
            f"{HOME_REF}/AboutSection.tsx (PROMISES)",
            lines=about["promises"],
        ),
    ]


def area_chunks(areas: list[dict], sentences: dict) -> list[dict]:
    chunks = [
        _chunk(
            "company.areas",
            "Where we work",
            f"{sentences['everywhere']} {sentences['pretoria']} "
            f"{sentences['not_named']}",
            f"{HOME_REF}/AboutSection.tsx; {HOME_REF}/AreaSection.tsx",
            lines=[sentences["everywhere"], sentences["pretoria"]],
        )
    ]
    for a in areas:
        towns = _in_words(a["towns"])
        chunks.append(
            _chunk(
                f"areas.{a['id']}",
                f"Where we work: {a['title']}",
                f"Towns we work in, {a['title']}: {towns}.",
                f"{AREAS_REF} (AREAS_SERVED id={a['id']})",
                lines=[f"{a['title']}: {towns}."],
            )
        )
    return chunks


#: Service groups whose `includes` name a kind of work, so "We do <entry>" is a
#: sentence. The others list machines or faults ("Ice machines", "Burning smells")
#: and are quoted by their summary instead.
FRAMED_GROUPS = {"refrigeration", "electrical", "hvac", "backup-power"}


def service_chunks(groups: list[dict]) -> list[dict]:
    chunks = []
    for g in groups:
        includes = "; ".join(g["includes"])
        framed = g["id"] in FRAMED_GROUPS
        chunks.append(
            _chunk(
                f"service.{g['id']}",
                g["title"],
                f"{g['title']}: {g['summary']} What you can ask for: {includes}.",
                f"{SERVICES_REF} (SERVICE_GROUPS id={g['id']})",
                lines=g["includes"] if framed else [f"{g['title']}: {g['summary']}"],
                summary=g["summary"],
                **({"frame": "We do"} if framed else {}),
            )
        )
        steps = " ".join(f"{i}. {s}" for i, s in enumerate(g["howItRuns"], 1))
        chunks.append(
            _chunk(
                f"service.{g['id']}.process",
                f"{g['title']}: how a job runs",
                f"{g['title']}, how a job runs: {steps}",
                f"{SERVICES_REF} (SERVICE_GROUPS id={g['id']} howItRuns)",
                lines=g["howItRuns"],
                # CLAUDE.md: howItRuns is drafted process copy awaiting the
                # owner's confirmation. It is published on /services, so the
                # bot may repeat it — but the flag travels with it.
                status="draft-published-awaiting-owner-confirmation",
            )
        )
    return chunks


def home_chunks(questions: list[dict], cold_room: list[dict], process: list[dict]):
    """The site's explanations: questions, the cold room, how a job goes."""
    chunks = []
    for q in questions:
        chunks.append(
            _chunk(
                f"question.{_slug(q['question'])[:40].strip('-')}",
                "Questions people phone us with",
                f"{q['question']} {q['answer']}",
                f"{QUESTIONS_REF} (QUESTIONS id={q['id']})",
                # "Yes." answers the site's question, not necessarily the visitor's.
                lines=[re.sub(r"^Yes\.\s+", "", q["answer"])],
            )
        )
    for part in cold_room:
        chunks.append(
            _chunk(
                f"coldroom.{_slug(part['title'])}",
                f"Inside a cold room: {part['title'][0].lower()}{part['title'][1:]}",
                f"Inside a cold room. {part['title']}: {part['body']}",
                f"{HOME_REF}/ColdRoomSection.tsx (STEPS)",
                lines=[f"{part['title']}: {part['body']}"],
                # The parts of the model drawn at that step ("condensing_unit").
                # Searched, never shown: the copy says "the unit that throws the
                # heat away", a visitor may say "condensing unit".
                keywords=[p.replace("_", " ") for p in part["parts"]],
            )
        )
    steps = " ".join(
        f"{i}. {p['title']}: {p['body']}" for i, p in enumerate(process, 1)
    )
    chunks.append(
        _chunk(
            "site.process",
            "How a job goes",
            f"How a job goes: {steps}",
            f"{HOME_REF}/ProcessSection.tsx (STEPS)",
            lines=[f"{p['title']}. {p['body']}" for p in process],
            status="draft-published-awaiting-owner-confirmation",
        )
    )
    return chunks


def site_chunks(c: dict) -> list[dict]:
    """Facts about the website itself, each proven by a file that exists."""
    if not INQUIRE_PAGE.exists():
        raise ExtractionError(f"{INQUIRE_REF} is gone; the quote fact would be false")
    return [
        _chunk(
            "site.quote",
            "Getting a quote",
            "Prices are not published: you get a written quote for the job. To ask "
            f"for one, use the enquiry form at /inquire, or phone {c['PHONE_DISPLAY']}. "
            "Emergencies are handled by phone, not by the online form.",
            f"{INQUIRE_REF}; {SERVICES_REF} (emergency howItRuns)",
        ),
    ]


def owner_doc_chunks() -> list[dict]:
    """Real company documents the owner supplied. Each must name its source."""
    chunks = []
    if not OWNER_DOCS_DIR.exists():
        return chunks
    for path in sorted(OWNER_DOCS_DIR.glob("*.md")):
        if path.name.lower() == "readme.md":
            continue
        text = path.read_text(encoding="utf-8")
        head = re.match(r"\s*source:\s*(.+)", text, flags=re.IGNORECASE)
        if not head:
            raise ExtractionError(
                f"{path.name}: first line must be `source: <who supplied it, when>`"
            )
        body = text[head.end() :]
        for n, section in enumerate(re.split(r"\n(?=## )", body)):
            section = section.strip()
            if not section:
                continue
            title_match = re.match(r"##\s+(.+)", section)
            title = title_match.group(1).strip() if title_match else path.stem
            content = section[title_match.end() :].strip() if title_match else section
            chunks.append(
                _chunk(
                    f"owner.{path.stem}.{n}",
                    title,
                    " ".join(content.split()),
                    f"services/chatbot/knowledge_base/owner_docs/{path.name} "
                    f"(source: {head.group(1).strip()})",
                )
            )
    return chunks


def build() -> dict:
    company = read_constants(
        COMPANY_TS,
        [
            "PHONE_DISPLAY",
            "EMAIL",
            "AREAS",
            "BASE",
            "ADDRESS_LINES",
            "HOURS_LINES",
            "SINCE",
            "WHAT_WE_DO",
        ],
    )
    services = read_constants(SERVICES_TS, ["SERVICE_GROUPS"])["SERVICE_GROUPS"]
    if not services:
        raise ExtractionError("SERVICE_GROUPS is empty")
    areas = read_constants(AREAS_TS, ["AREAS_SERVED"])["AREAS_SERVED"]
    if not areas or not all(a["towns"] for a in areas):
        raise ExtractionError("AREAS_SERVED is empty, or a district has no towns")
    about = {
        "history": read_sentence(ABOUT_TSX, "Rams @Elec has installed", company),
        "promises": read_constants(ABOUT_TSX, ["PROMISES"])["PROMISES"],
    }
    area_steps = _strip_comments(AREA_TSX.read_text(encoding="utf-8"))
    pretoria = re.findall(r'title: "Pretoria",\s*body: ("[^"]+")', area_steps)
    if len(pretoria) != 1:
        raise ExtractionError("AreaSection.tsx no longer has one Pretoria step")
    sentences = {
        # "We are based in Polokwane Mankweng." comes first in that paragraph.
        "everywhere": read_sentence(ABOUT_TSX, "We are based in").split(". ", 1)[1],
        "pretoria": json.loads(pretoria[0]),
        "not_named": read_sentence(AREA_TSX, "Is your town in Limpopo"),
    }
    chunks = (
        company_chunks(company, about)
        + area_chunks(areas, sentences)
        + service_chunks(services)
        + home_chunks(
            read_constants(QUESTIONS_TS, ["QUESTIONS"])["QUESTIONS"],
            read_constants(COLD_ROOM_TSX, ["STEPS"])["STEPS"],
            read_string_fields(PROCESS_TSX, "STEPS", ("title", "body")),
        )
        + site_chunks(company)
        + owner_doc_chunks()
    )
    return {
        "_generated_by": "services/chatbot/build_knowledge.py — do not edit by hand",
        "facts": {
            # Used by the replies that code writes, so even a reply the model
            # never sees carries the number from company.ts, not a typed copy.
            "phone": company["PHONE_DISPLAY"],
            "email": company["EMAIL"],
            "address": ", ".join(company["ADDRESS_LINES"]),
            "base": company["BASE"],
            "hours": company["HOURS_LINES"],
            "what_we_do": company["WHAT_WE_DO"],
            "everywhere": sentences["everywhere"],
            "pretoria_only": sentences["pretoria"],
            "towns": [t for a in areas for t in a["towns"]],
            "emergency_summary": next(
                g["summary"] for g in services if g["id"] == "emergency"
            ),
        },
        "chunks": chunks,
        "places": json.loads(PLACES_JSON.read_text(encoding="utf-8")),
    }


def normalise(text: str) -> str:
    """Compare content, not line endings: core.autocrlf=true on the dev machine
    checks this file out with CRLF, which is not drift."""
    return text.replace("\r\n", "\n")


def render(kb: dict) -> str:
    return json.dumps(kb, indent=2, ensure_ascii=False) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument(
        "--check", action="store_true", help="fail if the JSON is stale"
    )
    args = parser.parse_args()
    fresh = render(build())
    if args.check:
        current = OUTPUT.read_text(encoding="utf-8") if OUTPUT.exists() else ""
        if normalise(current) != fresh:
            print(f"{OUTPUT.relative_to(REPO_ROOT)} is stale — run build_knowledge.py")
            return 1
        print("knowledge base matches its sources")
        return 0
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(fresh, encoding="utf-8", newline="\n")
    print(
        f"wrote {OUTPUT.relative_to(REPO_ROOT)} ({len(json.loads(fresh)['chunks'])} chunks)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
