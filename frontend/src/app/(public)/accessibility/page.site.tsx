import LegalPage, { type Part } from "@/components/layout/LegalPage";
import { EMAIL, EMAIL_HREF, PHONE_DISPLAY, PHONE_HREF } from "@/lib/company";
import { shareAs } from "@/lib/share";

/** Only what has been built and checked is listed. No outside audit has been done, and it says so. */
export const metadata = {
  title: "Accessibility",
  description: "How the Rams @Elec website is built so that everybody can use it, and what to do if it fails you.",
  alternates: { canonical: "/accessibility" },
  ...shareAs("home", "Accessibility: Rams @Elec"),
};

const PARTS: Part[] = [
  {
    id: "expect",
    title: "What you can expect",
    body: (
      <ul>
        <li>Everything works with a keyboard, and you can see where you are.</li>
        <li>Text stands out clearly from what is behind it, and you can enlarge it.</li>
        <li>Pictures that say something are described in words.</li>
        <li>If your device is set to reduce motion, the moving pictures stand still.</li>
        <li>The photo slideshow has a pause button.</li>
        <li>The pages can be read and the phone number works even if scripts are switched off.</li>
      </ul>
    ),
  },
  {
    id: "standard",
    title: "The standard we work to",
    body: (
      <p>
        We build to level AA of the Web Content Accessibility Guidelines, version 2.2. We have checked
        the site ourselves. Nobody outside the company has audited it.
      </p>
    ),
  },
  {
    id: "help",
    title: "If something does not work for you",
    body: (
      <p>
        Please tell us, and say what you were trying to do. Phone{" "}
        <a href={PHONE_HREF} className="link">
          {PHONE_DISPLAY}
        </a>{" "}
        or write to{" "}
        <a href={EMAIL_HREF} className="link">
          {EMAIL}
        </a>
        . Anything you can do on this site you can also do over the phone.
      </p>
    ),
  },
];

export default function AccessibilityPage() {
  return (
    <LegalPage
      title="Accessibility"
      intro="This site is for everybody who needs an electrician or a cold room fixed."
      trail={[{ name: "Accessibility", href: "/accessibility" }]}
      updated="28 December 2026"
      parts={PARTS}
    />
  );
}
