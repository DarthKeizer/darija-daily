"use strict";

const assert = require("node:assert/strict");
const { test } = require("node:test");
const { makeServer, openApp } = require("./harness");

const doc = app => app.window.document;
const click = el => { assert.ok(el, "knop bestaat"); el.click(); };
const toTalk = app => click([...doc(app).querySelectorAll("button")].find(b => /Praten|Praat/.test(b.textContent)));

test("optioneel Arabisch schrift oefent met Arabische tegels", async () => {
  const app = await openApp(makeServer(), { user: "fase4-script" });
  toTalk(app);
  click(doc(app).getElementById("script"));
  const d = doc(app);
  assert.match(d.getElementById("view").textContent, /Arabisch schrift · bouw met de tegels/);
  assert.equal(d.querySelectorAll("#view input, #view textarea").length, 0);
  const target = ["السلام", "عليكم"];
  for (const word of target) [...d.querySelectorAll("#tl button")].find(b => b.textContent === word).click();
  click(d.getElementById("ck"));
  assert.ok(d.getElementById("an").classList.contains("ok"));
  assert.deepEqual(app.errors.map(e => e.message), []);
  app.close();
});

test("verhaal oefent bestaande zinnen met tegels", async () => {
  const app = await openApp(makeServer(), { user: "fase4-story" });
  toTalk(app);
  click(doc(app).getElementById("story"));
  const d = doc(app);
  assert.match(d.getElementById("view").textContent, /lbare7 w9e3at liya wa7ed l7aja ghriba/);
  assert.match(d.getElementById("view").textContent, /3iyyet l wa7ed sa7bi w ja 3awenni/);
  click(d.getElementById("start"));
  assert.ok(d.querySelectorAll("#tl button").length > 4);
  assert.equal(d.querySelectorAll("#view input, #view textarea").length, 0);
  assert.deepEqual(app.errors.map(e => e.message), []);
  app.close();
});

test("geldronde gebruikt alleen de bestaande ryal- en dirhamitems", async () => {
  const app = await openApp(makeServer(), { user: "fase4-money" });
  toTalk(app);
  click(doc(app).getElementById("money"));
  const d = doc(app);
  assert.match(d.getElementById("view").textContent, /Ryal en dirham/);
  assert.ok([...d.querySelectorAll("#tl button")].some(b => b.textContent === "ryal"));
  assert.equal(d.querySelectorAll("#view input, #view textarea").length, 0);
  assert.deepEqual(app.errors.map(e => e.message), []);
  app.close();
});
