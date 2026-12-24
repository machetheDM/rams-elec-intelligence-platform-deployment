/**
 * Chat API client — pure data-fetching, no React and no markup.
 *
 * One request shape and one response shape, used by both builds:
 *
 *   Public site (static export, no server):  the browser POSTs straight to
 *     CHAT_URL, an endpoint the Manager app's API must provide on an origin the
 *     site's CSP allows (connect-src 'self' https://api.ramsatelec.co.za).
 *     NO KEY is sent, because anything this bundle held would be public. The
 *     contract is docs/integration/website-chat.md.
 *
 *   Private app:  the portal page POSTs to the same-origin /api/chatbot route,
 *     which holds the chat service's X-API-Key server-side. That route is also
 *     the reference for what the Manager app's endpoint has to do.
 *
 * The response is treated as untrusted. It is checked field by field, the
 * reply is rendered as plain text by the widget (never as HTML), and links in
 * the UI come from lib/company.ts, never from the server. Anything malformed is
 * "unavailable", which shows the phone number — never a guess.
 */

// ---------------------------------------------------------------------------
// Configuration — inlined at build time (NEXT_PUBLIC_*), as a static export needs
// ---------------------------------------------------------------------------

/** Where the public widget sends questions. Empty means there is nowhere to send them. */
export const CHAT_URL = process.env.NEXT_PUBLIC_CHAT_URL ?? "";

/** Same-origin route used by the private app's portal page. */
export const PRIVATE_CHAT_ROUTE = "/api/chatbot";

/** The visitor-facing limit. The service rejects anything longer. */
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
  /** Model down, slow, switched off, rate-limited, unreachable or malformed. */
  | { kind: "unavailable" };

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

/**
 * Ask one question.
 *
 * `history` is the visitor's own EARLIER QUESTIONS, not the conversation: the
 * service never accepts assistant turns from a browser, because a forged one is
 * the easiest way to put words in the model's mouth.
 */
export async function sendChatMessage(
  endpoint: string,
  message: string,
  history: string[] = [],
): Promise<ChatResult> {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), TIMEOUT_MS);
  try {
    const res = await fetch(endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message: message.slice(0, MAX_QUESTION_CHARS),
        history: history.slice(-MAX_HISTORY),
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
}
