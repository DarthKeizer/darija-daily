"use strict";
// Review 2026-12-14, bevinding 7 + aanvullingen: samenvoegen van voortgang tussen apparaten.
const assert = require("node:assert/strict");
const { test } = require("node:test");
const { makeServer, openApp } = require("./harness");

let app, merge;
const plain = x => JSON.parse(JSON.stringify(x)); // objecten uit jsdom komen uit een andere "realm"
test("app laden", async () => {
  app = await openApp(makeServer(), { user: "halil" });
  merge = app.T().merge;
  assert.equal(typeof merge, "function");
});

test("een fout van vandaag wint van een oudere goede score", () => {
  const oud = { srs: { "a|salam": { b: 3, d: "2026-12-20", s: 8, D: 4, L: 0, t: "2026-12-10" } }, done: {}, mine: [] };
  const nieuw = { srs: { "a|salam": { b: 0, d: "2026-12-14", s: 2, D: 5.5, L: 1, t: "2026-12-14" } }, done: {}, mine: [] };
  assert.equal(merge(oud, nieuw).srs["a|salam"].L, 1);
  assert.equal(merge(nieuw, oud).srs["a|salam"].L, 1);
});

test("zelfde dag: de versie met de fout wint", () => {
  const goed = { srs: { k: { b: 2, d: "2026-12-16", L: 0, t: "2026-12-14" } }, mine: [] };
  const fout = { srs: { k: { b: 0, d: "2026-12-14", L: 1, t: "2026-12-14" } }, mine: [] };
  assert.equal(merge(goed, fout).srs.k.b, 0);
});

test("oude records zonder t: de oude regel (hoogste reeks)", () => {
  const a = { srs: { k: { b: 1, d: "2026-12-15" } }, mine: [] }, b = { srs: { k: { b: 2, d: "2026-12-16" } }, mine: [] };
  assert.equal(merge(a, b).srs.k.b, 2);
  assert.equal(merge(b, a).srs.k.b, 2);
});

test("eigen woorden van beide apparaten blijven", () => {
  const a = { srs: {}, mine: [["", "fin ghadi", "waar ga je heen"]] };
  const b = { srs: {}, mine: [["", "wakha", "goed"]] };
  assert.deepEqual(plain(merge(a, b).mine.map(w => w[1]).sort()), ["fin ghadi", "wakha"]);
  assert.deepEqual(plain(merge(b, a).mine.map(w => w[1]).sort()), ["fin ghadi", "wakha"]);
});

test("na wissen (nieuwere r) komt oude voortgang niet terug, en de oude kant staat in de reserve", () => {
  const oud = { xp: 500, srs: { k: { b: 3, d: "2026-12-20", t: "2026-12-10" } }, done: { l1: 100 }, mine: [], r: 0 };
  const gewist = { xp: 0, srs: {}, done: {}, mine: [], r: 1765700000000 };
  const m = merge(oud, gewist);
  assert.equal(m.xp, 0);
  assert.deepEqual(plain(m.srs), {});
  const reserve = JSON.parse(app.window.localStorage.getItem("darija-daily-v1-reserve"));
  assert.equal(reserve.voortgang.xp, 500);
});

test("geen fouten in de app", () => { assert.deepEqual(app.errors.map(e => e.message), []); app.close(); });
