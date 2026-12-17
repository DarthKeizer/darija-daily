"use strict";

const assert = require("node:assert/strict");
const { test } = require("node:test");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const { makeServer, openApp } = require("./harness");

const WEB = path.join(__dirname, "..", "..", "app", "web");

test("een les begint met herkennen (keuzeknoppen), niet alleen met tegels", async () => {
  const app = await openApp(makeServer(), { user: "fase2-types" });
  const d = app.window.document;
  d.querySelector('[data-l="greet"]').click();
  d.getElementById("pr").click();
  assert.ok(d.querySelectorAll("#view .opt").length >= 2, "eerste vraag heeft keuzes");
  assert.equal(d.querySelectorAll("#tl button").length, 0, "eerste vraag is geen tegelvraag");
  assert.deepEqual(app.errors.map(e => e.message), []);
  app.close();
});

test("elke gerichte contrasttegel hoort bij een bestaand item en een bestaand cursuswoord", () => {
  const html = fs.readFileSync(path.join(WEB, "index.html"), "utf8");
  const m = html.match(/const TILE_CONTRASTS=(\{[\s\S]*?\n\});/);
  assert.ok(m, "TILE_CONTRASTS gevonden");
  const contrasts = vm.runInNewContext("(" + m[1] + ")");
  const ctx = { window: {} };
  vm.createContext(ctx);
  const files = [...html.matchAll(/<script src="(course\d*\.js)"><\/script>/g)].map(x => x[1]);
  for (const f of files) vm.runInContext(fs.readFileSync(path.join(WEB, f), "utf8"), ctx);
  const keys = new Set(), words = new Set();
  for (const l of ctx.window.COURSE) for (const w of l.w) {
    keys.add(l.id + "|" + w[1]);
    for (const t of w[1].replace(/…/g, "").split(/\s+/)) words.add(t);
  }
  for (const [k, list] of Object.entries(contrasts)) {
    assert.ok(keys.has(k), "item bestaat: " + k);
    for (const c of list) assert.ok(words.has(c.word), "tegel staat in de cursus: " + c.word);
  }
});
