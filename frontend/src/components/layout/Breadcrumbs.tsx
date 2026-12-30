import Link from "next/link";

import JsonLd from "@/components/layout/JsonLd";
import { crumbsSchema, type Crumb } from "@/lib/schema";

/** The way back up. The last one is the page itself. */
export default function Breadcrumbs({ trail }: { trail: readonly Crumb[] }) {
  const all = [{ name: "Home", href: "/" }, ...trail];
  return (
    <>
      <nav aria-label="You are here" className="mb-5 text-small text-soft">
        <ol className="flex flex-wrap items-center gap-x-2.5">
          {all.map((crumb, i) => (
            <li key={crumb.href} className="flex items-center gap-x-2.5">
              {i === all.length - 1 ? (
                <span aria-current="page">{crumb.name}</span>
              ) : (
                <>
                  <Link href={crumb.href} className="py-[11px] text-fg underline decoration-line decoration-1 underline-offset-4 hover:decoration-accent">
                    {crumb.name}
                  </Link>
                  {/* After the link, so a name that needs a line of its own starts it. */}
                  <span aria-hidden="true">/</span>
                </>
              )}
            </li>
          ))}
        </ol>
      </nav>
      <JsonLd data={crumbsSchema(all)} />
    </>
  );
}
