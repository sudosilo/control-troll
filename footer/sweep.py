# Footer agent. Puts the one shared footer on every sudosilo app and keeps it there.
# Pasted creator seal blocks get swapped for the one line that loads the shared footer.
# Pages with no footer get the line added. Improvised footers, flags or symbols that are not
# the shared footer get listed in footer/report.json for review. At most LIMIT repos change per run
# so Vercel stays under its daily deploy cap. After every repo is done it rechecks repos pushed since its last look.
import json, os, re, subprocess, tempfile, shutil

TAG = '<script src="https://2026-10-30-orange-scores.vercel.app/mtg-footer-v1.js" defer></script>'
MARK = "mtg-footer-v1.js"
LIMIT = int(os.environ.get("LIMIT", "30"))
SKIP = {"control-troll", "sudosilo", "2026-10-30-orange-scores", "sudosilo.github.io"}
STATE, REPORT = "footer/state.json", "footer/report.json"
SEAL = re.compile(r"[ \t]*<!--[ =]*\s*MOHAVE TECHNOLOGY GROUP // CREATOR SEAL.*?END CREATOR SEAL[ =]*-->[ \t]*\n?", re.S)
SEAL_LOOSE = re.compile(r"MOHAVE TECHNOLOGY GROUP // CREATOR SEAL")
FOREIGN = re.compile(r"<footer\b|[\U0001F1E6-\U0001F1FF]{2}|\U0001F3F4|\u262D|\u5350|\u534D|class=[\"'][^\"']*flag", re.I)
SKIP_DIRS = {"node_modules", ".git", "snapshots", "dist", "build", "vendor", "tests", "test"}

FULLSCREEN = re.compile(r"(?:html|body)[^{}]*\{[^}]*overflow\s*:\s*hidden", re.I)
MENU = re.compile(r'<(div|aside|nav)\b[^>]*\bid=["\'](sideMenu|menu|drawer|sidebar|sideNav|navMenu)["\'][^>]*>', re.I)

def seal_spot(n):
    # Full screen apps never scroll, so a footer added to the page lands under the app. Put it at the bottom of the side menu.
    if "mtgSealContainer" in n or not FULLSCREEN.search(n): return n, None
    m = MENU.search(n)
    if not m: return n, "full screen app with no side menu for the footer"
    tag, depth = m.group(1).lower(), 0
    for t in re.finditer(r"<" + tag + r"\b|</" + tag + r">", n[m.start():], re.I):
        depth += -1 if t.group().startswith("</") else 1
        if depth == 0:
            c = m.start() + t.start()
            return n[:c] + '  <div id="mtgSealContainer"></div>\n' + n[c:], None
    return n, "side menu found but not closed"

def run(*a, cwd=None):
    r = subprocess.run(a, cwd=cwd, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()

def load(p, d):
    try: return json.load(open(p))
    except Exception: return d

def pages(d):
    out = []
    for root, dirs, files in os.walk(d):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS and not x.startswith(".")]
        for f in files:
            if f.endswith(".html") and "crazygames" not in f.lower() and "crazygames" not in root.lower():
                out.append(os.path.relpath(os.path.join(root, f), d))
    return sorted(out)

def entry(d, files):
    # the page the app opens on: index.html, else what vercel.json rewrites / to, else the only or highest version page at the top
    if "index.html" in files: return "index.html"
    try:
        for r in json.load(open(os.path.join(d, "vercel.json"))).get("rewrites", []):
            if r.get("source") == "/" and r.get("destination", "").lstrip("/") in files: return r["destination"].lstrip("/")
    except Exception: pass
    top = [f for f in files if "/" not in f]
    return sorted(top)[-1] if top else None

state = load(STATE, {"seen": {}})
report = load(REPORT, {})
code, out = run("gh", "repo", "list", "sudosilo", "--limit", "1000", "--json", "name,isFork,isArchived,isEmpty,pushedAt")
repos = [r for r in json.loads(out) if not r["isFork"] and not r["isArchived"] and not r["isEmpty"] and r["name"] not in SKIP]
todo = sorted([r for r in repos if state["seen"].get(r["name"]) != r["pushedAt"]], key=lambda r: r["name"] in state["seen"])
print(len(repos), "repos,", len(todo), "to check")

tok = os.environ["GH_TOKEN"]
changed = 0
for r in todo:
    if changed >= LIMIT: break
    name = r["name"]; d = tempfile.mkdtemp()
    c, o = run("git", "clone", "--depth", "1", f"https://x-access-token:{tok}@github.com/sudosilo/{name}.git", d)
    if c: print("clone fail", name, o[-150:]); shutil.rmtree(d, True); continue
    files = pages(d)
    if not files:
        report[name] = {"status": "no pages"}; state["seen"][name] = r["pushedAt"]; shutil.rmtree(d, True); continue
    main = entry(d, files); edited, notes = [], []
    for f in files:
        p = os.path.join(d, f); s = open(p, encoding="utf-8", errors="replace").read(); n = s
        n = SEAL.sub(TAG + "\n" if MARK not in n else "", n, count=1)
        n = SEAL.sub("", n)
        if SEAL_LOOSE.search(n): notes.append(f + ": pasted seal block could not be swapped")
        if f == main and MARK not in n and re.search(r"<html|<body", n, re.I):
            if re.search(r'http-equiv=["\']Content-Security-Policy', n, re.I): notes.append(f + ": page blocks outside scripts")
            elif re.search(r"</body>", n, re.I): n = re.sub(r"</body>", TAG + "\n</body>", n, count=1, flags=re.I)
            else: n = n + "\n" + TAG + "\n"
        if MARK in n:
            n, why = seal_spot(n)
            if why: notes.append(f + ": " + why)
        rest = n.replace(TAG, "")
        if FOREIGN.search(rest) and MARK in n: notes.append(f + ": has its own footer, flag or symbol beside the shared footer")
        elif FOREIGN.search(rest): notes.append(f + ": has a footer, flag or symbol that is not the shared footer")
        if n != s: open(p, "w", encoding="utf-8").write(n); edited.append(f)
    status = "ok"
    if edited:
        run("git", "-c", "user.name=control-troll-footer", "-c", "user.email=control-troll-footer@users.noreply.github.com", "commit", "-qam", "footer: load the shared footer", cwd=d)
        c, o = run("git", "push", "-q", "origin", "HEAD", cwd=d)
        if c: print("push fail", name, o[-150:]); status = "push failed"
        else: changed += 1; print("updated", name, edited)
    report[name] = {"status": status if not notes else "review", "updated": edited, "notes": notes}
    if status != "push failed": state["seen"][name] = r["pushedAt"] if not edited else "updated by footer agent"
    shutil.rmtree(d, True)

# Daily report, posted as a comment on the footer agent issue by the workflow.
import datetime, urllib.request
left = len([r for r in repos if state["seen"].get(r["name"]) != r["pushedAt"] and state["seen"].get(r["name"]) != "updated by footer agent"])
review = sorted(k for k, v in report.items() if v.get("status") == "review")
done_today = [r["name"] for r in todo if report.get(r["name"], {}).get("updated")][:LIMIT]
try:
    om = json.load(urllib.request.urlopen("https://2026-10-30-orange-scores.vercel.app/api/hit?onemoney=1", timeout=20))
    taps, paid, cents = sum(om["taps"].values()), sum(om["paid"].values()), sum(om["cents"].values())
    money = f"One money so far: {taps} taps, {paid} paid, ${cents/100:.2f}. By site: https://2026-10-30-orange-scores.vercel.app/onemoney-v1.html"
except Exception:
    money = "One money count was not reachable this run."
lines = [f"Footer agent report for {datetime.date.today().isoformat()}", "",
         ("Put the shared footer on: " + ", ".join(done_today)) if done_today else "No repos needed the footer today.",
         f"Repos still waiting their turn: {left}.",
         ("Needs a look, own footer or flag beside or instead of the shared one: " + ", ".join(review)) if review else "Nothing needs a look.",
         money]
open("footer/today.md", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))

json.dump(state, open(STATE, "w"), indent=1, sort_keys=True)
json.dump(report, open(REPORT, "w"), indent=1, sort_keys=True)
print("changed", changed, "this run;", sum(1 for v in report.values() if v.get("status") == "review"), "repos need review")
