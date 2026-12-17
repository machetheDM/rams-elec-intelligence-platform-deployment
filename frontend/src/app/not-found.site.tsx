import Link from "next/link";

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
      <main className="flex-1">
        <div className="mx-auto flex min-h-[60vh] max-w-2xl flex-col justify-center px-4 py-28 sm:px-6">
          <p className="text-sm font-semibold uppercase tracking-widest text-brand-400">404</p>
          <h1 className="mt-3 font-display text-3xl font-bold text-white sm:text-4xl">
            That page is not here.
          </h1>
          <p className="mt-4 text-lg text-industrial-300">
            The link may be out of date, or the address may have a typo in it.
          </p>

          <div className="mt-8 flex flex-wrap gap-3">
            <Link href="/" className="btn-primary">
              Go to the home page
            </Link>
            <Link href="/inquire" className="btn-outline">
              Request a quote
            </Link>
          </div>

          <p className="mt-8 text-industrial-400">
            Or phone us on{" "}
            <a className="font-medium text-brand-400 underline" href={PHONE_HREF}>
              {PHONE_DISPLAY}
            </a>
            .
          </p>
        </div>
      </main>
      <Footer />
    </>
  );
}
