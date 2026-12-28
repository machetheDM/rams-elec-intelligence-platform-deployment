"use client";

import { useEffect } from "react";

/** For browsers that do not yet open a <details> when a link points at the answer in it. */
export default function OpenLinked() {
  useEffect(() => {
    const open = () => {
      const target = document.getElementById(window.location.hash.slice(1));
      const box = target?.closest("details");
      if (!target || !box || box.open) return;
      box.open = true;
      target.scrollIntoView();
    };
    open();
    window.addEventListener("hashchange", open);
    return () => window.removeEventListener("hashchange", open);
  }, []);
  return null;
}
