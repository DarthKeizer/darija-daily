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

  let audio = null;
  const tts = {
    speak: t => new Promise((res, rej) => {
      try {
        if (audio) audio.pause();
        audio = new Audio("api/tts?t=" + encodeURIComponent(t));
        audio.onended = () => res();
        audio.onerror = () => rej({ code: "failed" });
        audio.play().catch(() => rej({ code: "failed" }));
      } catch (e) { rej({ code: "failed" }); }
    }),
    stop() { if (audio) audio.pause(); },
    onState() {}, setRate() {}
  };

  const db = {
    doc: () => ({
      get: async () => {
        const r = await fetch("api/progress/" + encodeURIComponent(P));
        if (!r.ok) throw new Error("load");
        const d = await r.json();
        return { exists: d !== null, data: () => d, metadata: { fromCache: false } };
      },
      set: async d => {
        const r = await fetch("api/progress/" + encodeURIComponent(P), {
          method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify(d)
        });
        if (!r.ok) throw new Error("save");
      }
    })
  };
  const user = { id: async () => P };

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
