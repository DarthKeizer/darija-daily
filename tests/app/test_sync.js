"use strict";
// Review 2026-12-14, bevinding 8: twee apparaten tegelijk open mogen elkaars voortgang niet overschrijven.
const assert = require("node:assert/strict");
const { test } = require("node:test");
const { makeServer, openApp, sleep } = require("./harness");

const woord = (b, L, t) => ({ b, d: t, s: 1, D: 5, L, t });

test("twee apparaten tegelijk: beide woorden blijven bewaard", async () => {
  const server = makeServer();
  server.write("halil", { xp: 10, days: [], done: {}, srs: {}, placed: true, mine: [], r: 0 });
  const laptop = await openApp(server, { user: "halil" });
  const telefoon = await openApp(server, { user: "halil" });

  laptop.T().edit(S => { S.srs["l1|salam"] = woord(1, 0, "2026-12-14"); S.xp += 5; });
  await sleep(900);
  telefoon.T().edit(S => { S.srs["l1|shukran"] = woord(1, 0, "2026-12-14"); S.xp += 5; });
  await sleep(900);

  const opgeslagen = server.read("halil");
  assert.ok(opgeslagen.srs["l1|salam"], "woord van de laptop is weg");
  assert.ok(opgeslagen.srs["l1|shukran"], "woord van de telefoon ontbreekt");
  assert.ok(server.log.filter(x => x.startsWith("GET /api/progress")).length >= 3, "conflict moet tot ophalen leiden");
  assert.match(telefoon.note(), /Opgeslagen/);
  // de laptop haalt het bij de volgende opslag ook op
  laptop.T().edit(S => { S.xp += 1; });
  await sleep(900);
  assert.ok(server.read("halil").srs["l1|shukran"]);
  assert.deepEqual([...laptop.errors, ...telefoon.errors].map(e => e.message), []);
  laptop.close(); telefoon.close();
});

test("wissen op het ene apparaat wint van een ander open apparaat", async () => {
  const server = makeServer();
  server.write("halil", { xp: 300, days: [], done: { l1: 100 }, srs: { "l1|salam": woord(3, 0, "2026-12-10") }, placed: true, mine: [], r: 0 });
  const a = await openApp(server, { user: "halil" });
  const b = await openApp(server, { user: "halil" });
  a.window.__darijaTest.edit(S => { for (const k of ["srs", "done"]) S[k] = {}; S.xp = 0; S.r = Date.now(); });
  await sleep(900);
  b.T().edit(S => { S.xp += 5; });
  await sleep(900);
  const s = server.read("halil");
  assert.equal(s.xp, 0);
  assert.deepEqual(s.srs, {});
  a.close(); b.close();
});
