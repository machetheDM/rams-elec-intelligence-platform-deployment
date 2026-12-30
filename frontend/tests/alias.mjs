// Lets Node run the site's own TypeScript: "@/x" is src/x, as in tsconfig.json.
//   npm test
import { registerHooks } from "node:module";

registerHooks({
  resolve(specifier, context, next) {
    if (!specifier.startsWith("@/")) return next(specifier, context);
    const json = specifier.endsWith(".json");
    const url = new URL(`../src/${specifier.slice(2)}${json ? "" : ".ts"}`, import.meta.url).href;
    return json ? { ...next(url, context), importAttributes: { type: "json" } } : next(url, context);
  },
});
