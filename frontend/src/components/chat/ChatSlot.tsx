"use client";

import dynamic from "next/dynamic";
import type { ComponentType } from "react";

import { orWithout } from "@/lib/without";

// The styles come with the page, only the widget comes later. While they came with the widget, React
// held the whole page still until they were there, and every letter typed into the quote form was lost.
import "./chat.css";

/**
 * Where the public layout mounts the chat widget.
 *
 * ON UNLESS A BUILD TURNS IT OFF with NEXT_PUBLIC_CHAT_ENABLED=false. It used to be the
 * other way round, because the chat needed a server. The site went live on 28 December
 * 2026 from the normal build, which left the chat out, and nobody noticed. Now
 * build-site.mjs and ci.yml fail when the chat should be in the export and is not.
 *
 * Importing ChatWidget straight into the layout behind `{CHAT_ENABLED && ...}`
 * hid it but still SHIPPED it: Next bundles every client component a layout
 * imports, rendered or not (found by searching out/, 2026-12-22). Here the
 * condition is a compile-time constant (next.config.ts always defines
 * NEXT_PUBLIC_CHAT_ENABLED), so in an "off" build the bundler drops the branch
 * and never follows the import().
 *
 * Keep the comparison written out exactly like this. Moving it into a constant in
 * another module puts the widget back in every build.
 */
const ChatWidget =
  process.env.NEXT_PUBLIC_CHAT_ENABLED === "true"
    ? dynamic(() => orWithout<{ default: ComponentType }>(() => import("./ChatWidget"), { default: () => null }), {
        ssr: false,
      })
    : null;

export default function ChatSlot() {
  return ChatWidget ? <ChatWidget /> : null;
}
