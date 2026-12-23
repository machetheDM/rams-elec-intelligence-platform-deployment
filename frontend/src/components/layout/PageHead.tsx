import type { ReactNode } from "react";

/** The opening of every page but the front one: a dark field, heading left, words right. */
export default function PageHead({ title, children }: { title: string; children: ReactNode }) {
  return (
    <div className="field-dark">
      <div className="wrap opening pb-14 pt-14 lg:pb-20 lg:pt-20">
        <h1 className="max-w-[15ch] font-display text-display">{title}</h1>
        <div className="max-w-[56ch] text-body text-soft">{children}</div>
      </div>
    </div>
  );
}
