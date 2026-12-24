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
 * These steps describe what actually happens. They are drafted copy and are
 * listed in CLAUDE.md for the owner to confirm.
 */

const STEPS = [
  {
    title: "Tell us what you need",
    body: "Phone us, or send an enquiry from this site. For emergencies, always phone.",
  },
  {
    title: "We talk it through",
    body: "Someone from our team reads every enquiry and comes back to you directly to understand the job.",
  },
  {
    title: "You get a quote",
    body: "Where a site visit is needed, a technician inspects first. You see the quote before any work starts.",
  },
  {
    title: "The work is done and handed over",
    body: "Qualified people do the work to SANS standards, test it, and show you what was done. A certificate of compliance is issued where it applies.",
  },
];

export default function ProcessSection() {
  return (
    <section id="how-it-works" className="border-b border-industrial-800 bg-industrial-900/40">
      <div className="mx-auto max-w-6xl px-4 py-20 sm:px-6 lg:px-8 lg:py-28">
        <div className="max-w-2xl">
          <h2 className="font-display text-3xl font-bold tracking-tight text-white sm:text-4xl">
            How a job works
          </h2>
          <p className="mt-4 text-lg leading-relaxed text-industrial-300">
            The same four steps, whether it is a new cold room or a certificate of compliance.
          </p>
        </div>

        <ol className="mt-12 grid gap-px overflow-hidden rounded-xl border border-industrial-800 bg-industrial-800 md:grid-cols-2 lg:grid-cols-4">
          {STEPS.map((step, index) => (
            <li key={step.title} className="bg-industrial-950 p-6 lg:p-7">
              <span className="font-display text-sm font-bold tabular-nums text-brand-400">
                {String(index + 1).padStart(2, "0")}
              </span>
              <h3 className="mt-3 font-display text-lg font-bold text-white">{step.title}</h3>
              <p className="mt-2 leading-relaxed text-industrial-400">{step.body}</p>
            </li>
          ))}
        </ol>

        <p className="mt-8 text-industrial-400">
          Something not working right now?{" "}
          <a href={PHONE_HREF} className="font-semibold text-brand-400 underline underline-offset-4">
            Phone {PHONE_DISPLAY}
          </a>
          .
        </p>
      </div>
    </section>
  );
}
