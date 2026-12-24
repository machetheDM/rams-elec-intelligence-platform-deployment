/**
 * next/image loader for the PUBLIC static export.
 *
 * A static export has no image optimiser, so the site build previously set
 * `images.unoptimized`, which serves every image at its original size — a
 * phone on mobile data would download the same 1600px photo as a desktop.
 *
 * Unsplash's CDN (imgix) resizes on request, so this loader asks it for the
 * width next/image wants for each srcset entry, in a modern format. The browser
 * then picks the smallest that fits. That is what keeps photographs compatible
 * with the LCP target.
 *
 * Local files (the logo, and the company's own photos once they are added under
 * public/work/) are returned unchanged: there is nothing to resize them at
 * request time. Components rendering local files pass `unoptimized` so Next
 * does not warn that the loader ignores the width.
 */
export default function imageLoader({
  src,
  width,
  quality,
}: {
  src: string;
  width: number;
  quality?: number;
}): string {
  if (src.startsWith("https://images.unsplash.com/")) {
    const url = new URL(src);
    url.searchParams.set("w", String(width));
    url.searchParams.set("q", String(quality ?? 60));
    url.searchParams.set("auto", "format");
    url.searchParams.set("fit", "crop");
    return url.toString();
  }
  return src;
}
