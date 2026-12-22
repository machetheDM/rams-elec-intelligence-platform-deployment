# Owner-supplied documents

Empty on purpose. The chatbot answers only from the website's own sources
(`frontend/src/lib/company.ts`, `frontend/src/lib/services.ts`) and from real
company documents placed here **by the owner**.

To add one:

1. Save it as Markdown, one `## Heading` per topic.
2. The first line must say where it came from, for example
   `source: rate card emailed by the owner, 2027-01-15`.
   `build_knowledge.py` refuses a file without it.
3. Run `py -3.14 services/chatbot/build_knowledge.py` and commit the JSON.
4. Read the diff of `site_knowledge.json`: that is exactly what the bot will say.

Never write a document here yourself, summarise one from memory, or paste
content from another company's site. A price list added here would also need
the price rules in `guardrails.py` relaxed on purpose — they refuse every price
question today, because no price is sourced.
