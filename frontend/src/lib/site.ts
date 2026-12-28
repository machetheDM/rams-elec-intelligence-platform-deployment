/** The site's own address, and its pages: one list for the footer and the search. */
export const SITE_URL = "https://ramsatelec.co.za";

/**
 * A town goes to another page behind a "#", because a browser keeps that part of an address
 * to itself. Behind a "?" it was sent to the host with the next page, before anybody had
 * pressed anything (Next fetches the pages it sees links to). /privacy says it is not sent.
 */
export const withTown = (page: "/areas" | "/inquire", town: string) => `${page}#town=${encodeURIComponent(town)}`;

/** The town in this page's address. Cut short: anybody can write a link. */
export const townInAddress = () =>
  new URLSearchParams(window.location.hash.slice(1)).get("town")?.trim().slice(0, 60) || null;

export interface SitePage {
  href: string;
  title: string;
  /** One line under the title in the search results. */
  about: string;
  /** Other words people use for it. Searched, never shown. */
  also?: string;
}

export const PAGES: readonly SitePage[] = [
  { href: "/services", title: "All services", about: "What we do, and who we do it for.", also: "repairs installation" },
  { href: "/gallery", title: "The work we do", about: "The kinds of work, in photographs.", also: "gallery photos pictures projects" },
  { href: "/areas", title: "Where we work", about: "Every town in Limpopo, and Pretoria. Check yours.", also: "area areas town near me location map" },
  { href: "/questions", title: "Questions and answers", about: "What people ask us before a job.", also: "faq help" },
  { href: "/inquire", title: "Ask for a quote", about: "Tell us what needs fixing and we will come back to you.", also: "price prices cost enquiry book form" },
  { href: "/#contact", title: "Phone, email, address and hours", about: "How to reach us.", also: "contact call number open opening times whatsapp" },
  { href: "/#about", title: "About Rams @Elec", about: "Who we are and what you can hold us to.", also: "company insured licensed" },
  { href: "/#how-it-works", title: "How a job goes", about: "The four steps, from your call to the handover.", also: "process steps" },
  { href: "/privacy", title: "Privacy and cookies", about: "What happens to your details, and what is kept on your device.", also: "popia data personal cookie" },
  { href: "/terms", title: "Terms of use", about: "What this site is, and what it is not.", also: "legal conditions" },
  { href: "/accessibility", title: "Accessibility", about: "How the site is built for everybody, and what to do if it fails you.", also: "disability screen reader keyboard" },
];
