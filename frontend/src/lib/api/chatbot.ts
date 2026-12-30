/**
 * Where a question goes, and what comes back — no React and no markup.
 *
 *   Public site:   to lib/chat/engine.ts, in the visitor's own browser. The site is a
 *     static export with no server, and this needs none. Nothing is sent anywhere.
 *
 *   Private app:   to the same-origin /api/chatbot route, which holds the chat service's
 *     X-API-Key and can use a language model.
 *
 *   Public site, only if a build names a NEXT_PUBLIC_CHAT_URL:   to that address, so that
 *     the owner can have the language model on the site one day. No such address exists
 *     today. docs/integration/website-chat.md says what it would have to do.
 *
 * A server's reply is treated as untrusted. It is checked field by field, the widget
 * renders it as plain text (never as HTML), and links in the UI come from lib/company.ts,
 * never from the server. Anything malformed is "unavailable", which shows the phone
 * number, never a guess.
 */

// ---------------------------------------------------------------------------
// Configuration — inlined at build time (NEXT_PUBLIC_*), as a static export needs
// ---------------------------------------------------------------------------

/** A server for the public chat. Empty, as it normally is: the browser answers by itself. */
export const CHAT_URL = process.env.NEXT_PUBLIC_CHAT_URL ?? "";

/** The visitor-facing limit. The service rejects anything longer, and the browser's copy cuts it. */
export const MAX_QUESTION_CHARS = 500;

/** Earlier questions sent for context. The service accepts at most this many. */
export const MAX_HISTORY = 3;

/** A slow answer is treated exactly like no answer. The service's own model timeout is 12s. */
const TIMEOUT_MS = 15_000;

// ---------------------------------------------------------------------------
// Types
// ---------------------------------------------------------------------------

export type ReplyKind = "answer" | "refusal" | "emergency" | "no_answer";

export interface ChatSource {
  id: string;
  title: string;
}

export type ChatResult =
  | { kind: ReplyKind; reason: string | null; reply: string; sources: ChatSource[] }
  /** Unreachable, slow, switched off, rate-limited or malformed. */
  | { kind: "unavailable" };

/**
 * Ask one question.
 *
 * `earlier` is the visitor's own EARLIER QUESTIONS, not the conversation: a server never
 * accepts assistant turns from a browser, because a forged one is the easiest way to put
 * words in a model's mouth.
 */
export type Ask = (question: string, earlier: string[]) => Promise<ChatResult>;

const REPLY_KINDS: ReadonlySet<string> = new Set(["answer", "refusal", "emergency", "no_answer"]);

function parseSources(value: unknown): ChatSource[] {
  if (!Array.isArray(value)) return [];
  return value
    .filter(
      (s): s is ChatSource =>
        typeof s === "object" &&
        s !== null &&
        typeof (s as ChatSource).id === "string" &&
        typeof (s as ChatSource).title === "string",
    )
    .slice(0, 4)
    .map((s) => ({ id: s.id.slice(0, 80), title: s.title.slice(0, 80) }));
}

/** Exported for tests and for the private route; never trusts the shape. */
export function parseChatResponse(data: unknown): ChatResult {
  if (typeof data !== "object" || data === null) return { kind: "unavailable" };
  const { kind, reason, reply, sources } = data as Record<string, unknown>;
  if (typeof kind !== "string" || !REPLY_KINDS.has(kind)) return { kind: "unavailable" };
  if (typeof reply !== "string" || reply.trim() === "" || reply.length > 2000) {
    return { kind: "unavailable" };
  }
  return {
    kind: kind as ReplyKind,
    reason: typeof reason === "string" ? reason : null,
    reply,
    sources: parseSources(sources),
  };
}

const loadEngine = () => import("@/lib/chat/engine");

/** Fetch the engine before it is needed. A failure shows when a question is asked. */
export const getReady = () => void loadEngine().catch(() => undefined);

/** Answer in this browser. */
export const askHere: Ask = async (question, earlier) => {
  try {
    const { answer } = await loadEngine();
    return answer(question, earlier);
  } catch {
    // The file did not arrive: no connection, or the site was updated under an open page.
    return { kind: "unavailable" };
  }
};

/** Ask a server. */
export const askServer =
  (endpoint: string): Ask =>
  async (question, earlier) => {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), TIMEOUT_MS);
    try {
      const res = await fetch(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: question.slice(0, MAX_QUESTION_CHARS),
          history: earlier.slice(-MAX_HISTORY),
        }),
        signal: controller.signal,
        // No cookies or credentials: the endpoint is public and stateless.
        credentials: "omit",
      });
      if (!res.ok) return { kind: "unavailable" };
      return parseChatResponse(await res.json());
    } catch {
      // Network error, CORS refusal, CSP block, timeout, invalid JSON.
      return { kind: "unavailable" };
    } finally {
      clearTimeout(timer);
    }
  };
