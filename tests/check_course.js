"use strict";

const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const { execFileSync } = require("node:child_process");

const root = path.resolve(__dirname, "..");
const names = fs.readdirSync(path.join(root, "app/web"))
  .filter(name => /^course\\d*\\.js$/.test(name))
  .sort((a, b) => a.localeCompare(b, "en", { numeric: true }));

function load(ref) {
  const window = {};
  for (const name of names) {
    const file = "app/web/" + name;
    const source = ref
      ? execFileSync("git", ["show", ref + ":" + file], { cwd: root, encoding: "utf8" })
      : fs.readFileSync(path.join(root, file), "utf8");
    vm.runInNewContext(source, { window }, { filename: file });
  }
  return window;
}

const current = load(null);
assert.ok(Array.isArray(current.COURSE), "window.COURSE must be an array");

let total = 0;
const byId = new Map();
for (const lesson of current.COURSE) {
  assert.ok(lesson.id && Array.isArray(lesson.w), "Each lesson needs an id and word list");
  assert.ok(!byId.has(lesson.id), "Duplicate lesson id: " + lesson.id);
  byId.set(lesson.id, lesson);
  const seen = new Set();
  for (const item of lesson.w) {
    assert.ok(Array.isArray(item) && item.length === 3, "Malformed item in " + lesson.id);
    const arabic = item[0], latin = item[1], meaning = item[2];
    assert.ok(typeof arabic === "string" && typeof latin === "string" && typeof meaning === "string",
      "Non-string word item in " + lesson.id);
    assert.ok(latin.trim(), "Empty Latin progress key in " + lesson.id);
    assert.ok(!seen.has(latin), "Duplicate Latin key " + lesson.id + "|" + latin);
    seen.add(latin);
    total++;
  }
}

const retired = new Set(current.DARIJA_RETIRED_ITEMS || []);
assert.ok(retired.has("pharmacy|dwa d lk7ba"), "Retired pharmacy progress key must remain marked");
for (const key of retired) {
  const parts = key.split("|");
  const lesson = byId.get(parts[0]);
  assert.ok(lesson && lesson.w.some(item => item[1] === parts[1]),
    "Retired progress key must remain in source: " + key);
}

// Compare with origin/main when available: old progress keys must never disappear or be renamed.
let baseline = null;
try {
  baseline = load("origin/main");
} catch (error) {
  console.warn("Compatibility baseline skipped: origin/main is unavailable.");
}
if (baseline) {
  const latest = new Map(current.COURSE.map(lesson => [lesson.id, lesson]));
  for (const oldLesson of baseline.COURSE) {
    const newLesson = latest.get(oldLesson.id);
    assert.ok(newLesson, "Existing lesson id removed: " + oldLesson.id);
    const currentKeys = new Set(newLesson.w.map(item => item[1]));
    for (const oldItem of oldLesson.w) {
      assert.ok(currentKeys.has(oldItem[1]),
        "Existing progress key removed or renamed: " + oldLesson.id + "|" + oldItem[1]);
    }
  }
  console.log("Compatibility: all lesson IDs and old Latin progress keys preserved.");
}

// Compile, but do not execute, the inline browser code.
const html = fs.readFileSync(path.join(root, "app/web/index.html"), "utf8");
const inlineScripts = [...html.matchAll(/<script(?:\\s[^>]*)?>([\\s\\S]*?)<\\/script>/gi)]
  .map(match => match[1]).filter(source => source.trim());
assert.ok(inlineScripts.length, "Expected inline application script");
for (const source of inlineScripts) new Function(source);

assert.ok(html.includes('index===0?["type"]'), "A typed recall question must be guaranteed in normal lessons");
assert.ok(html.includes('get("kind")==="1"'), "Child mode query switch must be present");
assert.ok(html.includes("CHILD_MAX_LEVEL=3"), "Child mode must remain limited to the first three levels");

console.log("Course valid: " + current.COURSE.length + " lessons, " + total + " source items, no duplicate Latin keys.");
console.log("Retired items explicitly marked: " + retired.size + ".");
console.log("Inline browser JavaScript parsed: " + inlineScripts.length + " block(s).");
