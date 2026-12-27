import type { ReactNode } from "react";

import { BakkieScene, LightOnScene, PhoneScene, QuoteScene } from "@/components/art/Scenes";
import { PHONE_DISPLAY, PHONE_HREF } from "@/lib/company";

/**
 * How a job works — presentational only.
 *
 * The previous version ("Blueprint to Mastery") described a process the public
 * site does not run:
 *   - "Submit your details through our AI-routed form. The platform immediately
 *     classifies the job type, estimates cost range, and assesses urgency —
 *     before a human even looks at it." The public enquiry form does none of
 *     that; it sends the enquiry to a person.
 *   - "Technician matching + EskomSePush integration", "real-time load-shedding
 *     alerts", "predictive maintenance" — none of it is in the public build,
 *     and none of it is deployed.
 *
 * Drawn as one line of work rather than four boxes: the drawings stand on a single
 * gold cable, the same one that runs through the house at the top of the page.
 *
 * These steps describe what actually happens. They are drafted copy and are
 * listed in CLAUDE.md for the owner to confirm.
 */

const STEPS: ReadonlyArray<{ title: string; body: string; art: ReactNode }> = [
  {
    title: "Tell us what you need",
    body: "Phone us, or send an enquiry from this site. For emergencies, always phone.",
    art: <PhoneScene className="h-full w-auto" />,
  },
  {
    title: "We talk it through",
    body: "Someone from our team reads every enquiry and comes back to you. Where a site visit is needed, a technician inspects first.",
    art: <BakkieScene className="h-full w-auto" />,
  },
  {
    title: "You get a quote",
    body: "It is in writing, and you see it before any work starts.",
    art: <QuoteScene className="h-full w-auto" />,
  },
  {
    title: "We do the work and hand it over",
    body: "Qualified people do the work to SANS standards, test it, and show you what was done. A certificate of compliance is issued where it applies.",
    art: <LightOnScene className="h-full w-auto" />,
  },
];

export default function ProcessSection() {
  return (
    <section id="how-it-works" className="field-light" aria-labelledby="process-title">
      <div className="wrap sect">
        <div className="opening">
          <h2 id="process-title" className="max-w-[17ch] font-display text-heading">
            How a job goes
          </h2>
          <p className="max-w-[52ch] text-body text-soft">
            The same four steps, whether it is a new cold room or a certificate of compliance.
          </p>
        </div>

        <ol className="job-line mt-12 grid gap-y-10 lg:grid-cols-4 lg:gap-x-10">
          {STEPS.map((step, index) => (
            <li key={step.title} className="grid grid-cols-[104px_minmax(0,1fr)] gap-x-6 lg:block">
              <div className="flex h-[92px] items-end lg:h-[150px]">{step.art}</div>
              <div className="lg:mt-9">
                <h3 className="font-display text-title">
                  <span className="mr-2 tabular-nums text-accent">{index + 1}.</span>
                  {step.title}
                </h3>
                <p className="mt-2 max-w-[46ch] text-body text-soft">{step.body}</p>
              </div>
            </li>
          ))}
        </ol>

        <p className="mt-12 text-body text-soft">
          Something not working right now?{" "}
          <a href={PHONE_HREF} className="link">
            Phone {PHONE_DISPLAY}
          </a>
        </p>
      </div>
    </section>
  );
}
