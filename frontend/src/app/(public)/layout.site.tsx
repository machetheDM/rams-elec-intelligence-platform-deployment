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
      <main id="content" className="field-light flex-1 overflow-x-clip">{children}</main>
      <Footer />
      <StickyCallButton />
      <ChatSlot />
    </>
  );
}
