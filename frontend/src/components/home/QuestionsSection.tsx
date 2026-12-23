import type { ReactNode } from "react";
import Link from "next/link";

import { BakkieScene, CertificateScene, GeneratorScene } from "@/components/art/Scenes";
import { PHONE_DISPLAY, PHONE_HREF } from "@/lib/company";

/**
 * The other services, one row each, led by the question a customer asks.
 *
 * Every answer restates lib/services.ts. No response time is given, because the
 * company has not confirmed one.
 */
const ROWS: ReadonlyArray<{ question: string; answer: string; art: ReactNode; link: ReactNode }> = [
  {
    question: "The power is out and it’s Sunday. Can somebody come?",
    answer:
      "Yes. We come out for power failures, tripping boards and cold room breakdowns any day of the week. Phone us: emergencies are handled by phone, not by the online form.",
    art: <BakkieScene className="h-auto w-full" />,
    link: (
      <a href={PHONE_HREF} className="link">
        Phone {PHONE_DISPLAY}
      </a>
    ),
  },
  {
    question: "What will still run when load-shedding starts?",
    answer:
      "Tell us what has to stay on. We work out the load, recommend a set-up, and install a generator with manual or automatic changeover. We test it under load before we hand it over.",
    art: <GeneratorScene className="h-auto w-full" />,
    link: (
      <Link href="/services#backup-power" className="link">
        Backup power
      </Link>
    ),
  },
  {
    question: "Who can test my wiring and give me a certificate?",
    answer:
      "A qualified electrician inspects and tests the installation to SANS 10142, lists any faults found and quotes for the repairs. We issue the certificate of compliance where it applies.",
    art: <CertificateScene className="h-auto w-full" />,
    link: (
      <Link href="/services#electrical" className="link">
        Electrical work and CoC
      </Link>
    ),
  },
];

export default function QuestionsSection() {
  return (
    <section className="field-light field-turn" aria-labelledby="questions-title">
      <div className="wrap sect">
        <h2 id="questions-title" className="max-w-[17ch] font-display text-heading">
          Questions people phone us with
        </h2>
        <ul className="mt-10 border-b border-line">
          {ROWS.map((row) => (
            <li
              key={row.question}
              className="grid grid-cols-[92px_minmax(0,1fr)] gap-x-5 gap-y-3 border-t border-line py-8 sm:grid-cols-[140px_minmax(0,1fr)] sm:gap-x-8 lg:grid-cols-[190px_minmax(0,5fr)_minmax(0,6fr)] lg:items-center lg:gap-x-12"
            >
              <div>{row.art}</div>
              <h3 className="self-center font-display text-title lg:max-w-[20ch] lg:text-[28px] lg:leading-[1.15]">
                {row.question}
              </h3>
              <div className="col-span-2 sm:col-span-1 sm:col-start-2 lg:col-start-3">
                <p className="max-w-[60ch] text-body text-soft">{row.answer}</p>
                <p className="mt-3 text-body">{row.link}</p>
              </div>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
