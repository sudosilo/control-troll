// Builds the profile README for the sudosilo/sudosilo repo as a short statistics page.
// The full app list lives on mohave.wtf, so this page only counts and summarizes.
// Usage: node scribe/profile.js > README.md
const fs = require("fs");
const path = require("path");
const read = (f, d) => { try { return JSON.parse(fs.readFileSync(path.join(__dirname, "..", f), "utf8")); } catch (e) { return d; } };

const repos = read("scribe/repos.json", { repos: {} }).repos;
const published = read("scribe/published.json", { releases: [] });
const status = read("status.json", { apps: [] });
const history = read("history.json", { days: {} });

const all = Object.values(repos);
const live = all.filter((r) => r.urls && r.urls.length).length;
const count = (cat) => all.filter((r) => r.category === cat).length;
const plural = (n, one, many) => n + " " + (n === 1 ? one : many);

const apps = (status.apps || []).filter(Boolean);
const up = apps.filter((a) => a.up).length;
const clean = apps.filter((a) => a.up && (a.tests || []).every((t) => t.pass)).length;
const tests = apps.reduce((n, a) => n + (a.tests || []).length, 0);
const days = Object.keys(history.days || {}).sort();
const checked = status.checkedAt ? new Date(new Date(status.checkedAt).getTime() - 7 * 3600 * 1000).toISOString().slice(0, 10) : null;

const cats = [
  [count("Games"), "game", "games"],
  [count("Tools"), "tool", "tools"],
  [count("Music and Visualizers"), "music and visualizer app", "music and visualizer apps"],
  [count("Backends and Infrastructure"), "backend", "backends"],
  [count("Field and Equipment"), "field and equipment app", "field and equipment apps"],
  [count("Restaurant Tech"), "restaurant tech app", "restaurant tech apps"],
  [count("Maps and Research"), "maps and research app", "maps and research apps"],
  [count("Pajamastan"), "Pajamastan project", "Pajamastan projects"],
].filter((c) => c[0]).map((c) => plural(c[0], c[1], c[2]));

const out = [];
out.push("sudosilo");
out.push("Solo developer shipping small web apps, games, tools, and backends, most of them built and deployed from a phone. The full catalog, sorted and searchable, lives at mohave.wtf.");
out.push("By the numbers. " + all.length + " repos and " + live + " live apps: " + cats.slice(0, -1).join(", ") + ", and " + cats[cats.length - 1] + ". " + (published.releases || []).length + " releases published, each with a changelog entry.");
if (apps.length) {
  out.push("Health. Every live app is opened and clicked through each morning by Control Troll. On the last check" + (checked ? ", " + checked : "") + ", " + up + " of " + apps.length + " apps loaded and " + clean + " passed all of their tests, out of " + tests + " scripted tests in total. The daily record goes back " + days.length + " days, to " + (days[0] || "the start") + ".");
}
out.push("How it runs. Four automated workers keep the account maintained. The morning check tests every app. A fix agent opens pull requests for anything broken. A scribe writes the changelogs, releases, and READMEs. HeckleTroll reviews every new commit and posts what it finds.");

const recent = Object.entries(repos).filter(([, r]) => r.latest && r.summary && !r.private)
  .sort((a, b) => b[1].latest.date.localeCompare(a[1].latest.date)).slice(0, 5);
if (recent.length) {
  const gist = (t) => { const s = t.split(". ").filter((x) => !/^First release\.?$/.test(x)); return (s[0] || t).replace(/\.?$/, "."); };
  out.push("Latest updates");
  out.push(recent.map(([name, r]) => r.latest.date + ". " + (r.name || name) + ". " + gist(r.latest.text)).join("  \n"));
}
out.push("Updated automatically by the scribe.");
process.stdout.write(out.join("\n\n") + "\n");
