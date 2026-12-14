// Laat de app op je eigen server werken: stem, voortgang en gesprekspartner via de server.
window.PREFER_TTS = true;
(function () {
  let P = "halil";
  try {
    const q = new URLSearchParams(location.search).get("profiel");
    if (q) localStorage.setItem("darija-profile", q);
    P = localStorage.getItem("darija-profile") || "halil";
  } catch (e) {}
  const cfg = fetch("api/config").then(r => r.json()).catch(() => ({}));
  const meP = fetch("api/me").then(r => r.json()).catch(() => ({}));
  meP.then(m => { if (m && m.name) P = m.name; });

  // balkje bovenaan: ingelogd als …, voortgang, uitloggen
  function bar(m) {
    const w = document.querySelector("header .wrap");
    if (!w) return;
    const p = document.createElement("p");
    p.className = "acct";
    p.style.cssText = "margin:10px 0 0;font-size:14px;color:#5d6280";
    const who = document.createElement("span");
    who.textContent = m.name ? "Ingelogd als " + m.name + " · " : "";
    const a = document.createElement("a");
    a.href = "voortgang.html"; a.textContent = m.admin ? "Beheer: iedereen en accounts" : "Mijn voortgang";
    a.style.cssText = "color:#e0663f;font-weight:700";
    p.append(who, a);
    if (m.name) {
      const o = document.createElement("a");
      o.href = "#"; o.textContent = "Uitloggen"; o.style.cssText = "color:#e0663f;font-weight:700;margin-inline-start:12px";
      let force = false;
      o.onclick = async e => {
        e.preventDefault();
        if (window.darijaLogout) {
          // cursuspagina: eerst opslaan, dan lokale voortgang van dit apparaat wissen
          if (!(await window.darijaLogout(force))) { force = true; return; }
        } else {
          try { for (const k of ["", "-dag", "-reserve", "-eigenaar"]) localStorage.removeItem("darija-daily-v1" + k); } catch (x) {}
        }
        await fetch("api/logout", { method: "POST" }).catch(() => {});
        location.href = "login.html";
      };
      p.append(" · ", o);
    }
    w.appendChild(p);
  }
  document.addEventListener("DOMContentLoaded", () => meP.then(bar));

  let audio = null;
  // Gemelde audio: andere URL, zodat de browser de oude (foute) versie niet uit zijn cache speelt.
  const GM = "darija-gemeld";
  const gemeldAlle = () => { try { return JSON.parse(localStorage.getItem(GM) || "{}"); } catch (e) { return {}; } };
  const gemeld = t => { const v = gemeldAlle()[String(t).replace(/…/g, "").trim()]; return v ? "&m=" + v : ""; };
  // Melding over een oefening (audio, vertaling, spelling, plaatje, opties, anders) naar de server.
  window.darijaMeld = async m => {
    const r = await fetch("api/melding", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(m) });
    if (!r.ok) throw new Error("melding mislukt");
    const j = await r.json();
    if (m.soort === "audio" && m.ar) {
      const g = gemeldAlle(); g[String(m.ar).replace(/…/g, "").trim()] = Date.now();
      try { localStorage.setItem(GM, JSON.stringify(g)); } catch (e) {}
    }
    return j;
  };
  const tts = {
    speak: t => new Promise((res, rej) => {
      try {
        if (audio) audio.pause();
        audio = new Audio("api/tts?t=" + encodeURIComponent(t) + "&v=3" + gemeld(t));
        audio.onended = () => res();
        audio.onerror = () => rej({ code: "failed" });
        audio.play().catch(() => rej({ code: "failed" }));
      } catch (e) { rej({ code: "failed" }); }
    }),
    stop() { if (audio) audio.pause(); },
    onState() {}, setRate() {}
  };

  // Voortgang met versiecontrole: de server geeft een ETag; opslaan stuurt die terug (If-Match).
  // Heeft een ander apparaat intussen opgeslagen, dan antwoordt de server 409 en voegt de app eerst samen.
  const db = {
    doc: () => {
      let etag = null;
      return {
        get: async () => {
          const r = await fetch("api/progress/" + encodeURIComponent(P), { cache: "no-store" });
          if (!r.ok) throw new Error("load");
          etag = r.headers.get("ETag");
          const d = await r.json();
          return { exists: d !== null, data: () => d, metadata: { fromCache: false } };
        },
        set: async d => {
          const headers = { "Content-Type": "application/json" };
          if (etag) headers["If-Match"] = etag;
          const r = await fetch("api/progress/" + encodeURIComponent(P), {
            method: "PUT", headers, body: JSON.stringify(d)
          });
          if (r.status === 409 || r.status === 428) throw { code: "conflict" };
          if (!r.ok) throw new Error("save");
          etag = r.headers.get("ETag") || etag;
        }
      };
    }
  };
  const user = { id: async () => { await meP; return P; } };

  async function sample(prompt) {
    const text = typeof prompt === "string" ? prompt : prompt.map(m => m.content).join("\n");
    const r = await fetch("api/chat", {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ prompt: text })
    });
    if (r.status === 429) throw { code: "rate_limited" };
    if (!r.ok) throw { code: "failed" };
    const j = await r.json();
    return { text: j.text, truncated: false };
  }
  sample.json = async p => {
    const { text } = await sample(p);
    return JSON.parse(text.replace(/^[^{]*/, "").replace(/[^}]*$/, ""));
  };

  function dictation() {
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SR || !window.isSecureContext) return null;
    let rec = null, fin = () => {}, part = () => {}, st = () => {};
    return {
      onFinal: f => { fin = f; }, onPartial: f => { part = f; }, onState: f => { st = f; },
      start: async () => {
        rec = new SR(); rec.lang = "ar-MA"; rec.interimResults = true;
        rec.onresult = e => { for (let i = e.resultIndex; i < e.results.length; i++) { const t = e.results[i][0].transcript; e.results[i].isFinal ? fin({ text: t }) : part({ text: t }); } };
        rec.onend = () => st({ state: "idle", reason: "stopped" });
        rec.start(); st({ state: "listening" });
      },
      stop: async () => { if (rec) rec.stop(); }
    };
  }

  window.claude = {
    use: async n => {
      const c = await cfg;
      if (n === "tts") return c.tts ? tts : null;
      if (n === "sample") return c.chat ? sample : null;
      if (n === "db") return db;
      if (n === "user") return user;
      if (n === "dictation") return dictation();
      return null;
    }
  };
})();
