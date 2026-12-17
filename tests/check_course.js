"use strict";

const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const { execFileSync } = require("node:child_process");

const root = path.resolve(__dirname, "..");
const names = fs.readdirSync(path.join(root, "app/web"))
  .filter(name => /^course\d*\.js$/.test(name))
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

const lessonOrder = current.COURSE.map(lesson => lesson.id);
assert.equal(byId.get("kan").lv, 5, "ik-vorm werkwoorden belong in level 5");
assert.equal(byId.get("pastI").lv, 5, "ik-vorm past tense belongs in level 5");
assert.ok(lessonOrder.indexOf("verbs1") < lessonOrder.indexOf("kan"), "teach the verb base before ik-vormen");
assert.ok(lessonOrder.indexOf("kan") < lessonOrder.indexOf("pastI"), "teach present before past");
assert.ok(lessonOrder.indexOf("pastI") < lessonOrder.indexOf("verbs2"), "keep the two ik-vorm lessons together");

const retired = new Set(current.DARIJA_RETIRED_ITEMS || []);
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
    const currentItems = new Map(newLesson.w.map(item => [item[1], item]));
    for (const oldItem of oldLesson.w) {
      assert.ok(currentItems.has(oldItem[1]),
        "Existing progress key removed or renamed: " + oldLesson.id + "|" + oldItem[1]);
      assert.equal(currentItems.get(oldItem[1])[0], oldItem[0],
        "Existing Arabic text changed: " + oldLesson.id + "|" + oldItem[1]);
      assert.equal(currentItems.get(oldItem[1])[1], oldItem[1],
        "Existing Latin text changed: " + oldLesson.id + "|" + oldItem[1]);
    }
  }
  console.log("Compatibility: all lesson IDs and old Latin progress keys preserved.");
}

// Compile, but do not execute, the inline browser code.
const html = fs.readFileSync(path.join(root, "app/web/index.html"), "utf8");
const inlineScripts = [...html.matchAll(/<script(?:\s[^>]*)?>([\s\S]*?)<\/script>/gi)]
  .map(match => match[1]).filter(source => source.trim());
assert.ok(inlineScripts.length, "Expected inline application script");
for (const source of inlineScripts) new Function(source);

assert.ok(!/makeQ\([^)]*"type"/.test(html), "Halil wil alleen klikvragen: geen typvragen aanvragen");
// Lesvoortgang telt alleen actieve (niet-uitgefaseerde) items, anders kan een les nooit 100% worden.
assert.ok(html.includes("const doneP=l=>{const its=items(l);"), "Lesson progress must count only active items");

console.log("Course valid: " + current.COURSE.length + " lessons, " + total + " source items, no duplicate Latin keys.");
console.log("Retired items explicitly marked: " + retired.size + ".");
console.log("Inline browser JavaScript parsed: " + inlineScripts.length + " block(s).");
