import Art from "@/components/art/Art";
import EnquiryForm from "@/components/inquiry/EnquiryForm";
import Breadcrumbs from "@/components/layout/Breadcrumbs";
import { shareAs } from "@/lib/share";
import { AREAS, HOURS_LINES, PHONE_DISPLAY, PHONE_HREF } from "@/lib/company";

/**
 * Public enquiry page.
 *
 * Uses EnquiryForm, which posts to the Manager app's public enquiry endpoint.
 * It deliberately does NOT use InquiryForm (the AI triage estimator): that
 * form needs a same-origin route handler to hold the triage service's API
 * key, and the public build is a static export with no server to run one.
 *
 * The copy changed with it. The previous version promised an instant AI cost
 * estimate "in seconds"; what actually happens now is that a person reads the
 * enquiry and phones back. Leaving the old wording would have been a claim the
 * site could not keep — see the honesty principle in CLAUDE.md.
 */

export const metadata = {
  // The root layout's title template appends " | Rams @Elec"; adding it here too
  // produced "Request a quote | Rams @Elec | Rams @Elec".
  title: "Request a quote",
  alternates: { canonical: "/inquire" },
  ...shareAs("inquire", "Ask Rams @Elec for a quote"),
  description:
    "Tell us what needs fixing and we will come back to you with a quote. Electrical and refrigeration work across Limpopo and in Pretoria.",
};

export default function InquirePage() {
  return (
    <div className="field-light">
      <div className="wrap pb-20 pt-8 lg:pb-28 lg:pt-12">
        <Breadcrumbs trail={[{ name: "Ask for a quote", href: "/inquire" }]} />
        <div className="grid gap-10 lg:grid-cols-[minmax(0,5fr)_minmax(0,7fr)] lg:gap-16">
          <div>
            <h1 className="max-w-[12ch] font-display text-display">Ask us for a quote</h1>
            <p className="mt-6 max-w-[32rem] text-body text-soft">
              Tell us what needs fixing and where you are. One of our team reads every enquiry and comes
              back to you directly. We work across {AREAS}.
            </p>
            <div className="pane mt-8 grid grid-cols-[72px_minmax(0,1fr)] items-center gap-5 p-6 lg:max-w-[440px]">
              <Art name="phone" className="h-auto w-full" />
              <div>
                <h2 className="font-display text-title">If it cannot wait, phone</h2>
                <a href={PHONE_HREF} className="link inline-block py-2.5 text-[20px]">
                  {PHONE_DISPLAY}
                </a>
                <ul className="mt-1 text-small text-soft">
                  {HOURS_LINES.map((line) => (
                    <li key={line.days}>
                      {line.days}: {line.time}
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          </div>
          <EnquiryForm />
        </div>
      </div>
    </div>
  );
}
