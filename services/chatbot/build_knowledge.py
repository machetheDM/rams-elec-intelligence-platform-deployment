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
out of the two files the site renders from:

  frontend/src/lib/company.ts   contact details, hours, areas, SINCE
  frontend/src/lib/services.ts  services, scope, how a job runs

plus any real document the owner supplies under `knowledge_base/owner_docs/`
(see the README there; empty today).

The output, `knowledge_base/site_knowledge.json`, is committed so a reviewer can
read exactly what the bot knows in one file. `test_knowledge.py` re-runs this
extraction and fails if the JSON no longer matches the TypeScript — so changing
the phone number in company.ts without rebuilding fails CI instead of leaving
the bot quoting the old one.

The TypeScript is parsed, not executed. Both files are plain `export const`
declarations of strings, numbers and literal arrays/objects, which convert to
JSON with two mechanical rewrites (quote the keys, drop trailing commas). If a
future edit makes that impossible, extraction raises — it never guesses.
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
INQUIRE_PAGE = (
    REPO_ROOT / "frontend" / "src" / "app" / "(public)" / "inquire" / "page.site.tsx"
)
OWNER_DOCS_DIR = SERVICE_DIR / "knowledge_base" / "owner_docs"
OUTPUT = SERVICE_DIR / "knowledge_base" / "site_knowledge.json"

COMPANY_REF = "frontend/src/lib/company.ts"
SERVICES_REF = "frontend/src/lib/services.ts"
INQUIRE_REF = "frontend/src/app/(public)/inquire/page.site.tsx"


class ExtractionError(RuntimeError):
    """A source file no longer has the shape this parser understands."""


# ---------------------------------------------------------------------------
# TypeScript literal -> Python value
# ---------------------------------------------------------------------------


def _strip_comments(src: str) -> str:
    # Block comments, then line comments that are not inside a string. The
    # sources keep `//` out of string values (checked: no URLs in either file),
    # so a line comment is anything from `//` to end of line outside quotes.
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
    """Return the literal assigned to `export const <name>`, up to its `;`."""
    match = re.search(
        rf"export const {re.escape(name)}\b[^=]*=\s*", src
    )  # type annotation, if any, sits between the name and `=`
    if not match:
        raise ExtractionError(f"`export const {name}` not found")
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
    raise ExtractionError(f"`export const {name}` has no terminating `;`")


def _ts_literal(body: str, name: str):
    if body.startswith("`"):
        raise ExtractionError(
            f"{name} is a template literal; derive it, do not read it"
        )
    as_json = re.sub(r"([{,]\s*)([A-Za-z_]\w*)\s*:", r'\1"\2":', body)
    as_json = re.sub(r",(\s*[\]}])", r"\1", as_json)
    try:
        return json.loads(as_json)
    except json.JSONDecodeError as exc:
        raise ExtractionError(f"{name} is not a plain literal: {exc}") from exc


def read_constants(path: Path, names: list[str]) -> dict:
    src = _strip_comments(path.read_text(encoding="utf-8"))
    return {n: _ts_literal(_declaration_body(src, n), n) for n in names}


# ---------------------------------------------------------------------------
# Chunks — one per fact a visitor might ask about
# ---------------------------------------------------------------------------


def _chunk(id_: str, title: str, text: str, ref: str, **extra) -> dict:
    chunk = {"id": id_, "title": title, "text": text, "ref": ref}
    chunk.update(extra)
    return chunk


def company_chunks(c: dict) -> list[dict]:
    hours = "; ".join(f"{h['days']}: {h['time']}" for h in c["HOURS_LINES"])
    address = ", ".join(c["ADDRESS_LINES"])
    return [
        _chunk(
            "company.contact",
            "Contact details",
            f"Phone Rams @Elec on {c['PHONE_DISPLAY']}. " f"Email: {c['EMAIL']}.",
            f"{COMPANY_REF} (PHONE_DISPLAY, EMAIL)",
        ),
        _chunk(
            "company.hours",
            "Opening hours",
            f"Opening hours — {hours}.",
            f"{COMPANY_REF} (HOURS_LINES)",
        ),
        _chunk(
            "company.areas",
            "Where we work",
            f"Rams @Elec works in {c['AREAS']}. The base is {c['BASE']}. "
            f"Address: {address}.",
            f"{COMPANY_REF} (AREAS, BASE, ADDRESS_LINES)",
        ),
        _chunk(
            "company.since",
            "About the company",
            f"Rams @Elec says it started in {c['SINCE']}. What we do: {c['WHAT_WE_DO']}",
            f"{COMPANY_REF} (SINCE, WHAT_WE_DO)",
        ),
    ]


def service_chunks(groups: list[dict]) -> list[dict]:
    chunks = []
    for g in groups:
        includes = "; ".join(g["includes"])
        chunks.append(
            _chunk(
                f"service.{g['id']}",
                g["title"],
                f"{g['title']}: {g['summary']} What you can ask for: {includes}.",
                f"{SERVICES_REF} (SERVICE_GROUPS id={g['id']})",
            )
        )
        steps = " ".join(f"{i}. {s}" for i, s in enumerate(g["howItRuns"], 1))
        chunks.append(
            _chunk(
                f"service.{g['id']}.process",
                f"{g['title']}: how a job runs",
                f"{g['title']} — how a job runs: {steps}",
                f"{SERVICES_REF} (SERVICE_GROUPS id={g['id']} howItRuns)",
                # CLAUDE.md: howItRuns is drafted process copy awaiting the
                # owner's confirmation. It is published on /services, so the
                # bot may repeat it — but the flag travels with it.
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
    chunks = (
        company_chunks(company)
        + service_chunks(services)
        + site_chunks(company)
        + owner_doc_chunks()
    )
    return {
        "_generated_by": "services/chatbot/build_knowledge.py — do not edit by hand",
        "facts": {
            # Used by the fixed (rule-based) replies, so even a reply the model
            # never sees carries the number from company.ts, not a typed copy.
            "phone": company["PHONE_DISPLAY"],
            "email": company["EMAIL"],
            "emergency_summary": next(
                g["summary"] for g in services if g["id"] == "emergency"
            ),
        },
        "chunks": chunks,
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
