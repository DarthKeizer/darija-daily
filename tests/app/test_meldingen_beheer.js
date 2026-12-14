"use strict";
// voortgang.html: beheerder ziet meldingen, kan luisteren, afvinken en "nog fout" melden.
const assert = require("node:assert/strict");
const { test } = require("node:test");
const fs = require("node:fs");
const path = require("node:path");
const { JSDOM } = require("jsdom");

test("meldingen op de beheerpagina", async () => {
  const html = fs.readFileSync(path.resolve(__dirname, "../../app/web/voortgang.html"), "utf8");
  let lijst = [{ id: 1, t: "2026-12-14 15:00", wie: "halil", soort: "audio", key: "pron|ana", ar: "أنا", lat: "ana", nl: "Ik", vraag: "read", opties: "", uitleg: "brabbelt", status: "open", audio: "opnieuw" }];
  const calls = [];
  const dom = new JSDOM(html, {
    url: "http://darija.test/voortgang.html", runScripts: "dangerously", pretendToBeVisual: true,
    beforeParse(w) {
      w.Audio = function (src) { calls.push("audio " + src); this.play = () => Promise.resolve(); };
      w.fetch = async (url, opt = {}) => {
        const u = String(url), m = (opt.method || "GET") + " " + u; calls.push(m);
        const j = b => new Response(JSON.stringify(b), { status: 200, headers: { "Content-Type": "application/json" } });
        if (u.endsWith("api/me")) return j({ name: "halil", admin: true, accounts: true });
        if (u.endsWith("api/config")) return j({ chat: false, tts: true, tts_status: {} });
        if (u.endsWith("api/users")) return j([{ name: "halil", admin: true }]);
        if (u.endsWith("api/meldingen")) return j(lijst);
        const k = u.match(/api\/meldingen\/(\d+)\/klaar/);
        if (k) { const x = lijst.find(y => y.id === +k[1]); x.status = x.status === "klaar" ? "open" : "klaar"; return j(x); }
        const nf = u.match(/api\/meldingen\/(\d+)\/nogfout/);
        if (nf) { const x = lijst.find(y => y.id === +nf[1]); x.status = "open"; x.nogfout = (x.nogfout || 0) + 1; return j({ ...x, audio: "opnieuw" }); }
        if (u.endsWith("api/melding")) { lijst = lijst.concat({ ...JSON.parse(opt.body), id: 2, status: "open" }); return j({ ok: true, id: 2, audio: "opnieuw" }); }
        if (/api\/progress/.test(u)) return j({});
        if (u.endsWith("index.html")) return new Response("<script>window.COURSE=[]</script>", { status: 200 });
        return j({});
      };
    },
  });
  await new Promise(r => setTimeout(r, 300));
  const d = dom.window.document;
  const rij = () => [...d.querySelectorAll("#mt tr")];
  assert.equal(rij().length, 1);
  assert.match(rij()[0].textContent, /ana = Ik/);
  const knop = t => [...d.querySelectorAll("#mt button")].find(b => b.textContent.includes(t));
  knop("▶").click();
  assert.ok(calls.some(c => c.startsWith("audio api/tts?t=")));
  knop("Nog fout").click();
  await new Promise(r => setTimeout(r, 100));
  assert.equal(lijst.length, 1, "geen dubbele melding");
  assert.equal(lijst[0].nogfout, 1);
  assert.match(rij()[0].textContent, /1× nog fout/);
  knop("Klopt nu").click();
  await new Promise(r => setTimeout(r, 100));
  assert.equal(lijst[0].status, "klaar");
  dom.window.close();
});
