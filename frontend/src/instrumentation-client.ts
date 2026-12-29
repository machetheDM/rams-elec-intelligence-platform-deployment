/**
 * Next runs this before anything else on a page. "ramsatelec.co.za//services" is a common slip in a
 * link. The host serves the page, but Next takes "//services" for another website and gives up,
 * which left a black screen.
 */
const { pathname, search, hash } = window.location;
if (pathname.startsWith("//")) {
  window.history.replaceState(null, "", pathname.replace(/^\/+/, "/") + search + hash);
}

export {};
