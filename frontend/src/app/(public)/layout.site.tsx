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
 * StickyCallButton keeps the bottom-right corner on phones; the chat launcher,
 * when on, sits above it.
 *
 * Navbar and Footer live here rather than in the root layout, so the private
 * app's admin and portal pages — which have their own headers — do not get the
 * public navbar drawn over them.
 */
export default function PublicLayout({ children }: { children: React.ReactNode }) {
  return (
    <>
      <Navbar />
      <main id="content" className="field-light flex-1">{children}</main>
      <Footer />
      <StickyCallButton />
      <ChatSlot />
    </>
  );
}
