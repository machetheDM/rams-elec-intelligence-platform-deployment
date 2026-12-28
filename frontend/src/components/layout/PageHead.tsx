import type { ReactNode } from "react";

import Breadcrumbs from "@/components/layout/Breadcrumbs";
import type { Crumb } from "@/lib/schema";

/** The opening of every page but the front one: a dark field, heading left, words right. */
export default function PageHead({
  title,
  trail,
  children,
}: {
  title: string;
  trail: readonly Crumb[];
  children: ReactNode;
}) {
  return (
    <div className="field-dark">
      <div className="wrap pb-14 pt-8 lg:pb-20 lg:pt-12">
        <Breadcrumbs trail={trail} />
        <div className="opening">
          <h1 className="max-w-[15ch] font-display text-display">{title}</h1>
          <div className="max-w-[37.5rem] text-body text-soft">{children}</div>
        </div>
      </div>
    </div>
  );
}
