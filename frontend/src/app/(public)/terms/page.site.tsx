import LegalPage, { type Part } from "@/components/layout/LegalPage";
import { ADDRESS_LINES, EMAIL, PHONE_DISPLAY } from "@/lib/company";
import { shareAs } from "@/lib/share";

/**
 * Terms of use. THE COMPANY MUST READ THIS BEFORE IT IS PUBLISHED. It covers the site only:
 * the terms of a job belong in the written quote.
 */
export const metadata = {
  title: "Terms of use",
  description: "What the Rams @Elec website is for, and what it is not.",
  alternates: { canonical: "/terms" },
  ...shareAs("home", "Terms of use: Rams @Elec"),
};

const PARTS: Part[] = [
  {
    id: "site",
    title: "What this site is for",
    body: (
      <>
        <p>It tells you what Rams @Elec does, where we work, and how to reach us.</p>
        <p>
          It is run by Rams @Elec, {ADDRESS_LINES.join(", ")}. Phone {PHONE_DISPLAY} or write to{" "}
          {EMAIL}.
        </p>
        <p>
          Nothing here is a quote or an offer. We agree a job with you when you accept a written quote
          from us, and what that quote says is what counts.
        </p>
      </>
    ),
  },
  {
    id: "information",
    title: "The information on it",
    body: (
      <p>
        We try to keep it right and up to date. If something matters to a decision you are making,
        check with us first. The chat gives automatic answers from the words on this site, and it can
        misunderstand a question.
      </p>
    ),
  },
  {
    id: "safety",
    title: "Your safety",
    body: (
      <p>
        Nothing on this site is an instruction for doing electrical, gas or refrigeration work. Leave
        that to a qualified person. If there is a fire or anyone is hurt, call the emergency services
        first: 10177 from any phone, or 112 from a cellphone.
      </p>
    ),
  },
  {
    id: "pictures",
    title: "Pictures, names and marks",
    body: (
      <p>
        The models and photographs show the kinds of equipment and work we do. They are not pictures
        of a customer’s site or of a particular make. The Rams @Elec name and logo are ours; please
        ask before you use them.
      </p>
    ),
  },
  {
    id: "links",
    title: "Links to other sites",
    body: <p>Some pages link to a government office or another official source. We do not run those sites.</p>,
  },
  {
    id: "law",
    title: "The law",
    body: (
      <p>
        South African law applies. Nothing on this page takes away a right you have under the Consumer
        Protection Act or any other law.
      </p>
    ),
  },
];

export default function TermsPage() {
  return (
    <LegalPage
      title="Terms of use"
      intro="These are about the website. The terms of a job are in the written quote you get from us."
      trail={[{ name: "Terms of use", href: "/terms" }]}
      updated="28 December 2026"
      parts={PARTS}
    />
  );
}
