"use client";

/**
 * Headless chat state hook — state management only, zero markup.
 *
 * Any chat UI can consume `messages` / `sending` / `sendMessage` without this
 * file changing. Pairs with `@/lib/api/chatbot`, which finds the answer.
 *
 * Two rules live here rather than in a component, so no UI can forget them:
 *
 *  1. Only questions that got a real answer are sent back as context. A turn
 *     that was refused (an injection attempt, or a message carrying a phone
 *     number) is never used again.
 *  2. When there is no answer to show, the words are written here from
 *     lib/company.ts, not taken from a server — so the phone number on the
 *     failure path is always the real one.
 *
 * Nothing is persisted: no localStorage, no cookies. The conversation lives as
 * long as the page does.
 */

import { useCallback, useRef, useState } from "react";

import { PHONE_DISPLAY } from "@/lib/company";
import { MAX_HISTORY, type Ask, type ChatSource, type ReplyKind } from "@/lib/api/chatbot";

export type DisplayKind = ReplyKind | "unavailable" | "greeting";

export interface ChatDisplayMessage {
  role: "user" | "assistant";
  content: string;
  kind?: DisplayKind;
  sources?: ChatSource[];
}

export interface UseChatbotResult {
  messages: ChatDisplayMessage[];
  sending: boolean;
  sendMessage: (text: string) => Promise<void>;
}

/** Some answers come back in milliseconds. Without a short beat the "writing" sign only flickers. */
const SHORTEST_WAIT_MS = 600;

export const UNAVAILABLE_TEXT =
  `I can't answer right now. Please phone us on ${PHONE_DISPLAY}, or ask for a quote on this site.`;

/** `ask` must be the same function on every render: make it once, outside the component. */
export function useChatbot(
  ask: Ask,
  initialMessages: ChatDisplayMessage[] = [],
): UseChatbotResult {
  const [messages, setMessages] = useState<ChatDisplayMessage[]>(initialMessages);
  const [sending, setSending] = useState(false);
  // Questions that received an answer, oldest first. A ref, not state: it
  // never drives rendering.
  const answered = useRef<string[]>([]);

  const sendMessage = useCallback(
    async (text: string) => {
      const question = text.trim();
      if (!question || sending) return;

      setMessages((prev) => [...prev, { role: "user", content: question }]);
      setSending(true);

      const [result] = await Promise.all([
        ask(question, answered.current.slice(-MAX_HISTORY)),
        new Promise((done) => setTimeout(done, SHORTEST_WAIT_MS)),
      ]);

      if (result.kind === "unavailable") {
        setMessages((prev) => [
          ...prev,
          { role: "assistant", content: UNAVAILABLE_TEXT, kind: "unavailable" },
        ]);
      } else {
        if (result.kind === "answer") {
          answered.current = [...answered.current, question].slice(-MAX_HISTORY);
        }
        setMessages((prev) => [
          ...prev,
          {
            role: "assistant",
            content: result.reply,
            kind: result.kind,
            sources: result.sources,
          },
        ]);
      }
      setSending(false);
    },
    [ask, sending],
  );

  return { messages, sending, sendMessage };
}
