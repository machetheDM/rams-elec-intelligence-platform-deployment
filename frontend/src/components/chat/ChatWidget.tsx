"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useCallback, useEffect, useId, useRef, useState } from "react";

import { STEPPED_ASIDE, useFloating } from "@/components/layout/StickyCallButton";
import { useChatbot, type ChatDisplayMessage } from "@/hooks/useChatbot";
import { askHere, askServer, CHAT_URL, getReady, MAX_QUESTION_CHARS } from "@/lib/api/chatbot";
import { PHONE_DISPLAY, PHONE_HREF } from "@/lib/company";

import { wake, type Aim } from "./gaze";
import Helper from "./Helper";
import "./chat.css";

/**
 * "Ask us" — the public site's floating chat. Presentation only: state lives in
 * useChatbot, and the answers come from lib/chat/engine.ts, in this browser. It is in
 * every build unless NEXT_PUBLIC_CHAT_ENABLED=false (ChatSlot.tsx).
 *
 * Interaction patterns, studied on another site's widget and rebuilt here
 * from scratch (no code, text or artwork copied):
 *   - a labelled launcher with a small character whose eyes follow the mouse;
 *   - a NON-modal dialog: the page stays usable behind it;
 *   - focus goes to the question box on open, Escape closes, and focus
 *     returns to the launcher;
 *   - suggested questions until the first one is asked;
 *   - replies announced politely to screen readers (role="log");
 *   - a way to reach a person that is always on screen, not only on failure.
 *
 * On a touch screen focus goes to the panel, not the box: focusing the box brings up
 * the on-screen keyboard, which covers the suggested questions before they are seen.
 *
 * One pattern deliberately NOT borrowed: that widget asks visitors to sign in
 * with an email or Google account before it answers. This one asks for no
 * details, and what is typed here is neither sent nor kept: the footer says so. A
 * build with a CHAT_URL sends questions to a server that may use an outside AI
 * service, so there the footer says that instead. A quote goes through /inquire,
 * which carries the consent wording.
 *
 * Every reply is rendered as plain text. Links and the phone number in the UI
 * come from lib/company.ts, never from the server's reply.
 */

const ask = CHAT_URL ? askServer(CHAT_URL) : askHere;

const SMALL_PRINT = CHAT_URL
  ? "Answers can be wrong, so check with us. Your question may go to an outside AI service: no personal details, please."
  : "Automatic answers, so check with us. What you type stays on this device.";

/** Questions the knowledge base can answer — test_knowledge.py checks each one. */
const SUGGESTIONS = [
  "Which areas do you work in?",
  "Do you repair ovens and ice machines?",
  "Can you do a certificate of compliance?",
  "What are your opening hours?",
];

const GREETING: ChatDisplayMessage = {
  role: "assistant",
  kind: "greeting",
  content:
    "Hello. Ask me what we repair, where we work or when we're open. I can't give prices.\n\n" +
    `Sparks, or a burning smell? Phone ${PHONE_DISPLAY} now.`,
};

/** The phone number in a sentence, kept on one line. */
const PHONE_WHOLE = PHONE_DISPLAY.replaceAll(" ", "\u00a0");

/** Replies that should put "phone us" and "ask for a quote" in front of the visitor. */
const HANDOFF_KINDS = new Set(["refusal", "no_answer", "unavailable"]);

function Handoff({ phone, form, onNavigate }: { phone: boolean; form: boolean; onNavigate: () => void }) {
  return (
    <div className="mt-3 flex flex-wrap gap-2">
      {phone && (
        <a href={PHONE_HREF} className="btn-primary btn-small">
          Phone {PHONE_DISPLAY}
        </a>
      )}
      {form && (
        <Link href="/inquire" onClick={onNavigate} className="btn-outline btn-small">
          Ask for a quote
        </Link>
      )}
    </div>
  );
}

function Bubble({ msg, onNavigate }: { msg: ChatDisplayMessage; onNavigate: () => void }) {
  if (msg.role === "user") {
    return (
      <p className="ask-said ml-auto w-fit max-w-[85%] whitespace-pre-wrap px-4 py-2.5 text-body [overflow-wrap:anywhere]">
        <span className="sr-only">You: </span>
        {msg.content}
      </p>
    );
  }

  const emergency = msg.kind === "emergency";
  const handoff = msg.kind !== undefined && HANDOFF_KINDS.has(msg.kind);
  // A reply that mentions the form gets the site's own button for it, in place of its path.
  const form = !emergency && (handoff || msg.content.includes("/inquire"));
  return (
    <div className={`surface ask-reply w-fit max-w-[94%] px-4 py-3 text-body ${emergency ? "ask-urgent" : ""}`}>
      <span className="sr-only">Rams @Elec assistant: </span>
      {msg.content
        .replaceAll(" at /inquire", "")
        .replaceAll(PHONE_DISPLAY, PHONE_WHOLE)
        .split(/\n{2,}/)
        .map((words, i) => (
          <p key={i} className={`whitespace-pre-wrap [overflow-wrap:anywhere] ${i ? "mt-2" : ""}`}>
            {words}
          </p>
        ))}
      {msg.kind === "answer" && msg.sources && msg.sources.length > 0 && (
        <p className="mt-2.5 border-t border-line pt-2 text-small text-soft">
          From this site: {msg.sources.map((s) => s.title).join(" · ")}
        </p>
      )}
      {(emergency || handoff || form) && (
        <Handoff phone={emergency || handoff} form={form} onNavigate={onNavigate} />
      )}
    </div>
  );
}

/** Roughly where the last typed letter is, for the helper to look at. */
function caret(box: HTMLTextAreaElement | null) {
  if (!box) return null;
  const { left, bottom, width } = box.getBoundingClientRect();
  return { x: left + ((16 + box.value.length * 8.4) % width), y: bottom - 20 };
}

function middle(el: Element | null | undefined) {
  if (!el) return null;
  const { left, top, width, height } = el.getBoundingClientRect();
  return { x: left + width / 2, y: top + height / 2 };
}

export default function ChatWidget() {
  // Hooks run before the "hidden" check, so the conversation survives a visit
  // to /inquire: the component stays mounted and only stops drawing.
  const [open, setOpen] = useState(false);
  const [used, setUsed] = useState(false);
  const [input, setInput] = useState("");
  const { messages, sending, sendMessage } = useChatbot(ask, [GREETING]);
  const { place, pastOpening, aside } = useFloating(usePathname());

  const headingId = useId();
  const panelId = useId();
  const launcherRef = useRef<HTMLButtonElement>(null);
  const panelRef = useRef<HTMLElement>(null);
  const logRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);

  // What the helper in the panel looks at instead of the pointer. A ref: it changes
  // on every letter typed and draws nothing by itself.
  const aim = useRef<Aim | null>(null);
  const aimTimer = useRef(0);
  const lookAt = useCallback((what: Aim, ms = 0) => {
    aim.current = what;
    wake();
    window.clearTimeout(aimTimer.current);
    if (!ms) return;
    aimTimer.current = window.setTimeout(() => {
      aim.current = null;
      wake();
    }, ms);
  }, []);
  useEffect(() => () => window.clearTimeout(aimTimer.current), []);

  const takeFocus = useCallback(() => {
    const touch = window.matchMedia("(hover: none) and (pointer: coarse)").matches;
    (touch ? panelRef : inputRef).current?.focus({ preventScroll: true });
  }, []);

  const close = useCallback(() => setOpen(false), []);

  useEffect(() => {
    if (open) {
      if (!CHAT_URL) getReady();
      setUsed(true);
      takeFocus();
      return;
    }
    // Return focus to where the visitor was, as a dialog should. Not on the first
    // render, when nothing has been opened.
    aim.current = null;
    if (used) launcherRef.current?.focus({ preventScroll: true });
    // eslint-disable-next-line react-hooks/exhaustive-deps -- `used` must not run this again
  }, [open, takeFocus]);

  const asked = messages.some((m) => m.role === "user");

  // Show the newest message from its first line. Not before the first question: it would
  // scroll the greeting's opening line out of view on short screens.
  useEffect(() => {
    const log = logRef.current;
    if (!open || !asked || !log) return;
    const newest = log.lastElementChild as HTMLElement | null;
    log.scrollTop = newest ? newest.offsetTop - log.offsetTop - 12 : log.scrollHeight;
    lookAt(() => middle(log.lastElementChild), sending ? 0 : 2400);
  }, [messages, open, sending, asked, lookAt]);

  useEffect(() => {
    if (!open) return;
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") close();
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [open, close]);

  // The on-screen keyboard covers fixed elements without changing dvh, so the panel is
  // told how much of the screen is left. Zooming in also shrinks it, and is not a keyboard.
  useEffect(() => {
    const view = window.visualViewport;
    const panel = panelRef.current;
    if (!open || !view || !panel) return;
    const fit = () => {
      const covered = window.innerHeight - view.height - view.offsetTop;
      const up = covered > 120 && view.scale < 1.05;
      panel.toggleAttribute("data-keyboard", up);
      panel.style.setProperty("--keyboard", up ? `${covered}px` : "0px");
      panel.style.setProperty("--room", `${view.height}px`);
    };
    fit();
    view.addEventListener("resize", fit);
    view.addEventListener("scroll", fit);
    return () => {
      view.removeEventListener("resize", fit);
      view.removeEventListener("scroll", fit);
    };
  }, [open]);

  if (!place) return null;

  const submit = (text: string) => {
    if (!text.trim() || sending) return;
    void sendMessage(text);
    setInput("");
    takeFocus();
  };

  const remaining = MAX_QUESTION_CHARS - input.length;

  return (
    <>
      {/* Hidden, not removed, while the panel is open: the helper has moved into it. Never
          with a transition on the way back: focus is refused until it has ended. */}
      <button
        ref={launcherRef}
        type="button"
        onClick={() => setOpen(true)}
        aria-haspopup="dialog"
        aria-expanded={open}
        aria-controls={panelId}
        className={`ask-pill fixed bottom-0 right-4 z-40 mb-[calc(1rem+env(safe-area-inset-bottom))] h-14 items-center gap-2.5 rounded-full pl-1 pr-5 lg:h-16 lg:pr-6 text-body font-semibold duration-200 lg:right-8 lg:mb-8 ${
          pastOpening || used ? "inline-flex" : "hidden lg:inline-flex"
        } ${open ? "invisible" : aside ? STEPPED_ASIDE : "transition-transform"}`}
      >
        <span className="ask-face">
          <span className="ask-face-cut">
            <Helper />
          </span>
        </span>
        Ask us
      </button>

      {open && (
        <section
          ref={panelRef}
          id={panelId}
          role="dialog"
          aria-modal="false"
          aria-labelledby={headingId}
          tabIndex={-1}
          className="ask-panel field-light"
        >
          <header className="ask-head field-dark">
            <span className="ask-house">
              <Helper lit={sending} aim={aim} />
            </span>
            <div className="min-w-0 flex-1">
              <h2 id={headingId} className="font-display text-title">
                Ask Rams @Elec
              </h2>
              <p className="ask-sub text-small text-soft">Answers from this site</p>
            </div>
            <button
              type="button"
              onClick={close}
              aria-label="Close chat"
              className="round-btn grid h-11 w-11 shrink-0 place-items-center self-start rounded-full"
            >
              <svg aria-hidden="true" className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </header>

          <div ref={logRef} role="log" aria-live="polite" aria-relevant="additions" tabIndex={0} className="ask-log space-y-3">
            {messages.map((msg, i) => (
              <Bubble key={i} msg={msg} onNavigate={close} />
            ))}

            {sending && (
              <div className="surface ask-reply w-fit px-4 py-3.5">
                <span className="sr-only">The assistant is writing a reply</span>
                <span className="ask-dots block" aria-hidden="true">
                  <i />
                  <i />
                  <i />
                </span>
              </div>
            )}

            {!asked && !sending && (
              <div role="group" aria-label="Suggested questions" className="grid justify-items-start gap-2 pt-1">
                {SUGGESTIONS.map((s) => (
                  <button key={s} type="button" onClick={() => submit(s)} className="choice text-left text-small">
                    {s}
                  </button>
                ))}
              </div>
            )}
          </div>

          <form
            className="ask-foot text-small"
            onSubmit={(e) => {
              e.preventDefault();
              submit(input);
            }}
          >
            <div className="input ask-box">
              <label htmlFor={`${panelId}-q`} className="sr-only">
                Your question
              </label>
              <textarea
                id={`${panelId}-q`}
                ref={inputRef}
                rows={1}
                value={input}
                maxLength={MAX_QUESTION_CHARS}
                onChange={(e) => {
                  setInput(e.target.value);
                  lookAt(() => caret(inputRef.current), 1500);
                }}
                onKeyDown={(e) => {
                  if (e.key === "Enter" && !e.shiftKey) {
                    e.preventDefault();
                    submit(input);
                  }
                }}
                placeholder="Your question"
              />
              <button type="submit" disabled={!input.trim() || sending} aria-label="Send question" className="ask-send">
                <svg aria-hidden="true" className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M12 19V5M6 11l6-6 6 6" />
                </svg>
              </button>
            </div>
            {remaining < 100 && (
              <p className="mt-1.5 text-right text-soft" aria-live="polite">
                {remaining} characters left
              </p>
            )}
            <p className="mt-1">
              Talk to a person:{" "}
              <a href={PHONE_HREF} className="link inline-flex min-h-11 items-center">
                {PHONE_DISPLAY}
              </a>
            </p>
            <p className="ask-note text-soft">{SMALL_PRINT}</p>
          </form>
        </section>
      )}
    </>
  );
}
