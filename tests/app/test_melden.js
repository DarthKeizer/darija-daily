"use strict";
// Meldknop: kies wat er mis is, toelichting mag leeg; gaat naar de server met de gegevens van de oefening.
const assert = require("node:assert/strict");
const { test } = require("node:test");
const { makeServer, openApp, sleep } = require("./harness");

test("melding vanuit een les", async () => {
  const server = makeServer({ tts: true });
  const app = await openApp(server, { user: "halil", store: { "darija-daily-v1": JSON.stringify({ placed: true }) } });
  const d = app.window.document;
  app.window.HTMLMediaElement.prototype.play = function () { return Promise.resolve(); };
  d.querySelector('[data-l="greet"]').click();
  d.getElementById("pr").click();
  for (const word of ["salamu", "3likum"])
    [...d.querySelectorAll("#tl button:not(:disabled)")].find(b => b.textContent === word).click();
  d.getElementById("ck").click();
  d.getElementById("meld").click();
  assert.ok(d.getElementById("ms").disabled, "eerst een soort kiezen");
  assert.ok(d.getElementById("msub").hidden);
  d.querySelector('[data-m="audio"]').click();
  assert.ok(!d.getElementById("msub").hidden, "keuzes voor de stem");
  d.querySelector('[data-sub="Eind ontbreekt"]').click();
  d.getElementById("mu").value = "de j";
  d.getElementById("ms").click();
  await sleep(30);
  assert.equal(server.meldingen.length, 1);
  const m = server.meldingen[0];
  assert.equal(m.soort, "audio");
  assert.equal(m.uitleg, "Eind ontbreekt. de j");
  assert.match(m.key, /^greet\|/);
  assert.ok(m.ar && m.lat && m.nl);
  assert.match(d.getElementById("mr").textContent, /Gemeld/);
  assert.ok(app.window.localStorage.getItem("darija-gemeld").includes(m.ar));
  assert.ok(d.getElementById("cont"), "doorgaan blijft werken");
  app.close();
});
