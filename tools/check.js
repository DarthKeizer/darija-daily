// Controleert de cursus: laden, unieke les-id's, geen dubbele Latijnse vormen per les,
// en of het Arabische schrift bij de Latijnse vorm past (markeert verdachte items, verandert niets).
// Gebruik: node tools/check.js   (exitcode 1 bij echte fouten; verdachte items zijn alleen een waarschuwing)
const fs = require("fs"), path = require("path");
const web = path.join(__dirname, "..", "app", "web");
global.window = {};
const files = fs.readdirSync(web).filter(f => /^course\d*\.js$/.test(f)).sort((a, b) => (parseInt(a.slice(6)) || 1) - (parseInt(b.slice(6)) || 1));
for (const f of files) require(path.join(web, f));
const C = window.COURSE;
let errors = 0;
const ids = new Set();
for (const l of C) {
  if (ids.has(l.id)) { console.log("FOUT dubbele les-id:", l.id); errors++; }
  ids.add(l.id);
  const seen = new Set();
  for (const w of l.w) {
    if (w.length !== 3 || w.some(x => typeof x !== "string" || !x.trim())) { console.log("FOUT onvolledig item in", l.id, JSON.stringify(w)); errors++; }
    if (seen.has(w[1])) { console.log("FOUT dubbele Latijnse vorm in", l.id + ":", w[1]); errors++; }
    seen.add(w[1]);
  }
}
// medeklinker-skelet van Arabisch en Latijn vergelijken
const A = {"ب":"b","ت":"t","ث":"t","ج":"j","ح":"7","خ":"x","د":"d","ذ":"d","ر":"r","ز":"z","س":"s","ش":"c","ص":"s","ض":"d","ط":"t","ظ":"d","ع":"3","غ":"g","ف":"f","ق":"9","ك":"k","ڭ":"g","گ":"g","ل":"l","م":"m","ن":"n","ه":"h","پ":"p","ڤ":"v"};
const ar = s => [...s].map(c => A[c] ?? "").join("").replace(/(.)\1+/g, "$1");
const lat = s => s.toLowerCase().replace(/sh/g, "c").replace(/kh/g, "x").replace(/gh/g, "g").replace(/ch/g, "c").replace(/dj/g, "j")
  .replace(/[^a-z0-9]/g, "").replace(/[aeiouyw2]/g, "").replace(/(.)\1+/g, "$1");
const lev = (a, b) => { const m = [...Array(b.length + 1).keys()]; for (let i = 1; i <= a.length; i++) { let p = m[0]; m[0] = i; for (let j = 1; j <= b.length; j++) { const t = m[j]; m[j] = Math.min(m[j] + 1, m[j - 1] + 1, p + (a[i - 1] === b[j - 1] ? 0 : 1)); p = t } } return m[b.length] };
let warn = 0;
for (const l of C) for (const [a, t, e] of l.w) {
  let x = ar(a); const y = lat(t); if (!y) continue;
  if (x.startsWith("l") && !y.startsWith("l")) x = x.slice(1); // lidwoord al- voor zonneletters
  const d = lev(x, y) / Math.max(x.length, y.length);
  if (d > 0.45 && (Math.max(x.length, y.length) >= 4 || d >= 0.75)) { console.log(`LET OP schrift/uitspraak (${d.toFixed(2)}) ${l.id}: ${t} | ${a} | ${e}`); warn++; }
}
const n = C.reduce((s, l) => s + l.w.length, 0);
console.log(`${C.length} lessen, ${n} items, ${errors} fouten, ${warn} om na te kijken.`);
process.exit(errors ? 1 : 0);
