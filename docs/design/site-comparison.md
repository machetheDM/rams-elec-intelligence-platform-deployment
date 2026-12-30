# What well-known sites have, and what ours got

28 December 2026. The owner asked for our site to be compared with similar sites of world-known
companies, and for what is missing to be built.

## The sites

Opened in a browser and looked through: front page, menu, footer, and where they had them a service
page, a page of questions and the cookie window.

| Kind of company | Sites |
|---|---|
| Electricians and repair franchises | Mr. Electric, One Hour Heating & Air, HomeServe (UK) |
| Air conditioning | Carrier, Daikin South Africa, Trane |
| Commercial refrigeration | Hussmann |
| Backup power | Aggreko South Africa |
| Electrical equipment and buildings | Schneider Electric South Africa, Johnson Controls |

Ideas were taken, not words, pictures or designs. Every sentence, picture and line of code is ours.

## What was missing, and what was built

| They have | We now have | Where |
|---|---|---|
| A cookie window with accept, reject and settings | A small card with two equal buttons. Nothing is kept until somebody accepts, and it does not block the page | `components/consent/CookieChoice.tsx` |
| "Cookie settings" in the footer | The same, and the privacy page shows what is kept on the device, with a Delete button for each | `CookieSettings.tsx`, `SavedHere.tsx` |
| A privacy policy | A privacy page written around what this site does | `/privacy` |
| Terms | Terms of use | `/terms` |
| An accessibility statement | One that says what was tested, and how to report a problem | `/accessibility` |
| A large services menu | One with the six services and their pictures. It works by mouse, keyboard and touch, and without scripts | `components/layout/Navbar.tsx` |
| A page for every service | Six pages: what is included, how a job goes, questions, related work | `/services/[service]` |
| "Find a location", a box for a postal code | Check your town: a rule answers, and the form then knows the town | `components/areas/TownFinder.tsx`, `/areas` |
| Search | Search over the whole site, in the browser: nothing typed is sent. Also Ctrl+K | `components/search/SearchDialog.tsx` |
| A page of questions | 16 questions, each with its own link, and the law's source where the law is quoted | `/questions` |
| Pages by kind of customer ("sectors", "markets") | "Who we do it for", on the services page | `lib/customers.ts` |
| Breadcrumbs | On every inside page, in the page and in the data search engines read | `components/layout/Breadcrumbs.tsx` |
| Back to the top, and a footer with the whole site in it | Both | `components/layout/Footer.tsx` |
| A site map for search engines | `sitemap.xml`, written from the pages that were really built, and `robots.txt` | `scripts/build-site.mjs` |
| Company details for search engines | Business, service, questions and breadcrumb data, all from the files the page is drawn from | `lib/schema.ts` |
| An icon on the phone's home screen | Icons, a theme colour and a web app manifest | `public/icons/` |

Three things here are our own, not something noted on those sites:

- **An open sign** (`components/layout/OpenNow.tsx`): "Open until 18:00" or "Opens tomorrow at 07:00",
  worked out in South African time. It never says "closed", because it stands beside the emergency
  line.
- **"Save our number"** (`public/rams-elec.vcf`): a contact card for the phone's address book.
- **A form that remembers.** It follows from the cookie answer: with a yes, an unfinished enquiry is
  still there tomorrow.

## What they have and we left out

Each of these needs a fact only the company can give. None was made up.

| They have | What it needs |
|---|---|
| Reviews and star ratings | Real reviews, from people who agreed to be quoted |
| Guarantees and warranty terms | The company's own terms, in writing |
| Certificates, registration and membership numbers | The numbers, checked against the register |
| Client logos and case studies | Each client's permission and a record of the job |
| Offers, prices and financing | A price list |
| Social media and WhatsApp | The company's own accounts and number |
| Careers and news | Somebody to keep them up to date. An old "latest news" looks worse than none |
| Other languages | A translator. A chat or a page in poor Sepedi or Xitsonga is worse than English. A visitor's own browser can still translate the site, and the site keeps working when it does |
| Tracking and advertising cookies | Nothing. We left them out on purpose, so the cookie card can be short and true |

## Decisions worth explaining

**Is a cookie card needed at all?** Not by itself: before today the site kept nothing on anybody's
device, so there was nothing to ask about. It is there because the owner asked for it and because
there is now something useful to ask: may we remember your town, and an enquiry you have not
finished? The rules it keeps:

- nothing is kept before a yes, tested in a real browser on an empty profile;
- "Decline" and "Accept" are the same size, colour and weight;
- a no is remembered too, so nobody is asked on every page;
- a browser that sends Global Privacy Control has already said no, and is not asked;
- declining later deletes what was kept;
- the answer is one cookie of 180 days. The rest is in the browser's own storage, because a cookie
  would be sent with every request, and ends after 30 days.

**Why no "essential, performance, targeting" list?** Those lists exist because those sites run other
companies' trackers. We run none.

**Why does the town finder not use a map service?** A map service would see every visitor's address.
The list of towns is ours and is already in the page.

**Where do the photographs come from?** Since 29 December 2026, from our own site. They were links to
Unsplash, so Unsplash saw the internet address of everybody who opened a page with a photograph on it,
and the privacy page had to say so. Opening a page now contacts no other company, and the build fails if
a page would.

## Pictures

| | |
|---|---|
| ![The front page on a computer, before and after](new-home-computer.jpg) | ![The services menu](new-menu.jpg) |
| ![The front page on a phone, before and after](new-home-phone.jpg) | ![A service page on a phone](new-service-phone.jpg) |
