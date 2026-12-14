"use strict";
// Review 2026-12-14, bevinding 9: fout beantwoorde woorden tellen niet als beheerst.
const assert = require("node:assert/strict");
const { test } = require("node:test");
const { makeServer, openApp } = require("./harness");

test("gezien versus beheerst", async () => {
  const app = await openApp(makeServer(), { user: "halil" });
  const w = app.window, T = app.T();
  const les = w.COURSE[0], keys = les.w.map(x => les.id + "|" + x[1]);
  T.edit(S => {
    keys.forEach((k, i) => { S.srs[k] = { b: 2, d: "2026-12-20", s: 4, D: 5, L: 0, t: "2026-12-14" }; });
    S.srs[keys[0]] = { b: 0, d: "2026-12-14", s: 0.5, D: 6.5, L: 1, t: "2026-12-14" }; // fout beantwoord
  });
  assert.equal(T.doneP(les.id), 100, "gezien: alle woorden gevraagd");
  assert.ok(T.masteredP(les.id) < 100, "beheerst: het foute woord telt niet");
  T.edit(S => { S.srs[keys[0]].b = 1; });
  assert.ok(T.masteredP(les.id) < 100, "één keer goed is nog niet beheerst");
  T.edit(S => { S.srs[keys[0]].b = 2; });
  assert.equal(T.masteredP(les.id), 100);
  assert.deepEqual(app.errors.map(e => e.message), []);
  app.close();
});
