"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useCallback, useEffect, useId, useRef, useState } from "react";

import { useChatbot, type ChatDisplayMessage } from "@/hooks/useChatbot";
import { CHAT_URL, MAX_QUESTION_CHARS } from "@/lib/api/chatbot";
import { PHONE_DISPLAY, PHONE_HREF } from "@/lib/company";

/**
 * "Ask us" — the public site's floating chat. Presentation only; state and
 * transport live in useChatbot and lib/api/chatbot.
 *
 * NOT IN THE PUBLIC BUILD BY DEFAULT. ChatSlot includes it only when the build
 * sets NEXT_PUBLIC_CHAT_ENABLED=true and a NEXT_PUBLIC_CHAT_URL. See docs/integration/website-chat.md.
 *
 * Interaction patterns, studied on another site's widget and rebuilt here
 * from scratch (no code, text or artwork copied):
 *   - a labelled text launcher ("Ask us"), not an unlabelled icon;
 *   - a NON-modal dialog: the page stays usable behind it;
 *   - focus goes to the question box on open, Escape closes, and focus
 *     returns to the launcher;
 *   - suggested questions until the first one is asked;
 *   - replies announced politely to screen readers (role="log");
 *   - a way to reach a person that is always on screen, not only on failure.
 *
 * One pattern deliberately NOT borrowed: that widget asks visitors to sign in
 * with an email or Google account before it answers. This one asks for no
 * details. Our service stores no questions, but they do go to an outside model
 * provider, so the footer says that rather than "nothing is stored". A quote
 * goes through /inquire, which carries the consent wording.
 *
 * Every reply is rendered as plain text. Links and the phone number in the UI
 * come from lib/company.ts, never from the server's reply.
 */

/** Questions the knowledge base can answer — test_knowledge.py checks each one. */
const SUGGESTIONS = [
  "What areas do you work in?",
  "Do you install cold rooms?",
  "Can you do a certificate of compliance?",
  "What are your opening hours?",
];

const GREETING: ChatDisplayMessage = {
  role: "assistant",
  kind: "greeting",
  content:
    "Hi. I answer questions about our services, the areas we work in and our hours, " +
    "using only what is published on this site. I can't quote prices — every job " +
    `gets its own quote. If something is sparking, burning or has failed, phone ${PHONE_DISPLAY} now.`,
};

/** Same reason as StickyCallButton: the launcher would sit on the form's submit button. */
const HIDDEN_ON = new Set(["/inquire"]);

/** Replies that should put "phone us" and "request a quote" in front of the visitor. */
const HANDOFF_KINDS = new Set(["refusal", "no_answer", "unavailable"]);

function PhoneIcon({ className }: { className: string }) {
  return (
    <svg aria-hidden="true" className={className} fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
      <path
        strokeLinecap="round"
        strokeLinejoin="round"
        d="M2.25 6.75c0 8.284 6.716 15 15 15h2.25a2.25 2.25 0 0 0 2.25-2.25v-1.372c0-.516-.351-.966-.852-1.091l-4.423-1.106c-.44-.11-.902.055-1.173.417l-.97 1.293c-.282.376-.769.542-1.21.38a12.035 12.035 0 0 1-7.143-7.143c-.162-.441.004-.928.38-1.21l1.293-.97c.363-.271.527-.734.417-1.173L6.963 3.102a1.125 1.125 0 0 0-1.091-.852H4.5A2.25 2.25 0 0 0 2.25 4.5v2.25Z"
      />
    </svg>
  );
}

function Handoff({ urgent, onNavigate }: { urgent: boolean; onNavigate: () => void }) {
  return (
    <div className="mt-3 flex flex-wrap gap-2">
      <a
        href={PHONE_HREF}
        className={`inline-flex items-center gap-1.5 rounded-md px-3 py-2 text-xs font-semibold ${
          urgent
            ? "bg-mark text-white hover:bg-mark/90"
            : "bg-brand-500 text-industrial-950 hover:bg-brand-400"
        }`}
      >
        <PhoneIcon className="h-3.5 w-3.5" />
        Phone {PHONE_DISPLAY}
      </a>
      {!urgent && (
        <Link
          href="/inquire"
          onClick={onNavigate}
          className="inline-flex items-center rounded-md border border-industrial-600 px-3 py-2 text-xs font-semibold text-industrial-100 hover:border-brand-500 hover:text-brand-400"
        >
          Request a quote
        </Link>
      )}
    </div>
  );
}

function Bubble({ msg, onNavigate }: { msg: ChatDisplayMessage; onNavigate: () => void }) {
  if (msg.role === "user") {
    return (
      <div className="flex justify-end">
        <p className="max-w-[85%] whitespace-pre-wrap rounded-lg bg-brand-500 px-3.5 py-2.5 text-sm leading-relaxed text-industrial-950">
          <span className="sr-only">You: </span>
          {msg.content}
        </p>
      </div>
    );
  }

  const emergency = msg.kind === "emergency";
  return (
    <div className="flex justify-start">
      <div
        className={`max-w-[90%] rounded-lg px-3.5 py-2.5 text-sm leading-relaxed text-industrial-100 ${
          emergency ? "border border-mark/60 bg-mark/10" : "bg-industrial-900"
        }`}
      >
        <p className="whitespace-pre-wrap">
          <span className="sr-only">Rams @Elec assistant: </span>
          {msg.content}
        </p>
        {msg.kind === "answer" && msg.sources && msg.sources.length > 0 && (
          <p className="mt-2 border-t border-industrial-700 pt-2 text-[11px] text-industrial-400">
            From this site: {msg.sources.map((s) => s.title).join(" · ")}
          </p>
        )}
        {(emergency || (msg.kind && HANDOFF_KINDS.has(msg.kind))) && (
          <Handoff urgent={emergency} onNavigate={onNavigate} />
        )}
      </div>
    </div>
  );
}

export default function ChatWidget() {
  // Hooks run before the /inquire check, so the conversation survives a visit
  // to that page: the component stays mounted and only stops drawing.
  const [open, setOpen] = useState(false);
  const [input, setInput] = useState("");
  const { messages, sending, sendMessage } = useChatbot(CHAT_URL, [GREETING]);
  const pathname = usePathname();

  const headingId = useId();
  const panelId = useId();
  const launcherRef = useRef<HTMLButtonElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);
  const endRef = useRef<HTMLDivElement>(null);

  const close = useCallback(() => {
    setOpen(false);
    // Return focus to where the visitor was, as a dialog should. The launcher
    // is always mounted, so there is nothing to wait for.
    launcherRef.current?.focus();
  }, []);

  useEffect(() => {
    if (open) inputRef.current?.focus();
  }, [open]);

  const asked = messages.some((m) => m.role === "user");

  // Not before the first question: it would scroll the greeting's opening
  // line out of view on short screens.
  useEffect(() => {
    if (open && asked) endRef.current?.scrollIntoView({ block: "end" });
  }, [messages, open, sending, asked]);

  useEffect(() => {
    if (!open) return;
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") close();
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [open, close]);

  const path = pathname?.replace(/\/+$/, "") || "/";
  if (HIDDEN_ON.has(path)) return null;

  const submit = (text: string) => {
    if (!text.trim() || sending) return;
    void sendMessage(text);
    setInput("");
  };

  const remaining = MAX_QUESTION_CHARS - input.length;

  return (
    <>
      {/* Launcher. On phones it sits above StickyCallButton, which owns the corner. */}
      <button
        ref={launcherRef}
        type="button"
        onClick={() => (open ? close() : setOpen(true))}
        aria-expanded={open}
        aria-controls={panelId}
        className="fixed bottom-0 right-4 z-40 mb-[calc(4.75rem+env(safe-area-inset-bottom))] inline-flex items-center gap-2 rounded-full border border-industrial-700 bg-industrial-900 px-4 py-3 text-sm font-semibold text-white shadow-lg shadow-black/40 transition-colors hover:border-brand-500 hover:text-brand-400 focus:outline-none focus-visible:ring-2 focus-visible:ring-brand-400 lg:right-8 lg:mb-8"
      >
        <svg aria-hidden="true" className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.8}>
          {open ? (
            <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
          ) : (
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.86 9.86 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z"
            />
          )}
        </svg>
        {open ? "Close" : "Ask us"}
      </button>

      {open && (
        <section
          id={panelId}
          role="dialog"
          aria-modal="false"
          aria-labelledby={headingId}
          className="fixed bottom-0 right-2 z-50 mb-[calc(8.5rem+env(safe-area-inset-bottom))] flex w-[calc(100vw-1rem)] max-w-sm flex-col overflow-hidden rounded-xl border border-industrial-700 bg-industrial-950 shadow-2xl shadow-black/60 motion-safe:animate-slide-up sm:right-4 lg:right-8 lg:mb-24"
          style={{ height: "min(34rem, calc(100dvh - 11rem))" }}
        >
          <header className="flex items-start gap-3 border-b border-industrial-800 bg-industrial-900 px-4 py-3">
            <div className="min-w-0 flex-1">
              <h2 id={headingId} className="text-sm font-semibold text-white">
                Ask Rams @Elec
              </h2>
              <p className="mt-0.5 text-[11px] text-industrial-400">
                Automated answers from this site&apos;s published details
              </p>
            </div>
            <button
              type="button"
              onClick={close}
              aria-label="Close chat"
              className="rounded-md p-1.5 text-industrial-400 hover:bg-industrial-800 hover:text-white focus:outline-none focus-visible:ring-2 focus-visible:ring-brand-400"
            >
              <svg aria-hidden="true" className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </header>

          <div role="log" aria-live="polite" aria-relevant="additions" className="flex-1 space-y-3 overflow-y-auto [color-scheme:dark] p-4">
            {messages.map((msg, i) => (
              <Bubble key={i} msg={msg} onNavigate={close} />
            ))}

            {sending && (
              <div className="flex justify-start">
                <div className="rounded-lg bg-industrial-900 px-3.5 py-3">
                  <span className="sr-only">The assistant is writing a reply</span>
                  <div className="flex gap-1" aria-hidden="true">
                    {["0ms", "150ms", "300ms"].map((delay) => (
                      <span
                        key={delay}
                        className="h-1.5 w-1.5 rounded-full bg-industrial-400 motion-safe:animate-bounce"
                        style={{ animationDelay: delay }}
                      />
                    ))}
                  </div>
                </div>
              </div>
            )}

            {!asked && !sending && (
              <div className="space-y-2 pt-1">
                <p className="text-[11px] uppercase tracking-wider text-industrial-500">Try asking</p>
                {SUGGESTIONS.map((s) => (
                  <button
                    key={s}
                    type="button"
                    onClick={() => submit(s)}
                    className="block w-full rounded-lg border border-industrial-800 px-3 py-2 text-left text-xs text-industrial-200 transition-colors hover:border-brand-500/60 hover:text-brand-400 focus:outline-none focus-visible:ring-2 focus-visible:ring-brand-400"
                  >
                    {s}
                  </button>
                ))}
              </div>
            )}
            <div ref={endRef} />
          </div>

          <form
            className="border-t border-industrial-800 bg-industrial-900 p-3"
            onSubmit={(e) => {
              e.preventDefault();
              submit(input);
            }}
          >
            <div className="flex items-end gap-2">
              <label htmlFor={`${panelId}-q`} className="sr-only">
                Your question
              </label>
              <textarea
                id={`${panelId}-q`}
                ref={inputRef}
                rows={1}
                value={input}
                maxLength={MAX_QUESTION_CHARS}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter" && !e.shiftKey) {
                    e.preventDefault();
                    submit(input);
                  }
                }}
                placeholder="Ask a question…"
                className="max-h-28 min-h-[2.5rem] flex-1 resize-none rounded-lg border border-industrial-700 bg-industrial-950 px-3 py-2.5 text-base text-white sm:text-sm placeholder:text-industrial-500 focus:border-transparent focus:outline-none focus:ring-2 focus:ring-brand-500"
              />
              <button
                type="submit"
                disabled={!input.trim() || sending}
                aria-label="Send question"
                className="flex h-10 w-10 flex-shrink-0 items-center justify-center rounded-lg bg-brand-500 text-industrial-950 transition-colors hover:bg-brand-400 disabled:bg-industrial-800 disabled:text-industrial-500"
              >
                <svg aria-hidden="true" className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M5 12h14M13 6l6 6-6 6" />
                </svg>
              </button>
            </div>
            {remaining < 100 && (
              <p className="mt-1 text-right text-[10px] text-industrial-500" aria-live="polite">
                {remaining} characters left
              </p>
            )}
            <p className="mt-2 text-[11px] leading-relaxed text-industrial-400">
              Talk to a person:{" "}
              <a href={PHONE_HREF} className="font-semibold text-brand-400 hover:text-brand-300">
                {PHONE_DISPLAY}
              </a>
            </p>
            <p className="mt-1 text-[10px] leading-relaxed text-industrial-500">
              Written by an outside AI service, so answers can be wrong — check with us
              before you rely on one. Please don&apos;t type personal details here.
            </p>
          </form>
        </section>
      )}
    </>
  );
}
