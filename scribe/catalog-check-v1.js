// ORANGE PHONE EDIT
// Checks the retro catalog file in a mohave-wtf checkout before the scribe pushes it.
// Usage: node scribe/catalog-check-v1.js /path/to/mohave-wtf/mohave-wtf-v1-catalog.js
var fs = require("fs"), vm = require("vm");
var file = process.argv[2];
if (!file) { console.log("FAIL give the catalog file path"); process.exit(1); }
var box = {};
try { vm.runInNewContext(fs.readFileSync(file, "utf8") + "\nthis.C = MOHAVE_CATALOG;", box); }
catch (e) { console.log("FAIL catalog does not parse: " + e.message); process.exit(1); }
var C = box.C, bad = [], ids = {}, urls = {};
var lines = ["Entertainment Software", "Multimedia and Audio", "Productivity and Utilities", "Business Solutions", "Financial Software", "Mohave Labs", "Server Products"];
var specKeys = ["engine", "audio", "online", "hardware", "storage", "size"];
if (!Array.isArray(C) || C.length === 0) { console.log("FAIL catalog is empty"); process.exit(1); }
C.forEach(function (p, i) {
  var at = "entry " + i + " (" + (p && p.id) + ")";
  ["id", "url", "line", "date", "title", "tag", "blurb"].forEach(function (k) {
    if (typeof p[k] !== "string" || !p[k].trim()) bad.push(at + " missing " + k);
  });
  if (typeof p.ver !== "string") bad.push(at + " ver must be a string");
  if (ids[p.id]) bad.push(at + " duplicate id");
  ids[p.id] = 1;
  var u = String(p.url).replace(/\/+$/, "");
  if (urls[u]) bad.push(at + " duplicate url");
  urls[u] = 1;
  if (!/^https:\/\//.test(p.url)) bad.push(at + " url must start with https");
  if (lines.indexOf(p.line) < 0) bad.push(at + " unknown line " + p.line);
  if (!/^\d{4}-\d{2}-\d{2}$/.test(p.date)) bad.push(at + " date must be YYYY-MM-DD");
  if (/\u2014/.test(JSON.stringify(p))) bad.push(at + " has an em dash");
  if (p.spec) specKeys.forEach(function (k) {
    if (k === "size" ? typeof p.spec.size !== "number" : typeof p.spec[k] !== "string") bad.push(at + " bad spec." + k);
  });
});
if (bad.length) { bad.forEach(function (b) { console.log("FAIL " + b); }); process.exit(1); }
console.log("ok " + C.length + " titles");
