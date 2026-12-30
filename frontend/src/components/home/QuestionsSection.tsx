import type { ReactNode } from "react";
import Link from "next/link";

import Art from "@/components/art/Art";
import { PHONE_DISPLAY, PHONE_HREF } from "@/lib/company";
import { QUESTIONS } from "@/lib/questions";

/**
 * Four of the questions in lib/questions.ts, one row each, with a picture. The rest are on
 * /questions and on each service's page.
 */
const PICTURED: ReadonlyArray<{ id: string; art: ReactNode; link: ReactNode }> = [
  {
    id: "sunday",
    art: <Art name="bakkie" className="h-auto w-full" />,
    link: (
      <a href={PHONE_HREF} className="link">
        Phone {PHONE_DISPLAY}
      </a>
    ),
  },
  {
    id: "load-shedding",
    art: <Art name="generator" className="h-auto w-full" />,
    link: (
      <Link href="/services/backup-power" className="link">
        Backup power
      </Link>
    ),
  },
  {
    id: "kitchen",
    art: <Art name="oven" className="mx-auto h-[134px] w-auto lg:h-[190px]" />,
    link: (
      <Link href="/services/kitchen-equipment" className="link">
        Commercial kitchen equipment
      </Link>
    ),
  },
  {
    id: "certificate",
    art: <Art name="certificate" className="h-auto w-full" />,
    link: (
      <Link href="/services/electrical" className="link">
        Electrical work and CoC
      </Link>
    ),
  },
];

const ROWS = PICTURED.flatMap(({ id, art, link }) => {
  const asked = QUESTIONS.find((q) => q.id === id);
  return asked ? [{ ...asked, art, link }] : [];
});

export default function QuestionsSection() {
  return (
    <section className="field-dark" aria-labelledby="questions-title">
      <div className="wrap sect">
        <div className="opening">
          <h2 id="questions-title" className="max-w-[17ch] font-display text-heading">
            Questions people phone us with
          </h2>
          <p className="text-body lg:justify-self-end">
            <Link href="/questions" className="link">
              All questions and answers
            </Link>
          </p>
        </div>
        <ul className="mt-10 border-b border-line">
          {ROWS.map((row) => (
            <li
              key={row.id}
              className="grid grid-cols-[92px_minmax(0,1fr)] gap-x-5 gap-y-3 border-t border-line py-8 sm:grid-cols-[140px_minmax(0,1fr)] sm:gap-x-8 lg:grid-cols-[190px_minmax(0,5fr)_minmax(0,6fr)] lg:items-center lg:gap-x-12"
            >
              <div>{row.art}</div>
              <h3 className="self-center font-display text-title lg:max-w-[20ch] lg:text-[28px] lg:leading-[1.15]">
                {row.question}
              </h3>
              <div className="col-span-2 sm:col-span-1 sm:col-start-2 lg:col-start-3">
                <p className="max-w-[40rem] text-body text-soft">{row.answer}</p>
                <p className="mt-3 text-body">{row.link}</p>
              </div>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
