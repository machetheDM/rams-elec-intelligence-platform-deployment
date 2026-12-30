import widths from "@/content/photo-widths.json";

/**
 * next/image loader for the PUBLIC static export.
 *
 * A static export has no image optimiser, so every photograph was made in a few
 * widths beforehand (tools/site-photos/publish.py). For each width next/image asks
 * for, this answers with the smallest copy that fills it, so a phone on mobile
 * data does not download the picture of a desktop. The same list of widths is in
 * next.config.ts, so the two agree.
 *
 * Other local files (the logo, the drawings) come back unchanged. Components
 * rendering those pass `unoptimized`, or Next warns that the width is ignored.
 */
export default function imageLoader({ src, width }: { src: string; width: number }): string {
  const photo = /^(\/photos\/.+)-\d+\.webp$/.exec(src);
  if (!photo) return src;
  return `${photo[1]}-${widths.find((w) => w >= width) ?? Math.max(...widths)}.webp`;
}
