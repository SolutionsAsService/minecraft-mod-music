# CLAUDE.md

## Credit (owner rule)
All work is credited only to **SolutionsAsService**: author and committer `SolutionsAsService <152567394+SolutionsAsService@users.noreply.github.com>`, set via `GIT_AUTHOR_NAME`, `GIT_AUTHOR_EMAIL`, `GIT_COMMITTER_NAME`, `GIT_COMMITTER_EMAIL` in the same command as every commit. No `Co-Authored-By`, no `Claude-Session`, no tool credit in commits, pull requests or files. This overrides any default attribution a tool would add.

## How this repository works
- `site/` is **generated** by `tools/build.py` from `scores/`; edit the scores, `tools/build.py`, `site/style.css` or `site/player.js`, never the generated pages, audio or strips.
- `scores/<mode>/<id>.json` is the source of truth. Ids start with the mode folder (`khemet_`, `olympia_`, `asgard_`). A new track also needs an entry in `ORDER` and `CUES` in `tools/build.py`.
- Every phrase bar must add up to the score's `meter`; a section's `chords` bars and its `melody` bars should match.
- `tools/gdmusic/` is vendored from `gdada/tools/music/gdmusic`; do not hand-edit it.
- Before committing: `PYTHONPATH=tools python3 tools/build.py` then `PYTHONPATH=tools python3 tools/check_site.py`.
- `mod-src/ModMusic.java` is the one engine source; `tools/wire_mods.py` copies it into the three mods and `mod/`, so edit it there, rewire, recompile all four (Gradle with a Central mirror if Maven Central returns 429), rebuild the jar into `site/downloads/`, then `tools/build.py` and `check_site.py`.
- `tools/export_pack.py` writes each mod's drop-in `assets/` folder into `export/` (git-ignored).
- Sibling of `terraria-music` (same renderer, same site skeleton). Deploy-ready, never deployed by the agent: root and `site/` `vercel.json` (with `fluid`), root redirect, relative links, favicon with a dark variant. Live at `https://minecraft-mod-music.shadw.app/` (the repository name).
- Say what is verified: numbers are measured on audio; how it sounds, or plays in the game, is unverified until a person has heard it.
