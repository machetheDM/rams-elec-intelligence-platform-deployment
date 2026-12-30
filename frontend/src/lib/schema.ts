import {
  ADDRESS_LINES,
  EMAIL,
  HOURS_LINES,
  PHONE_DISPLAY,
  SINCE,
  WHAT_WE_DO,
} from "@/lib/company";
import { WEEK } from "@/lib/hours";
import type { Question } from "@/lib/questions";
import { SERVICE_GROUPS, type ServiceGroup } from "@/lib/services";
import { SITE_URL } from "@/lib/site";

/**
 * The company's facts in the form search engines read (schema.org), so a result can show
 * the hours, the phone number and the questions.
 *
 * Built from the same files as the page, so it cannot say anything the page does not. No
 * rating, review or price range: there is no source for one.
 */
const BUSINESS = `${SITE_URL}/#business`;
const DAY_NAMES = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
const [street, townAndCode, provinceAndCountry] = ADDRESS_LINES;
const [town, code] = townAndCode.split(", ");

const AREA = [
  { "@type": "AdministrativeArea", name: "Limpopo, South Africa" },
  { "@type": "City", name: "Pretoria, South Africa" },
];

export const business = {
  "@context": "https://schema.org",
  "@type": ["Electrician", "HVACBusiness"],
  "@id": BUSINESS,
  name: "Rams @Elec",
  url: `${SITE_URL}/`,
  logo: `${SITE_URL}/icons/icon-512.png`,
  image: `${SITE_URL}/brand/share/home.jpg`,
  description: WHAT_WE_DO,
  telephone: PHONE_DISPLAY,
  email: EMAIL,
  foundingDate: String(SINCE),
  address: {
    "@type": "PostalAddress",
    streetAddress: street,
    addressLocality: town,
    postalCode: code,
    addressRegion: provinceAndCountry.split(", ")[0],
    addressCountry: "ZA",
  },
  areaServed: AREA,
  openingHoursSpecification: HOURS_LINES.map((line) => {
    const days = WEEK.filter((d) => d.line === line.days);
    return {
      "@type": "OpeningHoursSpecification",
      dayOfWeek: days.map((d) => DAY_NAMES.at(d.day)),
      opens: days[0].opens,
      closes: days[0].closes,
    };
  }),
  hasOfferCatalog: {
    "@type": "OfferCatalog",
    name: "Services",
    itemListElement: SERVICE_GROUPS.map((s) => ({
      "@type": "Offer",
      itemOffered: { "@type": "Service", name: s.title, url: `${SITE_URL}/services/${s.id}` },
    })),
  },
};

export const serviceSchema = (s: ServiceGroup) => ({
  "@context": "https://schema.org",
  "@type": "Service",
  name: s.title,
  description: s.summary,
  url: `${SITE_URL}/services/${s.id}`,
  provider: { "@id": BUSINESS, "@type": "Electrician", name: "Rams @Elec" },
  areaServed: AREA,
});

export const questionsSchema = (questions: readonly Question[]) => ({
  "@context": "https://schema.org",
  "@type": "FAQPage",
  mainEntity: questions.map((q) => ({
    "@type": "Question",
    name: q.question,
    acceptedAnswer: { "@type": "Answer", text: q.answer },
  })),
});

export interface Crumb {
  name: string;
  href: string;
}
export const crumbsSchema = (trail: readonly Crumb[]) => ({
  "@context": "https://schema.org",
  "@type": "BreadcrumbList",
  itemListElement: trail.map((c, i) => ({
    "@type": "ListItem",
    position: i + 1,
    name: c.name,
    item: `${SITE_URL}${c.href}`,
  })),
});
