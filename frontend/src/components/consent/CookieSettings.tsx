"use client";

import { ask } from "@/lib/remember";

/** Opens the cookie question again. Without scripts nothing is ever kept, so it is then a
    link to the page that says so. */
export default function CookieSettings({ className }: { className?: string }) {
  return (
    <a
      href="/privacy#cookies"
      className={className}
      onClick={(event) => {
        event.preventDefault();
        ask(true);
      }}
    >
      Cookie settings
    </a>
  );
}
