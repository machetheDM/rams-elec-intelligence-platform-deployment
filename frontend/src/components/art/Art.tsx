import sizes from "@/content/art-sizes.json";

const SIZES = new Map(Object.entries(sizes));

/**
 * One of the site's own rendered pictures, from public/art. Its size is known in advance,
 * so nothing moves when it loads, as long as the width or the height is set: with both on auto
 * it takes up no room until it arrives. Leave `alt` out where the words beside it say the same.
 */
export default function Art({ name, alt = "", className }: { name: string; alt?: string; className?: string }) {
  const [width, height] = SIZES.get(name) ?? [1, 1];
  return (
    // Plain img: already the right size and format for a static export.
    // eslint-disable-next-line @next/next/no-img-element
    <img src={`/art/${name}.webp`} alt={alt} width={width} height={height} loading="lazy" decoding="async" className={className} />
  );
}
