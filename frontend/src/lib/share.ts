import type { Metadata } from "next";

/**
 * The picture and title shown when a page's link is sent on WhatsApp, Facebook
 * and the like. One picture per page, in public/brand/share/, made from the
 * site's own rendered pictures at 1200 x 630 by tools/site-renders/share.mjs.
 *
 * Next replaces the whole openGraph object when a page sets its own, so this
 * returns a complete one rather than only the parts that differ.
 */
export function shareAs(
  page: "home" | "services" | "gallery" | "inquire",
  title: string,
): Pick<Metadata, "openGraph" | "twitter"> {
  const image = { url: `/brand/share/${page}.jpg`, width: 1200, height: 630, alt: title };
  return {
    openGraph: {
      title,
      siteName: "Rams @Elec",
      locale: "en_ZA",
      type: "website",
      images: [image],
    },
    twitter: { card: "summary_large_image", title, images: [image.url] },
  };
}
