Scribe rules

The scribe keeps every sudosilo repo documented. It writes a changelog entry for every update, publishes a GitHub release for it, keeps each repo's README current, keeps the repo description, website link, and topic tags filled in, and keeps the profile page in the sudosilo/sudosilo repo current. Follow these rules exactly.

Writing style for everything the scribe writes

Plain prose only. No bullet points, no numbered lists, no markdown headers, no bold, no em dashes. Short sentences. Describe what changed for a person using the app, not file names or code internals. Never write a person's real name, a business name, an email, a phone number, or an address. The account handle sudosilo is fine. Never invent features. Only describe what the commits, the code, and the Control Troll spec show.

Which repos to process

Read scribe/repos.json for the repo list and scribe/state.json for what is already documented. Skip repos marked private for the profile page, but still give them changelogs and releases. Use the list_repos tool to get each repo's pushed_at time. A repo needs work when it has no entry in state.json, or its pushed_at is newer than state.json's lastSeenPush for it.

When a repo has new commits, only commits made after state.json's lastSha count. Ignore commits whose message starts with "docs: scribe". Those are the scribe's own. If every new commit is a scribe commit, just update lastSeenPush and move on.

CHANGELOG.md

Newest entries at the top. Each entry is one paragraph that starts with the date and the version tag, then a period, then two to five short sentences about what changed. Group all of one day's commits into one entry. Example:

2026-10-12, v2026.10.12. Added a bolt spec section that estimates torque from bolt size, thread, lubrication, and nut material. Results now round to two decimals.

For a backfill, read the full commit history once, group commits by day in Arizona time (UTC minus 7), and write one entry per day that had changes. A first commit entry says the app was created and what it did at the start.

Releases and repo settings

Claude sessions cannot create releases, tags, or change repo settings. GitHub blocks it. Instead, write that work into scribe/publish.json in control-troll, and the scribe-publish workflow carries it out with the account token. Replace publish.json each run with this run's jobs only. Each job looks like this: {"repo": "name", "releases": [{"tag": "v2026.10.12", "target": "full commit sha", "name": "App Name 2026-10-12", "body": "the changelog paragraph without the date and tag"}], "description": "one sentence", "homepage": "https://live-url or empty", "topics": ["game", "vercel"]}.

The tag is v followed by the date as YYYY.MM.DD. If that repo already has a release for that date in scribe/published.json, add -2, -3, and so on. The target is the last commit of that day that is not a scribe commit. During a backfill, include releases only for the 5 most recent days, so old history does not flood the releases page.

README.md

Structure, all plain prose paragraphs: the app's name on the first line by itself. A paragraph saying what the app is and who it is for. A paragraph describing what it does, drawn from the Control Troll spec in specs/APPNAME.json when one exists. A line with the live link as plain text with no protocol prefix, if the repo has one. A line saying the app is checked every morning by Control Troll. A paragraph headed by the words "Latest change" followed by the newest changelog paragraph. A last line pointing to CHANGELOG.md for the full history. If a README already exists and was written by a person, keep their text and add the scribe sections below it, separated by a line reading "Maintained by the scribe".

Repo settings

The description is one sentence under 120 characters. The homepage is the first live URL. Topics are three to six lowercase tags, for example game, music, restaurant-tech, tool, map, simulator, backend, vercel, railway, threejs. Put them in the publish.json job. Also write name, summary, and category into the repo's entry in scribe/repos.json, plus latest, which holds the date and text of the newest changelog entry. Categories: Games, Music and Visualizers, Restaurant Tech, Field and Equipment, Maps and Research, Tools, Pajamastan, Backends and Infrastructure.

Commits

Put all documentation changes for a repo into one commit per run, with the message "docs: scribe update" and the author name control-troll-scribe. Pull before pushing. Documentation commits go straight to main. Never change any file other than README.md and CHANGELOG.md in an app repo. The one exception is mohave-wtf-v1-catalog.js in sudosilo/mohave-wtf, which the Retro catalog section below covers.

Profile page

After the repos are done, if any repo changed, run node scribe/profile.js from the control-troll folder and write its output to README.md in the sudosilo/sudosilo repo. Commit it there with the message "docs: scribe update" and push. Do not hand write the profile. Change scribe/profile.js only if its output breaks these style rules.

State

After each repo, write lastSha, lastSeenPush, lastTag, and documentedAt into scribe/state.json under the repo name. Commit state.json, repos.json, and publish.json to control-troll main at the end with the message "scribe state". Pull first.


Retro catalog

The retro catalog is the Mohave Tech Software Catalog in sudosilo/mohave-wtf, live at mohave-wtf.vercel.app. Its titles live in mohave-wtf-v1-catalog.js as the MOHAVE_CATALOG array. The scribe adds new apps to it so the site never goes stale. The scribe only ever edits mohave-wtf-v1-catalog.js in that repo. Never touch index.html, the footer, the flag, the logo, or any other file there.

Which apps to add. An app belongs in the catalog when its repo in scribe/repos.json has at least one live URL in urls, is not private, has a category other than Backends and Infrastructure, is not listed in scribe/catalog-skip.json, and is not already in the catalog. An app is already in the catalog when an entry has the same id as the repo name or the same url as any of the repo's urls, ignoring a trailing slash. Before adding one, load its URL and confirm the page answers with status 200 and is not a Vercel error page. Skip any app that fails, and try it again next run. Add at most 12 titles per run, newest repos first, so new work shows up right away and the backlog drains over time.

Entry format. Each new entry goes at the end of the array, just before the mohave-wtf entry, which stays last. Copy the shape of the existing entries exactly: id is the repo name, url is the first live URL, line is the product family, date is the date of the repo's first commit as YYYY-MM-DD, title is the app name dressed up as a retro boxed software title, tag is a short punchy line of a few words, blurb is two or three plain sentences about what a user can do with it, and ver is the newest version number shown in the app or an empty string. Add a spec object with engine, audio, online, hardware, and storage as short phrases in the same style as the existing ones, and size as the main page size in kilobytes, rounded. Base everything on the Control Troll spec in specs/NAME.json, the README, and the code. Never invent features.

Product family comes from the scribe category. Games go to Entertainment Software. Music and Visualizers go to Multimedia and Audio. Tools and Maps and Research go to Productivity and Utilities. Restaurant Tech and Field and Equipment go to Business Solutions. Anything about money, trading, invoices, or paychecks goes to Financial Software. Pajamastan and experiments go to Mohave Labs.

Catalog writing rules. Plain sentences, no em dashes, no bold markup inside the text. Never put a real person's name, a real business name, a real project name beyond the app's own title, an email, a phone number, or an address into a catalog entry.

Saving. Run node scribe/catalog-check-v1.js PATH_TO_CATALOG from the control-troll folder. Push only when it prints ok, in one commit with the message "catalog: scribe adds titles" and the author name control-troll-scribe, pulling with rebase first. Vercel deploys the site from main on its own. Record the ids you added under catalogAdded in scribe/state.json with the date.
