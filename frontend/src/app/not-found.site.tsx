import Link from "next/link";

import { BoardScene } from "@/components/art/Scenes";
import Footer from "@/components/layout/Footer";
import Navbar from "@/components/layout/Navbar";
import { PHONE_DISPLAY, PHONE_HREF } from "@/lib/company";

/**
 * 404 page.
 *
 * Named not-found.site.tsx so it is part of the public export: the static
 * export writes it to out/404.html, and the server returns that file with
 * status 404 for any unknown path. Without it the visitor gets nginx's own
 * default page, which carries no way back and no phone number.
 *
 * It renders under the ROOT layout only (not the public group's), so it brings
 * its own Navbar and Footer.
 *
 * Deliberately plain. Someone who lands here is usually following a stale link
 * and wants the phone number or the quote form, not an apology.
 */
export default function NotFound() {
  return (
    <>
      <Navbar />
      <main id="content" className="field-light flex-1">
        <div className="wrap grid items-center gap-12 py-20 lg:grid-cols-[minmax(0,7fr)_minmax(0,5fr)] lg:py-28">
          <div>
            <h1 className="max-w-[14ch] font-display text-display">That page is not here</h1>
            <p className="mt-6 max-w-[52ch] text-body text-soft">
              The link may be out of date, or the address may have a typo in it.
            </p>
            <div className="mt-8 flex flex-col gap-3 sm:flex-row">
              <Link href="/" className="btn-primary">
                Go to the front page
              </Link>
              <Link href="/inquire" className="btn-outline">
                Ask for a quote
              </Link>
            </div>
            <p className="mt-8 text-body text-soft">
              Or phone us on{" "}
              <a className="link" href={PHONE_HREF}>
                {PHONE_DISPLAY}
              </a>
            </p>
          </div>
          <BoardScene className="mx-auto hidden h-auto w-full max-w-[380px] sm:block" />
        </div>
      </main>
      <Footer />
    </>
  );
}
