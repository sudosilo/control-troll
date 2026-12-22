2026-10-18 scribe. The repo holds only a vercel.json. The live tower apps were deployed from the phone, so the repo is not their source.
2026-10-19 fixer. tower-builder-five serves 404 now; the repo's vercel.json points at a tower-builder folder that does not exist, and the only copy of the game is snapshots/tower-builder-five.html.
2026-11-06 fixer. tower-builder-one was rebuilt with new ids (data-mat buttons, #s-budget, #info-btn, #info-h); the old test ids were stale, so tests/tower-builder-one.json was fixed in control-troll PR 2.
2026-12-22 fixer. tower-builder-one opens a How to play veil on a fresh visit (localStorage seenInfo) that blocks clicks. Tests must press Escape first.
