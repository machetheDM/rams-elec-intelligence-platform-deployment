"use client";

import { PHONE_DISPLAY, PHONE_HREF } from "@/lib/company";

/**
 * What a visitor sees when React gives up on a page. Next's own version is a black screen
 * with "Application error", and no phone number on it.
 *
 * Plain elements, and no other component of ours: whatever broke may be one of them.
 */
export default function Broken() {
  return (
    <div role="alert" className="wrap py-20 lg:py-28">
      <h1 className="max-w-[16ch] font-display text-display">This page stopped working</h1>
      <p className="mt-6 max-w-[35rem] text-body text-soft">
        Part of it did not arrive, or broke on our side. Phone us, or load the page again.
      </p>
      <div className="mt-8 flex flex-col gap-3 sm:flex-row">
        <a href={PHONE_HREF} className="btn-primary">
          Phone {PHONE_DISPLAY}
        </a>
        <button type="button" onClick={() => window.location.reload()} className="btn-outline">
          Load the page again
        </button>
      </div>
    </div>
  );
}
