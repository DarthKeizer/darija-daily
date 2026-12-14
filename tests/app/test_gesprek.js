"use strict";
// Fase 1 didactische audit: gesprekken oefenen zonder typen (Reageren, dialogen, gesprekspartner met keuzes).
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

// Tik steeds het juiste antwoord aan (eerst een fout, om de uitleg te zien), tot het einde.
async function speelUit(app, { eerstFout = false } = {}) {
  let fouten = 0;
  for (let n = 0; n < 60; n++) {
    await sleep(5);
    const d = doc(app);
    if (d.getElementById("ag")) return fouten;
    const cont = d.getElementById("cont");
    if (cont) { cont.click(); continue; }
    const opts = [...d.querySelectorAll("#view .opt:not(:disabled)")];
    assert.ok(opts.length >= 2, "keuzes bij jouw beurt");
    for (const o of opts) {
      o.click();
      if (o.classList.contains("ok")) break;
      assert.ok(o.classList.contains("no"));
      assert.ok(o.querySelector("small").textContent.length > 3, "uitleg bij fout antwoord");
      fouten++;
      if (eerstFout) break;
    }
  }
  throw new Error("gesprek eindigde niet");
}

test("Reageren: acht beurten, fout geeft uitleg, XP klopt", async () => {
  const app = await openApp(makeServer(), { user: "halil" });
  toTalk(app);
  click(doc(app).getElementById("rg"));
  assert.match(doc(app).getElementById("view").textContent, /Wat zeg je terug\?/);
  const xp0 = app.state().xp;
  await speelUit(app);
  const eind = doc(app).getElementById("view").textContent;
  assert.match(eind, /van de 8 antwoorden/);
  // XP hangt af van hoeveel in één keer goed waren (de test tikt in willekeurige volgorde)
  assert.equal(app.state().xp, xp0 + Number(eind.match(/\+(\d+) XP/)[1]));
  assert.deepEqual(app.errors.map(e => e.message), []);
  app.close();
});

test("dialoog: kiezen en daarna met tegels", async () => {
  const app = await openApp(makeServer(), { user: "halil" });
  toTalk(app);
  click(doc(app).querySelector('[data-dl="markt"]'));
  await speelUit(app);
  const beurten = G.dialogen.find(d => d.id === "markt").regels.filter(r => r.doel).length;
  assert.match(doc(app).getElementById("view").textContent, new RegExp("van de " + beurten + " antwoorden"));
  click(doc(app).getElementById("tg"));
  // tegels: bouw het goede antwoord uit de tegels
  const regels = G.dialogen.find(d => d.id === "markt").regels.filter(r => r.doel);
  for (let n = 0; n < 60; n++) {
    await sleep(5);
    const d = doc(app);
    if (d.getElementById("ag")) break;
    if (d.getElementById("cont")) { d.getElementById("cont").click(); continue; }
    const doel = d.querySelector(".prompt").textContent.replace(/^Jij: /, "");
    const r = regels.find(x => x.doel === doel);
    const want = lat(r.goed).split(/\s+/);
    if (d.getElementById("tl")) {
      for (const w of want) [...d.querySelectorAll("#tl button:not(:disabled)")].find(b => b.textContent === w).click();
      d.getElementById("ck").click();
      assert.ok(d.getElementById("an").classList.contains("ok"));
    } else {
      [...d.querySelectorAll("#view .opt")].find(b => b.querySelector("b").textContent === lat(r.goed)).click();
    }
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

test("gesprekspartner geeft keuzes, geen typen; slechte keuzes worden geweigerd", async () => {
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
  const opts = [...d.querySelectorAll("#ko .opt")];
  assert.equal(opts.length, 3);
  const fout = opts.find(o => /bslama/.test(o.textContent));
  fout.click();
  assert.ok(fout.disabled && /weggaan/.test(fout.textContent));
  opts.find(o => /w 3likum salam/.test(o.textContent)).click();
  await sleep(50);
  assert.match(d.getElementById("chat").textContent, /w 3likum salam/);
  assert.equal(n, 3);
  assert.match(d.getElementById("tn").textContent, /niet nagekeken/);
  assert.deepEqual(app.errors.map(e => e.message), []);
  app.close();
});
