"use strict";
// Gesprekken oefenen zonder typen: iedere reactie wordt met woordtegels opgebouwd.
const assert = require("node:assert/strict");
const { test } = require("node:test");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const { makeServer, openApp, sleep } = require("./harness");

const WEB = path.resolve(__dirname, "../../app/web");
const ctx = { window: {} };
vm.createContext(ctx);
for (const f of fs.readdirSync(WEB).filter(f => /^course\d*\.js$/.test(f)).sort())
  vm.runInContext(fs.readFileSync(path.join(WEB, f), "utf8"), ctx);
vm.runInContext(fs.readFileSync(path.join(WEB, "gesprek.js"), "utf8"), ctx);
const C = ctx.window.COURSE, G = ctx.window.GESPREK;
const keys = new Set(C.flatMap(l => l.w.map(w => l.id + "|" + w[1])));
const lat = r => (Array.isArray(r) ? r[1] : r.split("|").slice(1).join("|"));

const refs = [];
G.paren.forEach(p => refs.push(p.zin, p.goed, ...p.fout.map(f => f[0])));
G.dialogen.forEach(d => d.regels.forEach(r => { if (r.zin) refs.push(r.zin); if (r.goed) refs.push(r.goed, ...r.fout.map(f => f[0])); }));

test("elke verwijzing in gesprek.js bestaat in de cursus", () => {
  const mis = refs.filter(r => typeof r === "string" && !keys.has(r));
  assert.deepEqual(mis, []);
});

test("nieuwe regels zijn compleet en alleen van de ander, nooit als antwoord", () => {
  for (const r of refs.filter(Array.isArray)) assert.equal(r.length, 3);
  for (const d of G.dialogen) for (const r of d.regels) if (r.doel) {
    assert.equal(typeof r.goed, "string", d.id + ": antwoord moet een cursusitem zijn");
    assert.ok(r.fout.length >= 2, d.id + ": minstens twee foute keuzes");
    for (const [x, why] of r.fout) { assert.ok(why && why.length > 5); assert.notEqual(lat(x), lat(r.goed)); }
  }
  for (const p of G.paren) { assert.ok(p.fout.length >= 2); for (const [x] of p.fout) assert.notEqual(lat(x), lat(p.goed)); }
});

test("dialogen horen bij een bestaande les", () => {
  for (const d of G.dialogen) assert.ok(C.some(l => l.id === d.les), d.id);
});

const doc = app => app.window.document;
const click = el => { assert.ok(el, "knop bestaat"); el.click(); };
const byText = (app, re) => [...doc(app).querySelectorAll("button")].find(b => re.test(b.textContent));
const toTalk = app => click(byText(app, /Praten|Praat/));

test("Praten heeft geen invoerveld", async () => {
  const app = await openApp(makeServer(), { user: "halil" });
  toTalk(app);
  const v = doc(app).getElementById("view");
  assert.equal(v.querySelectorAll("input, textarea").length, 0);
  assert.match(v.textContent, /Oefen reageren/);
  assert.match(v.textContent, /Op familiebezoek/);
  assert.deepEqual(app.errors.map(e => e.message), []);
  app.close();
});

function tilesVoor(app, antwoord) {
  const d = doc(app), tray = [...d.querySelectorAll("#tl button:not(:disabled)")];
  for (const w of lat(antwoord).replace(/…/g, "").split(/\s+/).filter(Boolean)) {
    const tile = tray.find(b => !b.disabled && b.textContent === w);
    assert.ok(tile, `tegel bestaat: ${w}`);
    tile.click();
  }
  d.getElementById("ck").click();
}

// Bouw elk antwoord met de beschikbare tegels, tot het einde.
async function speelUit(app, { eerstFout = false, regels = [] } = {}) {
  let fouten = 0;
  for (let n = 0; n < 60; n++) {
    await sleep(5);
    const d = doc(app);
    if (d.getElementById("ag")) return fouten;
    const cont = d.getElementById("cont");
    if (cont) { cont.click(); continue; }
    const prompt = d.querySelector(".prompt").textContent.replace(/^Jij: /, "");
    const r = regels.find(x => x.doel === prompt);
    assert.ok(r, "regel hoort bij de prompt");
    let didRetry = false;
    if (eerstFout && !fouten) {
      const want = lat(r.goed).replace(/[?!,.…]/g, "").split(/\s+/);
      const tile = [...d.querySelectorAll("#tl button:not(:disabled)")].find(b => !want.includes(b.textContent));
      if (tile) {
        tile.click(); d.getElementById("ck").click();
        const fb = d.getElementById("fb");
        assert.match(fb.textContent, /tegel.*mis|Je koos|Je miste/i);
        const bank = [...d.querySelectorAll("#tl button")].map(b => b.textContent).sort();
        fouten++;
        click(d.getElementById("retry"));
        assert.deepEqual([...d.querySelectorAll("#tl button")].map(b => b.textContent).sort(), bank);
        didRetry = true;
      }
    }
    tilesVoor(app, r.goed);
    assert.ok(d.getElementById("an").classList.contains("ok"));
    if (didRetry) assert.match(d.getElementById("fb").textContent, /eerste poging telt mee als fout/);
  }
  throw new Error("gesprek eindigde niet");
}

test("Reageren: acht beurten, tegelantwoorden en XP kloppen", async () => {
  const app = await openApp(makeServer(), { user: "halil" });
  toTalk(app);
  click(doc(app).getElementById("rg"));
  assert.match(doc(app).getElementById("view").textContent, /Wat zeg je terug\?/);
  const xp0 = app.state().xp;
  const regels = G.paren.map(p => ({ doel: "Wat zeg je terug?", goed: p.goed }));
  // Reageren toont de zin van de ander in de laatste berichtballon.
  const reageren = async () => {
    for (let n = 0; n < 60; n++) {
      await sleep(5);
      const d = doc(app);
      if (d.getElementById("ag")) return;
      const cont = d.getElementById("cont"); if (cont) { cont.click(); continue; }
      const zin = d.querySelector("#view .chat .msg.bot .lat")?.textContent;
      const p = G.paren.find(x => lat(x.zin) === zin);
      assert.ok(p, "zin van de ander bestaat");
      tilesVoor(app, p.goed);
    }
    throw new Error("gesprek eindigde niet");
  };
  await reageren();
  const eind = doc(app).getElementById("view").textContent;
  assert.match(eind, /van de 8 antwoorden/);
  // XP hangt af van hoeveel in één keer goed waren (de test tikt in willekeurige volgorde)
  assert.equal(app.state().xp, xp0 + Number(eind.match(/\+(\d+) XP/)[1]));
  assert.deepEqual(app.errors.map(e => e.message), []);
  app.close();
});

test("dialoog: elk antwoord gebruikt tegels en kan opnieuw geprobeerd worden", async () => {
  const app = await openApp(makeServer(), { user: "halil" });
  toTalk(app);
  click(doc(app).querySelector('[data-dl="markt"]'));
  const regels = G.dialogen.find(d => d.id === "markt").regels.filter(r => r.doel);
  assert.equal(doc(app).querySelectorAll("#view .opt").length, 0, "geen antwoordkeuzes");
  await speelUit(app, { eerstFout: true, regels });
  const beurten = regels.length;
  assert.match(doc(app).getElementById("view").textContent, new RegExp("van de " + beurten + " antwoorden"));
  click(doc(app).getElementById("ag"));
  for (let n = 0; n < 60; n++) {
    await sleep(5);
    const d = doc(app);
    if (d.getElementById("ag")) break;
    if (d.getElementById("cont")) { d.getElementById("cont").click(); continue; }
    const doel = d.querySelector(".prompt").textContent.replace(/^Jij: /, "");
    const r = regels.find(x => x.doel === doel);
    const want = lat(r.goed).split(/\s+/);
    for (const w of want) [...d.querySelectorAll("#tl button:not(:disabled)")].find(b => b.textContent === w).click();
    d.getElementById("ck").click();
    assert.ok(d.getElementById("an").classList.contains("ok"));
  }
  assert.match(doc(app).getElementById("view").textContent, /Tbarkllah/);
  assert.deepEqual(app.errors.map(e => e.message), []);
  app.close();
});

test("les met dialoog heeft knop Oefen als gesprek", async () => {
  const app = await openApp(makeServer(), { user: "halil" });
  const node = doc(app).querySelector('[data-l="visit"]');
  node.disabled = false; node.click();
  click(doc(app).getElementById("gs"));
  assert.match(doc(app).getElementById("view").textContent, /Op familiebezoek/);
  app.close();
});

test("gesprekspartner gebruikt tegels, geen typen; ongeldige antwoorden worden geweigerd", async () => {
  let n = 0;
  const chat = async () => {
    n++;
    if (n === 1) return '{"ar":"x","lat":"salam","en":"hoi","opts":[{"lat":"a","ok":true},{"lat":"b","ok":true}]}'; // twee goed: ongeldig
    return JSON.stringify({ ar: "السلام", lat: "salamu 3likum", en: "Hallo", opts: [
      { lat: "w 3likum salam", ar: "وعليكم السلام", en: "Hallo terug", ok: true, why: "" },
      { lat: "bslama", ar: "بسلامة", en: "Doei", ok: false, why: "Dat zeg je bij weggaan." },
      { lat: "bla jmil", ar: "بلا جميل", en: "Graag gedaan", ok: false, why: "Antwoord op shukran." } ] });
  };
  const app = await openApp(makeServer({ chat }), { user: "halil" });
  toTalk(app);
  click(doc(app).querySelector('[data-s="cafe"]'));
  await sleep(50);
  const d = doc(app);
  assert.equal(n, 2, "ongeldig antwoord wordt één keer opnieuw gevraagd");
  assert.equal(d.querySelectorAll("#view input, #view textarea").length, 0);
  assert.equal(d.querySelectorAll("#ko input, #ko textarea").length, 0);
  const tray = [...d.querySelectorAll("#tt button")];
  assert.ok(tray.some(b => b.textContent === "bslama"), "gerichte tegel uit een afleider");
  assert.ok(tray.some(b => b.textContent === "salam"), "tegel van het goede antwoord");
  const wrong = tray.find(b => b.textContent === "bslama"); wrong.click(); d.getElementById("tc").click();
  assert.match(d.getElementById("ko").textContent, /tegel|Je koos/i);
  click(d.getElementById("tr"));
  const tray2 = [...d.querySelectorAll("#tt button")];
  assert.deepEqual(tray2.map(b => b.textContent).sort(), tray.map(b => b.textContent).sort());
  for (const w of ["w", "3likum", "salam"])
    [...d.querySelectorAll("#tt button:not(:disabled)")].find(b => b.textContent === w).click();
  d.getElementById("tc").click();
  await sleep(50);
  assert.match(d.getElementById("chat").textContent, /w 3likum salam/);
  assert.equal(n, 3);
  assert.match(d.getElementById("tn").textContent, /niet nagekeken/);
  assert.match(d.getElementById("tn").textContent, /eerste poging telt mee als fout/);
  assert.deepEqual(app.errors.map(e => e.message), []);
  app.close();
});
