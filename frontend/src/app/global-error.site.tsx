"use client";

import Broken from "@/components/layout/Broken";

import "./globals.css";

/** The frame around the pages broke, so this brings its own. Next asks for <html> and <body> here. */
export default function GlobalError() {
  return (
    <html lang="en-ZA" className="dark">
      <body className="flex min-h-screen flex-col bg-industrial-950 font-sans antialiased">
        <title>Rams @Elec</title>
        <header className="field-dark">
          <p translate="no" className="wrap py-5 font-display text-title">
            Rams <span className="text-accent">@Elec</span>
          </p>
        </header>
        <main id="content" className="field-light flex-1">
          <Broken />
        </main>
      </body>
    </html>
  );
}
