import { Fragment } from "react";

import ChatSlot from "@/components/chat/ChatSlot";
import Footer from "@/components/layout/Footer";
import Navbar from "@/components/layout/Navbar";
import StickyCallButton from "@/components/layout/StickyCallButton";

/**
 * Public-site layout.
 *
 * The chat answers in the visitor's own browser, because a static export has no server
 * to answer from (lib/chat/engine.ts). On phones "Ask us" and the call button share the
 * bottom-right corner side by side.
 *
 * Navbar and Footer live here rather than in the root layout, so the private
 * app's admin and portal pages — which have their own headers — do not get the
 * public navbar drawn over them.
 */
export default function PublicLayout({ children }: { children: React.ReactNode }) {
  return (
    <>
      <Navbar />
      {/* Clipped sideways: a scroll scene's parts start outside the screen, and on a phone a
          page wider than the screen carries the floating buttons off its edge. */}
      <main id="content" className="field-light flex-1 overflow-x-clip">
        {/* Not {children} alone: the page waits for error.site.tsx, a file of its own. When that arrives
            just as React reaches <main>, React compares <main> with its own first child and draws the
            whole page again (react issue 37584, fixed in 19.3; Next 15 brings its own 19.2). A Fragment
            with a key does the waiting instead, and is not compared with anything. */}
        <Fragment key="page">{children}</Fragment>
      </main>
      <Footer />
      <StickyCallButton />
      <ChatSlot />
    </>
  );
}
