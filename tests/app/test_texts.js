"use strict";
// Review 2026-12-14, bevinding 10 en 11: geen CEFR-niveaus op basis van lessen, geen Claude-meldingen.
const assert = require("node:assert/strict");
const { test } = require("node:test");
const fs = require("node:fs");
const path = require("node:path");
const { makeServer, openApp } = require("./harness");

const html = fs.readFileSync(path.resolve(__dirname, "../../app/web/index.html"), "utf8");

test("geen CEFR-labels in de app", () => {
  for (const bad of ["(A0", "(A1", "(A2", "(B1", "B1-B2", '"A2"', '"B1"']) assert.ok(!html.includes(bad), bad);
});

test("geen meldingen over Claude bij de gesprekspartner", () => {
  assert.ok(!/claude\.ai om te praten|werkt via Claude|Claude was even/.test(html));
});

test("gesprekspagina toont neutraal niveau zonder fouten", async () => {
  const app = await openApp(makeServer(), { user: "halil" });
  const tab = [...app.window.document.querySelectorAll("button, a")].find(b => /Praten|Praat/.test(b.textContent));
  assert.ok(tab, "knop naar de gesprekspartner");
  tab.click();
  const tekst = app.window.document.getElementById("view").textContent;
  assert.match(tekst, /net begonnen|niveau \d+/);
  assert.match(tekst, /niet ingesteld/);
  assert.deepEqual(app.errors.map(e => e.message), []);
  app.close();
});
