import type { ReactNode } from "react";

import PageHead from "@/components/layout/PageHead";
import type { Crumb } from "@/lib/schema";

export interface Part {
  id: string;
  title: string;
  body: ReactNode;
}

/** A page of plain words: what is on it down the left, the words down the right. */
export default function LegalPage({
  title,
  intro,
  trail,
  updated,
  parts,
}: {
  title: string;
  intro: string;
  trail: readonly Crumb[];
  updated: string;
  parts: readonly Part[];
}) {
  return (
    <>
      <PageHead title={title} trail={trail}>
        <p>{intro}</p>
        <p className="mt-3 text-small">Last changed on {updated}.</p>
      </PageHead>
      <div className="field-light">
        <div className="wrap sect grid gap-10 lg:grid-cols-[minmax(0,4fr)_minmax(0,8fr)] lg:gap-16">
          <nav aria-label="On this page" className="lg:sticky lg:top-28 lg:self-start">
            <ul className="jump">
              {parts.map((part) => (
                <li key={part.id}>
                  <a href={`#${part.id}`}>{part.title}</a>
                </li>
              ))}
            </ul>
          </nav>
          <div className="space-y-14">
            {parts.map((part) => (
              <section key={part.id} id={part.id} aria-labelledby={`${part.id}-title`} className="words scroll-mt-28">
                <h2 id={`${part.id}-title`} className="font-display text-heading">
                  {part.title}
                </h2>
                {part.body}
              </section>
            ))}
          </div>
        </div>
      </div>
    </>
  );
}
