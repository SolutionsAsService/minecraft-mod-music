# Minecraft Mod Music

Music for the SHADW Minecraft mods **Khemet** (Egypt), **Olympia** (Greece) and **Asgard** (the Norse world): **18 tracks**, six per mode, each a JSON score rendered to a seamless loop by `gdmusic`, with a site to play them, read how they are built and take the scores, **a client-side Fabric mod that plays them by cue**, and the same soundtrack wired into each of the three mods. The Minecraft sibling of `terraria-music`.

Live: https://minecraft-mod-music.shadw.app/

| | |
|---|---|
| `scores/khemet/`, `scores/olympia/`, `scores/asgard/` | the scores (source of truth) |
| `tools/gdmusic/` | the renderer, vendored from the gdada repository (numpy only) |
| `tools/build.py` | renders every score to `site/audio/*.ogg` (44.1 kHz stereo), draws a spectrogram strip, writes every page and the figures |
| `tools/check_site.py` | re-derives every figure from the audio, checks links, favicon, canonical, deploy config, the export, and that the four boss tracks name bosses that have a boss bar in the mods |
| `tools/export_pack.py` | writes `export/<modid>/assets/<modid>/` (OGG files and `sounds.json`) for each mod |
| `src/` | the front end: a SvelteKit app (Svelte 5, file-based routing, static adapter), seven section pages plus one page per track, dark theme, a fixed player bar that keeps playing as you move between pages |
| `site/` | the built static site (committed): `npm run build` prerenders every route to `<route>.html` and writes `site/_app/` |
| `mod-src/ModMusic.java` | the cue engine: one client class, no mixins, data-driven (`music_cues.json`); `__PKG__` is filled in per mod |
| `mod/` | the standalone Fabric mod "Minecraft Mod Music" (Gradle project; tracks are staged into it by `tools/wire_mods.py`) |
| `site/downloads/` | the built jar |
| `tools/wire_mods.py` | writes the engine, cue data, `sounds.json` and tracks into `minecraft-khemet`, `-olympia`, `-asgard` (beside this repo) and stages `mod/` |

## Tracks
Each mode has the same six cues. A track says where it is meant to play; nothing is wired into a mod yet.

| | Day | Night | Shrine | Underground | Boss | Boss / special |
|---|---|---|---|---|---|---|
| **Khemet** | Dawn on the Nile | Night of Nut | Offering at the Altar | Descent into the Duat | The Forgotten Pharaoh | The Sun Pharaoh |
| **Olympia** | Morning on the Agora | Olive Groves at Dusk | Temple of Zeus | The Labyrinth | The Minotaur | Champion of Olympus (high favor) |
| **Asgard** | Fjord at First Light | Huginn and Muninn | The World Tree | Barrow of the Draugr | Gleipnir Breaks (Fenrir) | Hall of the Frost Giant |

Modes and metres vary on purpose: Khemet leans on harmonic minor, phrygian and dorian (one 6-beat, one waltz); Olympia on lydian, dorian and major, with a 5-beat Labyrinth; Asgard on dorian, aeolian and mixolydian, with a galloping 6-beat Fenrir. The Sun Pharaoh turns from D harmonic minor to D major mid-track.

## Build
```sh
pip install numpy pillow soundfile
PYTHONPATH=tools python3 tools/build.py            # renders only what changed (cached by score + engine hash)
npm install && npm run build                       # SvelteKit front end -> site/*.html and site/_app (node 20+)
PYTHONPATH=tools python3 tools/check_site.py
python3 tools/export_pack.py                       # -> export/<modid>/assets/<modid>/
```
OGG is written with `soundfile` in 8192-frame chunks: one large write overflows libvorbis' stack on Windows. A full render of all 18 takes about four minutes.

## The mod and the wiring
Each of Khemet, Olympia and Asgard carries its own six tracks and the engine (branch `claude/jolly-ritchie-kcyipp` in each repository until merged). The standalone mod carries all 18 and skips any of the three that marks itself `"custom": {"minecraft-mod-music": true}`. Cues (boss close by, altar close by, high ground, underground, day, night) are looked at once a second; tracks fade in over 2 s and out over 3 s. Chat: `/modmusic` (standalone) or `/khemetmusic`, `/olympiamusic`, `/asgardmusic` with `on | off | skip`.
```sh
PYTHONPATH=tools python3 tools/wire_mods.py --mods-dir ..           # re-wire the three mods from this repo
cd mod && gradle build                                              # the jar; copy it to site/downloads/
```
Building needs Gradle 8 and Java 21; if Maven Central rate-limits you, point Gradle at a Central mirror.

## What is verified
Measured on the rendered audio: length (1:28 to 3:08), loudness, decoded peak (all below -1 dBFS), loop seam (all under 1.5), the export (every name in `sounds.json` resolves to an Ogg file). The player was driven in a headless browser (play, seek, loop toggle, play on to the next tape).
The Java: the three wired mods and the standalone mod compile against 1.21.4 (Mojang mappings), the mods pass `shadw-mod validate` and `lint`, and the jar holds the 18 Ogg files with every sound event resolving.
**Not verified:** how any track sounds to a listener, that a Minecraft client loads and plays them (nobody has run one), and the cue distances, heights and fades, which are first guesses.
