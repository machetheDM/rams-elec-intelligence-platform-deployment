import { NextRequest, NextResponse } from "next/server";

/**
 * Server-side proxy for the chat service — PRIVATE APP ONLY.
 *
 * The public site is a static export and has no route handlers; it talks to an
 * endpoint on the Manager app's API instead (docs/integration/website-chat.md).
 * This route does locally what that endpoint must do in production:
 *
 *   - hold the chat service's X-API-Key server-side (never in the browser);
 *   - forward the body unchanged — the service validates it and rejects any
 *     field it does not know, so nothing is spread or added here;
 *   - turn "service unreachable" into 503, never a 500 or a hang.
 */

const CHATBOT_SERVICE_URL = process.env.CHATBOT_SERVICE_URL || "http://localhost:8003";
const INTERNAL_API_KEY = process.env.INTERNAL_API_KEY || "rams-elec-frontend-2026";

const UNAVAILABLE = { kind: "unavailable", reason: "proxy", reply: "", sources: [] };

export async function POST(request: NextRequest) {
  let body: unknown;
  try {
    body = await request.json();
  } catch {
    return NextResponse.json({ error: "Body must be JSON" }, { status: 400 });
  }

  let res: Response;
  try {
    res = await fetch(`${CHATBOT_SERVICE_URL}/chatbot/site`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-API-Key": INTERNAL_API_KEY,
      },
      body: JSON.stringify(body),
      signal: AbortSignal.timeout(15_000),
    });
  } catch {
    // A downed or slow service is an expected state, not a crash.
    return NextResponse.json(UNAVAILABLE, { status: 503 });
  }

  try {
    const data = await res.json();
    return NextResponse.json(data, { status: res.status });
  } catch {
    return NextResponse.json(UNAVAILABLE, { status: 503 });
  }
}
