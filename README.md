# Minecraft Music

Music for the SHADW Minecraft mods **Khemet** (Egypt), **Olympia** (Greece) and **Asgard** (the Norse world): **18 tracks**, six per mode, each a JSON score rendered to a seamless loop by `gdmusic`, with a front-end to play them, read how they are built and take the scores. The Minecraft sibling of `terraria-music`, in the same style.

Live address (when deployed): `https://minecraft-music.shadw.app/`

| | |
|---|---|
| `scores/khemet/`, `scores/olympia/`, `scores/asgard/` | the scores (source of truth) |
| `tools/gdmusic/` | the renderer, vendored from the gdada repository (numpy only) |
| `tools/build.py` | renders every score to `site/audio/*.ogg` (44.1 kHz stereo), draws a spectrogram strip, writes every page and the figures |
| `tools/check_site.py` | re-derives every figure from the audio, checks links, favicon, canonical, deploy config, the export, and that the four boss tracks name bosses that have a boss bar in the mods |
| `tools/export_pack.py` | writes `export/<modid>/assets/<modid>/` (OGG files and `sounds.json`) for each mod |
| `site/` | the static site (committed; seven section pages plus one page per track) |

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
PYTHONPATH=tools python3 tools/check_site.py
python3 tools/export_pack.py                       # -> export/<modid>/assets/<modid>/
```
OGG is written with `soundfile` in 8192-frame chunks: one large write overflows libvorbis' stack on Windows. A full render of all 18 takes about four minutes.

## Use in a mod
Copy `export/<modid>/assets/` into the mod's `src/main/resources/`, register a sound event per track (`<modid>:music.<track id>`) and start it from the client. The site's *In a mod* page has a sketch; it has not been compiled.

## What is verified
Measured on the rendered audio: length (1:28 to 3:08), loudness, decoded peak (all below -1 dBFS), loop seam (all under 1.5), the export (every name in `sounds.json` resolves to an Ogg file). The player was driven in a headless browser (play, seek, loop toggle, play on to the next tape).
**Not verified:** how any track sounds to a listener, that Minecraft loads and plays these files, that the Java sketch compiles, and what a boss fight sounds like with a track under it.
