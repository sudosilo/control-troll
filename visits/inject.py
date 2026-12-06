# Adds the visitor counter script to every sudosilo app, at most LIMIT repos per run
# so Vercel stays under its daily deploy cap. Progress is kept in visits/state.json.
import json, os, re, subprocess, tempfile, shutil

TAG = '<script src="https://2026-10-30-orange-scores.vercel.app/visit.js" defer></script>'
MARK = "orange-scores.vercel.app/visit.js"
LIMIT = int(os.environ.get("LIMIT", "35"))
SKIP = {"control-troll", "sudosilo", "2026-10-30-orange-scores"}
STATE = "visits/state.json"

def run(*a, cwd=None):
    r = subprocess.run(a, cwd=cwd, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()

try: state = json.load(open(STATE))
except Exception: state = {"done": [], "skipped": {}}

code, out = run("gh", "repo", "list", "sudosilo", "--limit", "1000", "--json", "name,isFork,isArchived,isEmpty")
repos = [r["name"] for r in json.loads(out) if not r["isFork"] and not r["isArchived"] and not r["isEmpty"] and r["name"] not in SKIP]
todo = [r for r in sorted(repos) if r not in state["done"] and r not in state["skipped"]]
print(len(repos), "repos,", len(todo), "left to check")

tok = os.environ["GH_TOKEN"]
changed = 0
for name in todo:
    if changed >= LIMIT: break
    d = tempfile.mkdtemp()
    c, o = run("git", "clone", "--depth", "1", f"https://x-access-token:{tok}@github.com/sudosilo/{name}.git", d)
    if c: print("clone fail", name, o[-150:]); shutil.rmtree(d, True); continue
    files = [f for f in ["index.html", "public/index.html"] if os.path.exists(os.path.join(d, f))]
    if not files: state["skipped"][name] = "no index.html"; shutil.rmtree(d, True); continue
    edited = []
    for f in files:
        p = os.path.join(d, f); s = open(p, encoding="utf-8", errors="replace").read()
        if MARK in s: continue
        if re.search(r'http-equiv=["\']Content-Security-Policy', s, re.I): state["skipped"][name] = "page blocks outside scripts"; continue
        if re.search(r"</head>", s, re.I): s = re.sub(r"</head>", TAG + "\n</head>", s, count=1, flags=re.I)
        elif re.search(r"</body>", s, re.I): s = re.sub(r"</body>", TAG + "\n</body>", s, count=1, flags=re.I)
        else: s = s + "\n" + TAG + "\n"
        open(p, "w", encoding="utf-8").write(s); edited.append(f)
    if edited:
        run("git", "-c", "user.name=control-troll-scribe", "-c", "user.email=control-troll-scribe@users.noreply.github.com", "commit", "-qam", "Add visitor counter", cwd=d)
        c, o = run("git", "push", "-q", "origin", "HEAD", cwd=d)
        if c: print("push fail", name, o[-150:])
        else: changed += 1; state["done"].append(name); print("added", name, edited)
    elif name not in state["skipped"]:
        state["done"].append(name)
    shutil.rmtree(d, True)

json.dump(state, open(STATE, "w"), indent=1)
print("changed", changed, "this run;", len(state["done"]), "done,", len(state["skipped"]), "skipped")
