"use strict";
// Review 2026-12-14, bevinding 6: op een gedeeld apparaat nooit elkaars voortgang overnemen.
const assert = require("node:assert/strict");
const { test } = require("node:test");
const fs = require("node:fs");
const path = require("node:path");
const { JSDOM } = require("jsdom");
const { makeServer, openApp, sleep } = require("./harness");

const K = "darija-daily-v1";
const voortgang = (woorden, xp = 50) => ({
  xp, days: ["2026-12-14"], done: {}, placed: true, mine: [], r: 0,
  srs: Object.fromEntries(woorden.map(w => [w, { b: 2, d: "2026-12-20", s: 4, D: 5, L: 0, t: "2026-12-14" }])),
});

test("uitloggen bewaart eerst en wist dan de lokale voortgang; volgende account krijgt niets", async () => {
  const server = makeServer();
  const toestel = { user: "halil" };
  const halil = await openApp(server, toestel);
  halil.T().edit(S => { S.srs["l1|salam"] = { b: 1, d: "2026-12-15", s: 1, D: 5, L: 0, t: "2026-12-14" }; S.xp = 40; });
  // meteen uitloggen, vóór de vertraagde opslag
  assert.equal(await halil.window.darijaLogout(false), true);
  assert.ok(server.read("halil").srs["l1|salam"], "laatste antwoorden moeten eerst opgeslagen zijn");
  const rest = halil.persist();
  for (const k of [K, K + "-dag", K + "-reserve", K + "-eigenaar"]) assert.equal(rest[k], undefined, k);
  halil.close();

  toestel.user = "thomas";
  const thomas = await openApp(server, toestel);
  await sleep(900);
  assert.equal(thomas.state().xp, 0);
  assert.deepEqual(Object.keys(thomas.state().srs), []);
  const t = server.read("thomas");
  assert.ok(t === null || (t.xp === 0 && Object.keys(t.srs).length === 0), "thomas' account mag niets van halil krijgen");
  thomas.close();
});

test("zonder uitloggen (sessie verlopen): ander account neemt niets over", async () => {
  const server = makeServer();
  server.write("halil", voortgang(["l1|salam"]));
  const toestel = { user: "halil" };
  const a = await openApp(server, toestel);
  a.window.localStorage.setItem(K + "-dag", JSON.stringify({ d: "2026-12-14", x: 30 }));
  a.close();
  toestel.user = "thomas";
  server.write("thomas", voortgang(["l2|wakha"], 10));
  const b = await openApp(server, toestel);
  await sleep(900);
  assert.deepEqual(Object.keys(b.state().srs), ["l2|wakha"]);
  assert.equal(b.state().xp, 10);
  assert.deepEqual(Object.keys(server.read("thomas").srs), ["l2|wakha"]);
  const ls = b.persist();
  assert.equal(ls[K + "-eigenaar"], "thomas");
  assert.equal(ls[K + "-dag"], undefined, "dagdoel van halil hoort niet bij thomas");
  b.close();
});

test("apparaat van vóór deze versie (eigenaar onbekend): serverversie geldt, lokaal als reserve", async () => {
  const server = makeServer();
  server.write("thomas", voortgang(["l2|wakha"], 10));
  const toestel = { user: "thomas", store: { [K]: JSON.stringify(voortgang(["l1|salam", "l1|bslama"], 400)) } };
  const app = await openApp(server, toestel);
  await sleep(900);
  assert.deepEqual(Object.keys(server.read("thomas").srs), ["l2|wakha"]);
  assert.equal(app.state().xp, 10);
  const ls = app.persist();
  assert.equal(JSON.parse(ls[K + "-reserve"]).voortgang.xp, 400);
  app.close();
});

test("zelfde account: lokale voortgang wordt gewoon samengevoegd", async () => {
  const server = makeServer();
  server.write("halil", voortgang(["l1|salam"]));
  const toestel = { user: "halil", store: { [K]: JSON.stringify(voortgang(["l1|bslama"])), [K + "-eigenaar"]: "halil" } };
  const app = await openApp(server, toestel);
  await sleep(900);
  assert.deepEqual(Object.keys(server.read("halil").srs).sort(), ["l1|bslama", "l1|salam"]);
  app.close();
});

test("uitloggen terwijl opslaan mislukt: eerst waarschuwen, tweede klik logt toch uit", async () => {
  const server = makeServer();
  const toestel = { user: "halil" };
  const app = await openApp(server, toestel);
  app.T().edit(S => { S.xp = 99; });
  toestel.offline = true;
  assert.equal(await app.window.darijaLogout(false), false);
  assert.match(app.note(), /nog niet opgeslagen/);
  assert.ok(app.persist()[K], "lokale voortgang blijft na de eerste klik");
  assert.equal(await app.window.darijaLogout(true), true);
  assert.equal(app.persist()[K], undefined);
  app.close();
});

test("inlogpagina: ander account wist lokale voortgang van de vorige", async () => {
  const html = fs.readFileSync(path.resolve(__dirname, "../../app/web/login.html"), "utf8");
  const run = async (store, naam) => {
    const dom = new JSDOM(html, {
      url: "http://darija.test/login.html", runScripts: "dangerously",
      beforeParse(w) {
        for (const [k, v] of Object.entries(store)) w.localStorage.setItem(k, v);
        w.fetch = async () => new Response("{}", { status: 200 });
      },
    });
    const d = dom.window.document;
    d.getElementById("n").value = naam;
    d.getElementById("p").value = "geheim1";
    d.getElementById("f").dispatchEvent(new dom.window.Event("submit", { cancelable: true }));
    await sleep(50);
    const ls = dom.window.localStorage, out = {};
    for (let i = 0; i < ls.length; i++) out[ls.key(i)] = ls.getItem(ls.key(i));
    return out;
  };
  const vanHalil = { [K]: JSON.stringify(voortgang(["l1|salam"])), [K + "-eigenaar"]: "halil", [K + "-dag"]: "{}" };
  assert.deepEqual(await run(vanHalil, "Thomas"), {});
  assert.equal((await run(vanHalil, "Halil"))[K], vanHalil[K], "zelfde account houdt zijn lokale voortgang");
});
