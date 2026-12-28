"use client";

import dynamic from "next/dynamic";

/**
 * Where the public layout mounts the chat widget — or nothing at all.
 *
 * Importing ChatWidget straight into the layout behind `{CHAT_ENABLED && ...}`
 * hid it but still SHIPPED it: Next bundles every client component a layout
 * imports, rendered or not (found by searching out/, 2026-12-22). Here the
 * condition is a compile-time constant (next.config.ts always defines
 * NEXT_PUBLIC_CHAT_ENABLED), so in an "off" build the bundler drops the branch
 * and never follows the import(). ci.yml checks the export for the widget's text.
 *
 * Keep the comparison written out exactly like this. Moving it into a constant in
 * another module puts the widget back in every build.
 */
const ChatWidget =
  process.env.NEXT_PUBLIC_CHAT_ENABLED === "true"
    ? dynamic(() => import("./ChatWidget"), { ssr: false })
    : null;

export default function ChatSlot() {
  return ChatWidget ? <ChatWidget /> : null;
}
