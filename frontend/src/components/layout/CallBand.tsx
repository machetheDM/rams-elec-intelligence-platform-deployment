import Link from "next/link";

import { PHONE_DISPLAY, PHONE_HREF } from "@/lib/company";

/** How a page ends: one line, the phone, the form. The page's one brand-coloured section. */
export default function CallBand({
  title,
  words,
  href = "/inquire",
}: {
  title: string;
  words: string;
  /** Where the form is, or null when only the phone will do. */
  href?: string | null;
}) {
  return (
    <section className="field-brand" aria-labelledby="call-title">
      <div className="wrap flex flex-col gap-8 py-16 lg:flex-row lg:items-center lg:justify-between">
        <div>
          <h2 id="call-title" className="max-w-[22ch] font-display text-heading">
            {title}
          </h2>
          <p className="mt-3 max-w-[40rem] text-body font-medium">{words}</p>
        </div>
        <div className="flex flex-shrink-0 flex-col gap-3 sm:flex-row">
          <a href={PHONE_HREF} className="btn-primary">
            Phone {PHONE_DISPLAY}
          </a>
          {href && (
            <Link href={href} className="btn-outline">
              Ask for a quote
            </Link>
          )}
        </div>
      </div>
    </section>
  );
}
