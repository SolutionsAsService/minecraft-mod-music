# DESIGN-LOG: Minecraft Mod Music

Run: DADA, Full scope for the site (new repository), Adaptive mode (the work serves players and modders). Bounded by the owner's "never stall" rule: one build-and-look round after the first full build, open items logged.
**Honest status:** the panel was one author writing the seats in turn, not independent agents, and no ledger import was run, so S2 and S3 are **not met**; this is an incomplete run in the DADA sense. The measurements below are real, and the music has not been listened to.

## Traversal plan
- Seed: Stance *a site is a thing you use* (the player is the point), carried over from Terraria Music so the two libraries read as siblings; Rules *one grid*, *real type scale*; Breaker *cut-paper collage*: every mode is a different paper stock glued onto the same page.
- Mode identity (each its own front end, one skeleton):
  - **Khemet**: papyrus stock with fibre lines, lapis and gold, a stepped-triangle header edge, a sun-over-pyramid cut-out, a misregistered gold shadow under the title.
  - **Olympia**: marble stock with faint veining, navy and terracotta, a Greek-key meander header edge, a pediment-and-columns cut-out, a wide-tracked serif title with a double rule.
  - **Asgard**: slate stock with diagonal hatching, near-black and rune red, a hatched header edge, a rune-like stamp (a staff with branches over a chevron), the title as a tilted black block.
- Form chosen: **the wall**: three columns, one per mode, each its own stock, six tapes each (play button, label with its cue, its own printed spectrogram in the mode's colours). Tapes link to a track page; the strip seeks; a Loop / Play-on button chooses between looping one track and running down the column.
- Music: six cues per mode (day, night, shrine, underground, boss, boss or special), chosen from each mod's real content (boss bars exist for the Forgotten Pharaoh, the Sun Pharaoh, the Minotaur and Fenrir; the Jotunn and the Draugr Lord have none and the page says so). Modes and metres differ per track so the library does not sound like one piece in three costumes.

## Moves
| | Move | Result |
|---|---|---|
| M1 | 18 scores written, rendered at 44.1 kHz | all under -1 dBFS peak, seams 0.09 to 0.70 (under 1.5 is clean), 1:28 to 3:08 |
| M2 | Wall as hero, themed per column via CSS variables | complete at 1280 x 900; columns collapse to a stack at 1020 px |
| M3 | Mobile check at 375 x 812 | first build overflowed sideways (scrollWidth 435: the no-wrap hero title); fixed, now 375 |
| M4 | Player: one audio element, tape toggles, strip seeks, loop or play-on | headless browser: play, playhead 2.7 percent after 2 s, play-on advanced to the next tape (needed a server with byte ranges; Python's `http.server` has none) |
| M5 | Copy audit | three descriptions overclaimed (one said "no minor third anywhere" over a score with Em and Am chords); rewritten |

## Compliance
- Figures re-measured by `tools/check_site.py` after the last build; boss-bar claims checked against the mod sources when they sit beside this repo.
- Not done: independent critics, ledger import, a human grade, a listening test, a screen-reader pass, a dark page theme (the favicon has one), a compiled in-game wiring in any mod.
- The Impact font is not installed on the build machine, so screenshots here used the fallback sans; the intended condensed headline face is a system-font stack and shows on machines that have it.

## Open items
Wire the tracks into the three mods (client music tick: time, biome, structure, boss bar); a dark page theme; MP3 fallback for old Safari (needs ffmpeg); more cues (rain, nether, sailing, Atlantis); a listening pass by a person.

## Round 2 (owner feedback: "a C plus", the slanted title looks weird, bad colors)
- **Diagnosis, accepted:** the cut-paper skin copied from Terraria did not suit three very different worlds: rotated title and tapes read as a rendering bug, the cream and primary-colour stocks were muddy, and the Impact face was absent on most machines.
- **Changes:** dark listening-room theme, one neutral base and one accent pair per mode; sentence-case serif headlines, nothing rotated; a generated banner scene per mode (pyramids and sun, temple at dusk, aurora and the world tree); tracks as rows with a spectrogram drawn from the shipped OGG in the mode's colours; a fixed player bar (seek, time, loop or play-on, volume); a Mod page with the download, SHA-256, controls, every cue and an honest checked and not-checked list.
- **Also found while reviewing:** the chat command was registered only for the first cue set (the standalone mod would have exposed `/khemetmusic`, not `/modmusic`); fixed in the engine, all four projects recompiled.
- **Not done:** independent critics, a human grade, a listening test, a light theme, any run of a Minecraft client.

## Round 3: the front end is a Vue 3 app (2026-12-05)
Owner: "redo the front ends as vue js frameworks". The look is unchanged (the banners were graded A+ and the site A): the same CSS and markup, now Vue single-file components in `web/src/` (Home, Mode, Track, Mod, Scores, About; `TrackRow`, `PlayerBar`, `Banner`). One `usePlayer` composable owns the single `Audio` element, so playback survives route changes (the old pages reloaded and stopped it). `vite-ssg` prerenders every route to a static HTML file with its own title, description, canonical and social tags (`@unhead/vue`), so the deploy and search engines still get plain HTML and the page hydrates in the browser. Python still renders audio and data; it no longer writes pages. Checked: `check_site.py` ok (25 pages, all prerendered), headless browser at 1280 and 375 px: play, bar, route changes keep playing, loop/play-on toggle, no console errors.

### Round 3b: Nuxt (2026-12-05)
Owner: "it doesn't look built, make sure to do nuxt js framework". The Vue app is now a Nuxt 3 project (`nuxt.config.ts`, `web/pages` with file-based routing: `index`, `[game]`, `t-[id]`, `mod`, `scores`, `about`; auto-imported components and composables; `useSeoMeta` and `useHead` per page). `nuxt generate` prerenders 27 routes; `web/scripts/publish.mjs` copies the rendered pages and `_nuxt/` into the committed `site/`, which Python still fills with audio and data (served in dev and generate as Nitro public assets). Checked again in headless Chromium at 1280 and 375 px: no console or hydration warnings, playback survives navigation. To let the platform build instead, set `framework: nuxt`, `buildCommand: npm run generate`, output `.output/public`; not done because it is unknown here whether the host builds Nuxt.

### Round 3c: SvelteKit (2026-12-05)
Owner: "do those in svelte format". The front end is now a SvelteKit project with Svelte 5 (`src/routes`: `+layout.svelte`, `+page.svelte`, `[game=mode]`, `t-[id]`, `mod`, `scores`, `about`; `src/lib`: the player as a `$state` module, `TrackRow`, `PlayerBar`, `Banner`, `Seo`). adapter-static prerenders 25 pages as `<route>.html` (the file names the site always had, with no route-folder clash for `scores`); `scripts/publish.mjs` copies them and `_app/` into the committed `site/`. Markup and CSS are unchanged. Checked in headless Chromium at 1280 and 375 px: play, bar, playback surviving route changes, loop and play-on, no console errors; `check_site.py` ok. The Nuxt version is replaced, not kept.
