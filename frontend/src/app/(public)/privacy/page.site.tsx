import SavedHere from "@/components/consent/SavedHere";
import LegalPage, { type Part } from "@/components/layout/LegalPage";
import { ADDRESS_LINES, EMAIL, EMAIL_HREF, PHONE_DISPLAY, PHONE_HREF } from "@/lib/company";
import { ANSWER_COOKIE, ANSWER_DAYS, KEEP_DAYS, SAVED } from "@/lib/remember";
import { shareAs } from "@/lib/share";

/**
 * Privacy and cookies: what section 18 of the Protection of Personal Information Act (POPIA)
 * asks a company to say when it collects somebody's details.
 *
 * Every sentence states something that can be checked: the enquiry contract with the Manager
 * app (what is stored, what is not), lib/remember.ts (what is kept on the device) and the
 * site's own headers. If one of those changes, change this page with it, and the date.
 *
 * THE COMPANY MUST READ THIS BEFORE IT IS PUBLISHED. It also has to decide how long an
 * enquiry that never became a job is kept, and to name its information officer.
 */
export const metadata = {
  title: "Privacy and cookies",
  description: "What Rams @Elec does with the details you send, what this site keeps on your device, and how to have it deleted.",
  alternates: { canonical: "/privacy" },
  ...shareAs("home", "Privacy and cookies: Rams @Elec"),
};

const phone = (
  <a href={PHONE_HREF} className="link">
    {PHONE_DISPLAY}
  </a>
);
const email = (
  <a href={EMAIL_HREF} className="link">
    {EMAIL}
  </a>
);

const PARTS: Part[] = [
  {
    id: "short",
    title: "In short",
    body: (
      <ul>
        <li>We ask for your details only when you want us to contact you, and use them for that.</li>
        <li>There are no adverts and no tracking on this site.</li>
        <li>Nothing about you is remembered on your device unless you say yes.</li>
        <li>You can ask us what we hold about you, and to correct or delete it.</li>
      </ul>
    ),
  },
  {
    id: "who",
    title: "Who is responsible",
    body: (
      <p>
        Rams @Elec, {ADDRESS_LINES.join(", ")}. Phone {phone} or write to {email} about anything on
        this page.
      </p>
    ),
  },
  {
    id: "enquiry",
    title: "When you send an enquiry",
    body: (
      <>
        <h3>What we ask for</h3>
        <p>
          Your name, phone number, town or suburb, the kind of work, and what is wrong. Your email
          address and how you would like us to reply are up to you. We also store the time, the page
          you sent it from, and which wording of the permission you agreed to. We do not store your
          internet address or anything about your browser with it.
        </p>
        <h3>What we use it for</h3>
        <p>
          To contact you about that enquiry, to prepare a quote, and to do the work if you accept it.
          We do not use it for marketing, and we do not sell it.
        </p>
        <h3>Do you have to give it?</h3>
        <p>
          No. No law makes you. But without the fields marked * we cannot answer an enquiry sent
          from this site. You can phone us instead.
        </p>
        <h3>Where it goes</h3>
        <p>
          Into our own job system, on a server in South Africa, where only our staff can read it. We
          also get a copy by email, and the service that carries that email may handle it outside
          South Africa. The companies that run our server and our email handle it on our behalf.
        </p>
        <h3>How long we keep it</h3>
        <p>
          While we are dealing with your enquiry and any job that comes from it. You can ask us to
          delete it at any time.
        </p>
      </>
    ),
  },
  {
    id: "chat",
    title: "When you use the chat",
    body: (
      <p>
        The chat works inside your own browser. What you type there is not sent to us or to anybody
        else, and it is gone when you leave the site or reload the page. The site search and the box that
        checks your town do not send what you type either.
      </p>
    ),
  },
  {
    id: "cookies",
    title: "Cookies, and what is kept on your device",
    body: (
      <>
        <p>
          This site keeps two things for you, on your own device, if you accept. Keeping them sends
          us nothing. Each is deleted {KEEP_DAYS} days after you typed it, the next time you open the
          site.
        </p>
        <ul>
          {SAVED.map(({ key, what, why }) => (
            <li key={key}>
              <strong>{what}.</strong> {why}
            </li>
          ))}
        </ul>
        <p>
          Your answer is kept in one cookie, called <code>{ANSWER_COOKIE}</code>, for {ANSWER_DAYS} days,
          so that we do not ask on every page. It holds the word yes or no. If your browser sends the
          Global Privacy Control signal, we take that as a no and do not ask.
        </p>
        <SavedHere />
      </>
    ),
  },
  {
    id: "others",
    title: "Other companies that help show this site",
    body: (
      <>
        <p>
          <strong>Cloudflare</strong> delivers the site and protects it from attacks. Like any host,
          it sees the internet address of whoever visits.
        </p>
        <p>
          <strong>Unsplash</strong> supplies the photographs. Your browser fetches them from
          Unsplash, so Unsplash sees your internet address too. It is not told your name or which
          page you are on beyond this site’s address.
        </p>
      </>
    ),
  },
  {
    id: "rights",
    title: "What you can ask of us",
    body: (
      <>
        <p>
          Under the Protection of Personal Information Act you can ask what we hold about you, have
          it corrected or deleted, object to how we use it, and take back a permission you gave. Phone{" "}
          {phone} or write to {email}.
        </p>
        <p>
          If you are not satisfied with our answer, you can complain to the Information Regulator:
          Woodmead North Office Park, 54 Maxwell Drive, Woodmead, Johannesburg, 2191. Phone{" "}
          <a href="tel:0800017160" className="link">
            0800 017 160
          </a>{" "}
          (toll free) or{" "}
          <a href="tel:0100235200" className="link">
            010 023 5200
          </a>
          , email{" "}
          <a href="mailto:enquiries@inforegulator.org.za" className="link">
            enquiries@inforegulator.org.za
          </a>
          , or see{" "}
          <a href="https://inforegulator.org.za" rel="noopener" className="link">
            inforegulator.org.za
          </a>
          .
        </p>
      </>
    ),
  },
];

export default function PrivacyPage() {
  return (
    <LegalPage
      title="Privacy and cookies"
      intro="What happens to the details you give us, and what this site keeps on your phone or computer."
      trail={[{ name: "Privacy and cookies", href: "/privacy" }]}
      updated="28 December 2026"
      parts={PARTS}
    />
  );
}
