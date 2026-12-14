"use strict";
// Laadt app/web/index.html in jsdom met een nep-server (accounts, voortgang met versies).
// Alleen voor tests; de app zelf gebruikt geen npm-pakketten.
const fs = require("node:fs");
const path = require("node:path");
const crypto = require("node:crypto");
const { JSDOM, ResourceLoader, VirtualConsole } = require("jsdom");

const WEB = path.resolve(__dirname, "../../app/web");
const sleep = ms => new Promise(r => setTimeout(r, ms));

class Loader extends ResourceLoader {
  fetch(url) {
    const u = new URL(url);
    if (u.host !== "darija.test" || !u.pathname.endsWith(".js")) return null;
    return Promise.resolve(fs.readFileSync(path.join(WEB, u.pathname)));
  }
}

// Nep-server die zich gedraagt als app/server.py (alleen wat de app nodig heeft).
function makeServer({ accounts = true, chat = null, tts = false } = {}) {
  const files = {}; // naam -> JSON-tekst
  const etag = name => (name in files ? '"' + crypto.createHash("sha256").update(files[name]).digest("hex").slice(0, 32) + '"' : '"0"');
  return {
    files, accounts, log: [],
    read: name => (name in files ? JSON.parse(files[name]) : null),
    write: (name, obj) => { files[name] = JSON.stringify(obj); },
    async handle(device, url, opts = {}) {
      const u = new URL(url, "http://darija.test/");
      const method = (opts.method || "GET").toUpperCase();
      const json = (body, status = 200, headers = {}) =>
        new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json", ...headers } });
      this.log.push(method + " " + u.pathname);
      if (u.pathname === "/api/config") return json({ chat: !!chat, tts });
      if (u.pathname === "/api/melding") { this.meldingen = (this.meldingen || []).concat(JSON.parse(opts.body)); return json({ ok: true, id: this.meldingen.length, audio: "opnieuw" }); }
      if (u.pathname === "/api/chat" && chat) return json({ text: await chat(JSON.parse(opts.body).prompt) });
      if (u.pathname === "/api/me") return json({ name: device.user, admin: false, accounts: this.accounts });
      if (u.pathname === "/api/logout") { device.loggedOut = true; return json({ ok: true }); }
      const m = u.pathname.match(/^\/api\/progress\/(.+)$/);
      if (m) {
        const name = this.accounts ? device.user : decodeURIComponent(m[1]);
        if (!name) return json({ detail: "niet ingelogd" }, 401);
        if (device.offline) throw new TypeError("netwerk weg");
        if (method === "GET") return json(this.read(name), 200, { ETag: etag(name) });
        const want = (opts.headers || {})["If-Match"];
        if (want === undefined && name in files) return json({ detail: "versie" }, 428);
        if (want !== undefined && want !== etag(name)) return json({ detail: "conflict" }, 409, { ETag: etag(name) });
        files[name] = opts.body;
        return json({ ok: true }, 200, { ETag: etag(name) });
      }
      return json({ detail: "onbekend" }, 404);
    },
  };
}

// Eén "apparaat": een browser met eigen localStorage, die de app opent als `user`.
async function openApp(server, device) {
  device.store = device.store || {};
  const errors = [];
  const vc = new VirtualConsole();
  vc.on("jsdomError", e => { if (!/Not implemented/.test(e.message)) errors.push(e); });
  const html = fs.readFileSync(path.join(WEB, "index.html"), "utf8");
  const dom = new JSDOM(html, {
    url: "http://darija.test/" + (device.query || ""), runScripts: "dangerously", resources: new Loader(),
    pretendToBeVisual: true, virtualConsole: vc,
    beforeParse(window) {
      for (const [k, v] of Object.entries(device.store)) window.localStorage.setItem(k, v);
      window.fetch = (url, opts) => server.handle(device, String(url), opts);
      window.scrollTo = () => {};
      window.HTMLElement.prototype.scrollIntoView = function () {};
    },
  });
  await new Promise(r => dom.window.addEventListener("load", r));
  const app = {
    window: dom.window, errors,
    T: () => dom.window.__darijaTest,
    state: () => JSON.parse(JSON.stringify(dom.window.__darijaTest.state())),
    note: () => (dom.window.document.getElementById("sync") || {}).textContent,
    // localStorage van dit apparaat bewaren (voor het volgende openen)
    persist() {
      const ls = dom.window.localStorage, out = {};
      for (let i = 0; i < ls.length; i++) out[ls.key(i)] = ls.getItem(ls.key(i));
      device.store = out;
      return out;
    },
    close() { this.persist(); dom.window.close(); },
  };
  await sleep(150); // sync() klaar laten lopen
  return app;
}

module.exports = { makeServer, openApp, sleep };
