import ChatSlot from "@/components/chat/ChatSlot";
import Footer from "@/components/layout/Footer";
import Navbar from "@/components/layout/Navbar";
import StickyCallButton from "@/components/layout/StickyCallButton";

/**
 * Public-site layout.
 *
 * THE CHAT WIDGET IS OFF BY DEFAULT, and the default build does not ship it.
 *
 * The old ChatWidget POSTed to /api/chatbot — a route handler, which a static
 * export does not have — so it was removed from here. The rebuilt widget posts
 * to NEXT_PUBLIC_CHAT_URL instead: an endpoint the Manager app's API has to
 * provide (docs/integration/website-chat.md). Until it exists, and until the
 * owner decides the chatbot joins the site (it is outside the agreed first cut
 * of public pages plus the enquiry form), the build leaves it out.
 *
 * ChatSlot renders nothing and pulls in none of the widget's code unless the
 * build turns it on; ci.yml searches the export to prove it.
 *
 * On phones the call button and, when the chat is on, "Ask us" share the bottom-right
 * corner side by side.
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
