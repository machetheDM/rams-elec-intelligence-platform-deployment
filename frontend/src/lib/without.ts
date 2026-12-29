/**
 * Fetch a part of the site that a page can do without: the chat, the search.
 *
 * On a weak phone connection a file sometimes does not arrive. Uncaught, that makes React
 * give up on the WHOLE page: until 29 December 2026 one lost chat file left a black screen
 * without a phone number. So ask again, and in the end do without. Never pass a bare
 * import() to dynamic().
 */
export async function orWithout<Part>(
  load: () => Promise<Part>,
  without: Part,
  waits: readonly number[] = [2_000, 10_000],
): Promise<Part> {
  for (const wait of waits) {
    try {
      return await load();
    } catch {
      await new Promise((resolve) => setTimeout(resolve, wait));
    }
  }
  return load().catch(() => without);
}
