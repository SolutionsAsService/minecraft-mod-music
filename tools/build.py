#!/usr/bin/env python3
"""Render every score in scores/ with the vendored gdmusic, then write the static site into site/.

    PYTHONPATH=tools python3 tools/build.py            # needs numpy, Pillow, soundfile
    PYTHONPATH=tools python3 tools/build.py --force    # ignore the render cache

Inputs : scores/<mode>/<id>.json   (gdmusic scores; the source of truth for the library)
Outputs: site/audio/<id>.ogg, site/spec/<id>.png, site/scores/<id>.json, site/tracks.json, site/figures.json, site/*.html, sitemap, robots, og.png
Everything shown on the site is computed here from the scores and the rendered audio; tools/check_site.py re-derives it.
"""
from __future__ import annotations

import hashlib
import html
import json
import shutil
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
SR = 44100
DOMAIN = "https://minecraft-music.shadw.app"
TITLE = "Minecraft Music"

# One entry per mode. `ramp` colours the spectrogram strip (paper, spot, ink); the page theme itself lives in style.css (body.m-<mode>).
GAMES = {
    "khemet": dict(name="Khemet", repo="minecraft-khemet", modid="khemet", line="Egypt in Minecraft", ramp=((233, 216, 166), (42, 157, 143), (11, 42, 58)),
                   blurb="Papyrus, lapis and gold: the desert by day and star, the shrines, the Duat below the sand, two pharaohs."),
    "olympia": dict(name="Olympia", repo="minecraft-olympia", modid="olympia", line="Greece in Minecraft", ramp=((239, 236, 228), (192, 83, 42), (14, 42, 74)),
                    blurb="Marble, terracotta and Aegean blue: the agora, the olive groves, the temples, the Labyrinth and the Minotaur, Olympus."),
    "asgard": dict(name="Asgard", repo="minecraft-asgard", modid="asgard", line="The Norse world in Minecraft", ramp=((222, 227, 228), (179, 38, 30), (43, 10, 8)),
                   blurb="Iron, ice and rune red: the fjord, the ravens, Yggdrasil, the barrows, Fenrir and the frost giant."),
}
ORDER = ["khemet_nile_dawn", "khemet_night_of_nut", "khemet_offering", "khemet_duat", "khemet_forgotten_pharaoh", "khemet_sun_pharaoh",
         "olympia_agora_morning", "olympia_olive_dusk", "olympia_temple_of_zeus", "olympia_labyrinth", "olympia_minotaur", "olympia_olympus",
         "asgard_fjord_light", "asgard_huginn_muninn", "asgard_world_tree", "asgard_barrow", "asgard_gleipnir_breaks", "asgard_frost_hall"]
# The cue each track is written for, and the trigger it is meant for. Nothing is wired into a mod yet: these are intentions, checked
# only against the mods' own content (boss bars exist for the four bosses named; the frost giant and the Draugr Lord have none).
CUES = {
    "khemet_nile_dawn": ("Day", "Desert and river, by day"),
    "khemet_night_of_nut": ("Night", "Desert, at night"),
    "khemet_offering": ("Shrine", "Near a god's shrine or offering altar"),
    "khemet_duat": ("Underground", "Inside pyramids and tombs, below the sand"),
    "khemet_forgotten_pharaoh": ("Boss", "While the Forgotten Pharaoh's boss bar is up"),
    "khemet_sun_pharaoh": ("Boss", "While the Sun Pharaoh's boss bar is up"),
    "olympia_agora_morning": ("Day", "Olive groves and Greek ruins, by day"),
    "olympia_olive_dusk": ("Night", "Evening and night among the olive groves"),
    "olympia_temple_of_zeus": ("Shrine", "In or near a temple of an Olympian"),
    "olympia_labyrinth": ("Underground", "Inside the Labyrinth"),
    "olympia_minotaur": ("Boss", "While the Minotaur's boss bar is up"),
    "olympia_olympus": ("High favor", "When a god has named you Champion of Olympus (favor stage 5)"),
    "asgard_fjord_light": ("Day", "Cold hills and shores, by day"),
    "asgard_huginn_muninn": ("Night", "Night, with ravens near"),
    "asgard_world_tree": ("Shrine", "At Yggdrasil, the rune circle and the god shrines"),
    "asgard_barrow": ("Underground", "In barrows and below ground"),
    "asgard_gleipnir_breaks": ("Boss", "While Fenrir's boss bar is up"),
    "asgard_frost_hall": ("Boss", "When a Jotunn or the Draugr Lord is near (neither has a boss bar yet)"),
}
E = html.escape


def sha(*parts) -> str:
    h = hashlib.sha256()
    for p in parts:
        h.update(p if isinstance(p, bytes) else str(p).encode())
    return h.hexdigest()[:16]


def engine_hash() -> str:
    h = hashlib.sha256()
    for f in sorted((ROOT / "tools" / "gdmusic").glob("*.py")):
        h.update(f.read_bytes())
    return h.hexdigest()[:16]


# ---------------------------------------------------------------- rendering
def spectrogram_strip(audio: np.ndarray, game: str, path: Path, cols=600, bins=44):
    """A print-like strip: log-frequency bins by time columns, paper to spot colour to ink. Writes a PNG."""
    x = audio.mean(axis=0) if audio.ndim == 2 else audio
    n = 2048
    hop = max(1, (len(x) - n) // cols)
    win = np.hanning(n)
    frames = np.stack([x[i * hop:i * hop + n] * win for i in range(cols) if i * hop + n <= len(x)])
    mag = np.abs(np.fft.rfft(frames, axis=1))
    freqs = np.fft.rfftfreq(n, 1 / SR)
    edges = np.geomspace(70, 9000, bins + 1)
    rows = np.zeros((bins, mag.shape[0]))
    for b in range(bins):
        sel = (freqs >= edges[b]) & (freqs < edges[b + 1])
        if sel.any():
            rows[b] = mag[:, sel].mean(axis=1)
    db = 20 * np.log10(rows + 1e-9)
    hi = np.percentile(db, 99.5)
    v = np.clip((db - (hi - 42)) / 42, 0, 1) ** 0.8
    v = v[::-1]  # low frequencies at the bottom
    r0, r1, r2 = (np.array(c, float) for c in GAMES[game]["ramp"])
    t = v[..., None]
    rgb = np.where(t < .55, r0 + (r1 - r0) * (t / .55), r1 + (r2 - r1) * ((t - .55) / .45))
    img = Image.fromarray(rgb.astype("uint8"), "RGB").resize((cols * 2, bins * 2), Image.NEAREST)
    img.save(path, optimize=True)


def render_all(force: bool):
    from gdmusic import analysis, summary
    from gdmusic.engine import render_score
    cache_p = SITE / "tracks.json"
    old = {t["id"]: t for t in json.loads(cache_p.read_text(encoding="utf-8"))} if cache_p.exists() and not force else {}
    eh = engine_hash()
    tracks = []
    files = {p.stem: (g.name, p) for g in sorted((ROOT / "scores").iterdir()) if g.is_dir() for p in g.glob("*.json")}
    for sid in ORDER:
        if sid not in files:
            raise SystemExit(f"score missing: {sid}")
        if sid not in CUES:
            raise SystemExit(f"cue missing: {sid}")
        if files[sid][0] not in GAMES or not sid.startswith(files[sid][0] + "_"):
            raise SystemExit(f"{sid}: id must start with its mode folder ({files[sid][0]}_)")
    extra = sorted(set(files) - set(ORDER))
    if extra:
        raise SystemExit(f"scores not in ORDER (add them to tools/build.py): {extra}")
    for sid in ORDER:
        game, p = files[sid]
        raw = p.read_bytes()
        key = sha(raw, eh, SR)
        ogg, png = SITE / "audio" / f"{sid}.ogg", SITE / "spec" / f"{sid}.png"
        score = json.loads(raw)
        if sid in old and old[sid].get("key") == key and ogg.exists() and png.exists():
            t = old[sid]
        else:
            print("render", sid, flush=True)
            audio, info = render_score(score, SR)
            rep = analysis.measure(audio, SR)
            x = np.clip(audio.T, -1, 1).astype("float32")
            with sf.SoundFile(str(ogg), "w", SR, 2, format="OGG", subtype="VORBIS") as f:  # chunked: one big write overflows libvorbis' stack on Windows
                for i in range(0, len(x), 8192):
                    f.write(x[i:i + 8192])
            dec, dsr = sf.read(ogg, dtype="float32")
            m = analysis.measure(dec.T, dsr)
            spectrogram_strip(audio, game, png)
            md = summary.summarize(score, info)
            t = dict(
                id=sid, key=key, game=game, duration_s=round(rep["duration_s"], 1), peak_dbfs=rep["peak_dbfs"], lufs=rep["lufs"],
                seam_ratio=rep["seam_ratio"], quiet_seconds=rep["quiet_seconds"], ogg_bytes=ogg.stat().st_size,
                ogg_peak_dbfs=m["peak_dbfs"], ogg_seam_ratio=m["seam_ratio"], sections=info["sections"], bars=info["bars"], summary=md,
            )
        meta = score["meta"]
        t.update(
            title=meta["title"], role=meta.get("role", "Music"), blurb=meta.get("description", ""),
            tempo=score["tempo"], meter=score["meter"], tonic=score["key"], mode=score["mode"],
            instruments=sorted({v["inst"] for v in score["layers"].values() if v.get("inst")} | ({"percussion"} if any(v["role"] == "perc" for v in score["layers"].values()) else set())),
            cue=CUES[sid][0], trigger=CUES[sid][1], n_layers=len(score["layers"]),
        )
        shutil.copyfile(p, SITE / "scores" / f"{sid}.json")
        tracks.append(t)
    return tracks


# ---------------------------------------------------------------- emblems (cut-paper SVG, one per mode)
def emblem(game: str, size=120) -> str:
    """Each mode's own piece of collage: papers cut and glued at a slight angle. Decorative (aria-hidden)."""
    if game == "khemet":
        body = ('<circle cx="62" cy="40" r="26" fill="var(--spot2)" transform="rotate(-3 62 40)"/>'
                '<polygon points="8,108 60,36 112,108" fill="var(--ink)" transform="rotate(2 60 70)"/>'
                '<polygon points="26,108 60,60 94,108" fill="var(--spot)" transform="rotate(-2 60 84)"/>'
                '<polygon points="44,108 60,84 76,108" fill="var(--paper)"/>'
                '<rect x="4" y="106" width="112" height="8" fill="var(--ink)"/>')
    elif game == "olympia":
        cols = "".join(f'<rect x="{x}" y="46" width="14" height="56" fill="var(--paper)" stroke="var(--ink)" stroke-width="3"/>'
                       f'<path d="M{x + 4.5} 50v48M{x + 9.5} 50v48" stroke="var(--ink)" stroke-width="1.5"/>' for x in (18, 53, 88))
        body = ('<polygon points="6,44 60,8 114,44" fill="var(--spot)" stroke="var(--ink)" stroke-width="4" transform="rotate(-1.5 60 30)"/>'
                '<rect x="10" y="40" width="100" height="8" fill="var(--ink)"/>' + cols +
                '<rect x="6" y="102" width="108" height="10" fill="var(--ink)"/><circle cx="60" cy="30" r="7" fill="var(--paper)"/>')
    else:
        body = ('<rect x="6" y="6" width="108" height="108" fill="var(--ink)" transform="rotate(2 60 60)"/>'
                '<path d="M60 22v76M60 46l-22-24M60 46l22-24" stroke="var(--paper)" stroke-width="9" fill="none" stroke-linecap="square"/>'
                '<path d="M30 104l30-26 30 26" stroke="var(--spot)" stroke-width="9" fill="none" stroke-linecap="square"/>')
    return f'<svg class="emblem emblem-{game}" viewBox="0 0 120 120" width="{size}" height="{size}" aria-hidden="true" focusable="false">{body}</svg>'


# ---------------------------------------------------------------- pages
def mmss(s: float) -> str:
    s = int(round(s))
    return f"{s // 60}:{s % 60:02d}"


def nav(cur):
    items = [("index", "Wall"), ("khemet", "Khemet"), ("olympia", "Olympia"), ("asgard", "Asgard"), ("mod", "In a mod"), ("scores", "Scores"), ("about", "About")]
    a = "".join(f'<a href="{s}.html"{" aria-current=page" if s == cur else ""} class="n-{s}">{n}</a>' for s, n in items)
    return f'<nav aria-label="Main">{a}</nav>'


THEME = {"khemet": "#e9d8a6", "olympia": "#efece4", "asgard": "#dee3e4"}


def page(slug, title, desc, body, cur, mode=None, jsonld=""):
    url = f"{DOMAIN}/" if slug == "index" else f"{DOMAIN}/{slug}"
    theme = THEME.get(mode, "#ece3cf")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<meta name="theme-color" content="{theme}">
<meta property="og:type" content="website">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{DOMAIN}/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="style.css">
{jsonld}</head>
<body class="m-{mode or 'all'}">
<a class="skip" href="#main">Skip to content</a>
<header class="top">
  <a class="brand" href="index.html" aria-label="{TITLE}, home"><img src="favicon.svg" width="28" height="28" alt=""><span>MINECRAFT<b>MUSIC</b></span></a>
  {nav(cur)}
</header>
<main id="main">
{body}
</main>
<footer class="foot">
  <p>Scores by SolutionsAsService, rendered by <code>gdmusic</code> (deterministic: the same score is always the same audio). Not affiliated with Mojang or Microsoft. Minecraft is a trademark of its owner.</p>
  <p class="small">Every figure on this site is computed from the scores and the rendered audio. How a track <em>sounds</em>, and how it plays in the game, is unverified until a person has heard it there.</p>
</footer>
<script src="player.js" defer></script>
</body>
</html>
"""


def tape(t):
    return f"""<li class="tape tape-{t['game']}" data-id="{t['id']}" data-dur="{t['duration_s']}">
  <button class="pl" type="button" data-play="audio/{t['id']}.ogg" data-title="{E(t['title'])}" aria-label="Play {E(t['title'])}" aria-pressed="false"><span class="ico" aria-hidden="true"></span></button>
  <div class="lab"><a class="ti" href="t-{t['id']}.html">{E(t['title'])}</a><span class="me"><b class="cue">{E(t['cue'])}</b> · {mmss(t['duration_s'])} · {t['tempo']} bpm</span></div>
  <div class="strip" role="slider" tabindex="0" aria-label="Position in {E(t['title'])}" aria-valuemin="0" aria-valuemax="{int(t['duration_s'])}" aria-valuenow="0" style="background-image:url(spec/{t['id']}.png)"><i class="head"></i></div>
</li>"""


def tape_list(ts):
    return '<ul class="tapes">' + "".join(tape(t) for t in ts) + "</ul>"


def sounds_json(game: str, ts) -> str:
    """The sounds.json a mod needs for these tracks (same text tools/export_pack.py writes)."""
    from export_pack import sounds_for
    return json.dumps(sounds_for(GAMES[game]["modid"], [t["id"] for t in ts]), indent=2)


def build_pages(tracks, figs):
    by_game = {g: [t for t in tracks if t["game"] == g] for g in GAMES}
    total = sum(t["duration_s"] for t in tracks)
    pages = []

    # ---- home: the wall
    cols = "".join(
        f'<div class="col col-{g}">{emblem(g, 56)}<h2><a href="{g}.html">{GAMES[g]["name"]} <small>{len(ts)} tracks · {mmss(sum(t["duration_s"] for t in ts))}</small></a></h2>{tape_list(ts)}</div>'
        for g, ts in by_game.items())
    bosses = [t for t in tracks if t["cue"] == "Boss"]
    body = f"""
<section class="hero" aria-labelledby="h1">
  <h1 id="h1"><span class="w1">MINECRAFT</span><span class="w2">MUSIC</span></h1>
  <p class="lede"><strong>{len(tracks)} tracks</strong>, {mmss(total)} of loops, for the Khemet, Olympia and Asgard mods: day, night, shrine, underground and boss for each. Press a tape to play it; click the strip to jump.</p>
  <p class="loopctl"><button type="button" id="mode-btn" aria-pressed="true">Loop: this track</button> <span class="small">or let it run on to the next tape in the column</span></p>
</section>
<section class="wall" aria-label="All tracks">{cols}</section>
<section class="cols3">
  <article><h2>Six cues each</h2><p>Day, night, shrine, underground and the bosses: {len(bosses)} boss themes, one for each fight that has a boss bar, and a high-favor piece for Olympus. Each track says where it is meant to play.</p></article>
  <article><h2>Scores are JSON</h2><p>Key, mode, tempo, a melody in scale degrees and a list of layers. Read one, change a number, render again. <a href="scores.html">The format →</a></p></article>
  <article><h2>Drop-in for a mod</h2><p><code>tools/export_pack.py</code> writes the OGG files and a <code>sounds.json</code> for a mod's namespace. <a href="mod.html">How →</a></p></article>
</section>"""
    pages.append(("index", f"{TITLE} · scores and loops for the Khemet, Olympia and Asgard mods", f"{len(tracks)} Minecraft mod tracks written as JSON scores and rendered by code: Egyptian, Greek and Norse music you can play, read and reuse.", body, "index", None))

    # ---- mode pages
    for g, ts in by_game.items():
        gi = GAMES[g]
        rows = ""
        for t in ts:
            rows += f"""<article class="card">{tape(t).replace('<li', '<div', 1).replace('</li>', '</div>')}
<p>{E(t['blurb'])}</p><p class="small"><strong>{E(t['cue'])}</strong>: {E(t['trigger'])} · <a href="t-{t['id']}.html">notes and score →</a></p></article>"""
        body = f"""<section class="gamehead gamehead-{g}"><div class="gh-text"><p class="kicker">{E(gi['line'])}</p><h1>{gi['name']}</h1>
<p class="lede">{gi['blurb']} {len(ts)} tracks, {mmss(sum(t['duration_s'] for t in ts))} in all. The mod is <code>{gi['repo']}</code> (namespace <code>{gi['modid']}</code>).</p></div>{emblem(g, 150)}</section>
<section class="cards">{rows}</section>"""
        pages.append((g, f"{gi['name']} · {TITLE}", f"The {len(ts)} {gi['name']} tracks for Minecraft: day, night, shrine, underground and boss, with scores and loops.", body, g, g))

    # ---- track pages
    for t in tracks:
        g = t["game"]
        gi = GAMES[g]
        secs = "".join(
            f'<li style="flex:{s["end_s"] - s["start_s"]:.2f}" title="{E(s["name"])}: bars {s["start_bar"]}–{s["start_bar"] + s["bars"] - 1}, {mmss(s["start_s"])}–{mmss(s["end_s"])}"><span>{E(s["name"])}</span><em>{mmss(s["start_s"])}</em></li>'
            for s in t["sections"])
        form = "; ".join(f'{E(s["name"])} (bars {s["start_bar"]}–{s["start_bar"] + s["bars"] - 1}, {mmss(s["start_s"])})' for s in t["sections"])
        sj = sounds_json(g, [t])
        use = (f'<p>Written for: <strong>{E(t["cue"])}</strong>. {E(t["trigger"])}. Not wired into the mod yet.</p>'
               f'<p>Run <code>python3 tools/export_pack.py</code> and copy <code>export/{gi["modid"]}/assets/{gi["modid"]}/</code> into the mod. The entry for this track is:</p>'
               f'<pre><code>{E(sj)}</code></pre><p class="small">The sound event is <code>{gi["modid"]}:music.{t["id"]}</code>. Registering and playing it is on <a href="mod.html">In a mod</a>.</p>')
        meter = f'{t["meter"]}/4' if t["meter"] != 6 else "6/8"
        body = f"""<section class="trackhead trackhead-{g}"><div class="gh-text"><p class="kicker"><a href="{g}.html">{gi['name']}</a> · {E(t['role'])}</p><h1>{E(t['title'])}</h1>
<p class="lede">{E(t['blurb'])}</p></div>{emblem(g, 110)}</section>
<section class="stage"><ul class="tapes">{tape(t)}</ul><ol class="form" aria-label="Form of the piece">{secs}</ol></section>
<section class="facts">
 <dl><div><dt>Key</dt><dd>{E(t['tonic'])} {E(t['mode'].replace('_', ' '))}</dd></div><div><dt>Tempo</dt><dd>{t['tempo']} bpm</dd></div><div><dt>Meter</dt><dd>{meter}</dd></div>
 <div><dt>Loop</dt><dd>{mmss(t['duration_s'])} · {t['bars']} bars</dd></div><div><dt>Loudness</dt><dd>{t['lufs']} LUFS</dd></div><div><dt>Loop seam</dt><dd>{t['seam_ratio']} <small>(under 1.5 is clean)</small></dd></div></dl>
 <p><strong>Instruments:</strong> {E(', '.join(t['instruments']))}.</p><p><strong>Form:</strong> {form}.</p>
 <p class="dl"><a href="audio/{t['id']}.ogg" download>Download OGG ({t['ogg_bytes'] // 1024} KB)</a> · <a href="scores/{t['id']}.json" download>Download score (JSON)</a></p>
</section>
<section class="use"><h2>Use it</h2>{use}</section>"""
        pages.append((f"t-{t['id']}", f"{t['title']} · {gi['name']} · {TITLE}", f"{t['title']}: {t['blurb']}", body, g, g))

    # ---- in a mod
    ex_ts = [t for t in tracks if t["game"] == "khemet"][:2]
    body = f"""<section class="gamehead"><div class="gh-text"><p class="kicker">Fabric 1.21.4</p><h1>In a mod</h1><p class="lede">The tracks are plain OGG Vorbis files. A mod needs them under its own namespace, a <code>sounds.json</code> that names them, and a sound event the code can play.</p></div></section>
<section class="prose">
<h2>1. Export</h2>
<pre><code>pip install numpy pillow soundfile
PYTHONPATH=tools python3 tools/build.py
python3 tools/export_pack.py            # writes export/&lt;modid&gt;/assets/&lt;modid&gt;/...</code></pre>
<p>One folder per mod: <code>export/khemet</code>, <code>export/olympia</code>, <code>export/asgard</code>. Copy the <code>assets</code> folder into the mod's <code>src/main/resources</code>. The OGG files go to <code>assets/&lt;modid&gt;/sounds/music/</code> and every one is declared with <code>"stream": true</code>, which is how Minecraft wants long music.</p>
<h2>2. The sounds.json it writes (Khemet, two of its six)</h2>
<pre><code>{E(sounds_json("khemet", ex_ts))}</code></pre>
<h2>3. Register the events and start a track (a sketch)</h2>
<p>This is the shape of it with the official Mojang mappings the three mods use. It has <strong>not been compiled</strong> against 1.21.4 here; treat it as a starting point and let the compiler correct the names.</p>
<pre><code>// register once, in the mod initializer
public static final SoundEvent FORGOTTEN_PHARAOH = register("music.khemet_forgotten_pharaoh");
static SoundEvent register(String path) {{
    ResourceLocation id = ResourceLocation.fromNamespaceAndPath("khemet", path);
    return Registry.register(BuiltInRegistries.SOUND_EVENT, id, SoundEvent.createVariableRangeEvent(id));
}}

// on the client, when the boss bar appears
Minecraft.getInstance().getMusicManager().startPlaying(
    new Music(Holder.direct(FORGOTTEN_PHARAOH), 0, 0, true));</code></pre>
<p>The Minotaur, Fenrir and both pharaohs have a boss bar, which is the natural trigger. Day, night, shrine and underground tracks need a small client tick that looks at time, biome and nearby structure or altar blocks; the intended trigger for each track is on its page.</p>
<h2>What is checked, and what is not</h2>
<ul><li><strong>Checked</strong> (<code>tools/check_site.py</code>): every exported file exists, is an Ogg, and is named in <code>sounds.json</code>; every <code>sounds.json</code> name resolves to a file.</li>
<li><strong>Not checked</strong>: that Minecraft loads these files and plays them, that the Java above compiles, and that the loop sounds right as one-shot background music.</li></ul>
</section>"""
    pages.append(("mod", f"In a mod · {TITLE}", "How to drop the Minecraft Music tracks into a Fabric mod: export, sounds.json, sound events.", body, "mod", None))

    # ---- scores
    ex = json.dumps(json.loads((ROOT / "scores" / "olympia" / "olympia_labyrinth.json").read_text(encoding="utf-8")), indent=1)
    body = f"""<section class="gamehead"><div class="gh-text"><p class="kicker">The format</p><h1>Scores</h1><p class="lede">A score is one JSON file. The same score always renders the same audio, so the file is the music.</p></div></section>
<section class="prose">
<h2>What is in one</h2>
<ul><li><code>tempo</code>, <code>meter</code> (beats per bar: 3, 4, 5 or 6 here), <code>key</code>, <code>mode</code> (major, dorian, phrygian, lydian, mixolydian, aeolian, harmonic_minor ...), a <code>seed</code> for the small human wobbles.</li>
<li><code>layers</code>: each is a role (<code>lead</code>, <code>double</code>, <code>pad</code>, <code>bass</code>, <code>arp</code>, <code>comp</code>, <code>perc</code>, <code>sparkle</code>) and an instrument (<code>bowed</code>, <code>wflute</code>, <code>harp</code>, <code>kalimba</code>, <code>glass</code> ...).</li>
<li><code>phrases</code>: a melody in scale degrees, <code>5,:1 1:1.5</code> meaning degree 5 an octave down for one beat, then degree 1 for a beat and a half. Every bar must add up to the meter.</li>
<li><code>progs</code> and <code>sections</code>: chords per bar and which layers play how loudly in each part. A section can change <code>mode</code> (The Sun Pharaoh turns from D harmonic minor to D major). The last section is a quiet chord pair that leads back into the first, so the loop closes.</li></ul>
<h2>Render</h2>
<pre><code>pip install numpy pillow soundfile
PYTHONPATH=tools python3 tools/build.py</code></pre>
<h2>A whole score: {E(next(t['title'] for t in tracks if t['id'] == 'olympia_labyrinth'))}</h2>
<p>In 5/4, so every phrase has five beats a bar.</p>
<pre><code>{E(ex)}</code></pre>
<p class="small">The renderer is <code>gdmusic</code>, vendored in <code>tools/gdmusic</code> from the gdada repository.</p>
</section>"""
    pages.append(("scores", f"Scores · {TITLE}", "How a Minecraft Music score is written: key, mode, layers, phrases, sections.", body, "scores", None))

    # ---- about
    meas = "".join(f'<tr><th scope="row">{E(a)}</th><td>{E(str(b))}</td><td>{E(c)}</td></tr>' for a, b, c in figs)
    body = f"""<section class="gamehead"><div class="gh-text"><p class="kicker">About</p><h1>What this is, and how sure</h1>
<p class="lede">A library of music for three Minecraft mods, <code>minecraft-khemet</code>, <code>minecraft-olympia</code> and <code>minecraft-asgard</code>, with a player and the scores behind every track. It is the Minecraft sibling of the Terraria Music library.</p></div></section>
<section class="prose">
<h2>Measured</h2>
<p>These come from the rendered audio, computed by <code>tools/build.py</code> and re-derived by <code>tools/check_site.py</code>.</p>
<table><thead><tr><th>Figure</th><th>Value</th><th>How</th></tr></thead><tbody>{meas}</tbody></table>
<h2>Not verified</h2>
<ul><li><strong>How it sounds.</strong> Nobody has listened to these as music critics; the loudness and seam numbers show they are clean loops, not that they are good.</li>
<li><strong>In the game.</strong> No track is wired into a mod yet, and nothing here has been run in a Minecraft client or server. The cue on each track is an intention.</li>
<li><strong>Taste.</strong> The tracks come from small rule-based instruments (flute, harp, bowed strings, music box). They are not recordings, and the Egyptian, Greek and Norse flavour is in the modes and instruments, not in historical instruments.</li></ul>
<h2>Credit</h2><p>Scores and code by SolutionsAsService. Built with <code>gdmusic</code>.</p>
</section>"""
    pages.append(("about", f"About · {TITLE}", "What Minecraft Music measures, what it does not, and who made it.", body, "about", None))
    return pages


def compute_figures(tracks):
    total = sum(t["duration_s"] for t in tracks)
    return [
        ("Tracks", len(tracks), "count of scores in scores/*/"),
        ("Total length", mmss(total), "sum of the decoded loop lengths"),
        ("Boss themes", len([t for t in tracks if t["cue"] == "Boss"]), "tracks written for a boss fight"),
        ("Worst loop seam", max(t["seam_ratio"] for t in tracks), "largest step across the wrap divided by the largest step beside it; under 1.5 is clean"),
        ("Highest peak", max(t["ogg_peak_dbfs"] for t in tracks), "dBFS of the decoded OGG; below 0 means no clipping"),
        ("OGG size", f"{sum(t['ogg_bytes'] for t in tracks) // 1024} KB", "sum of site/audio/*.ogg"),
    ]


# ---------------------------------------------------------------- og image
def make_og(tracks):
    W, H = 1200, 630
    im = Image.new("RGB", (W, H), (236, 232, 220))
    d = ImageDraw.Draw(im)
    colw = 360
    for gi_, g in enumerate(GAMES):
        ts = [x for x in tracks if x["game"] == g]
        x0 = 40 + gi_ * (colw + 30)
        for i, t in enumerate(ts):
            sp = Image.open(SITE / "spec" / f"{t['id']}.png").resize((colw, 44), Image.NEAREST)
            im.paste(sp, (x0, 200 + i * 66))
    try:
        f1 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 108)
        f2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30)
    except OSError:
        f1 = f2 = ImageFont.load_default()
    d.text((40, 30), "MINECRAFT MUSIC", font=f1, fill=(20, 17, 13))
    for gi_, g in enumerate(GAMES):
        d.text((44 + gi_ * (colw + 30), 150), GAMES[g]["name"].upper(), font=f2, fill=GAMES[g]["ramp"][1])
    im.save(SITE / "og.png", optimize=True)


def main():
    force = "--force" in sys.argv
    for d in ("audio", "spec", "scores"):
        (SITE / d).mkdir(parents=True, exist_ok=True)
    tracks = render_all(force)
    figs = compute_figures(tracks)
    (SITE / "tracks.json").write_text(json.dumps(tracks, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    (SITE / "figures.json").write_text(json.dumps([{"label": a, "value": b, "how": c} for a, b, c in figs], indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    make_og(tracks)
    pages = build_pages(tracks, figs)
    for slug, title, desc, body, cur, mode in pages:
        (SITE / f"{slug}.html").write_text(page(slug, title, desc, body, cur, mode), encoding="utf-8", newline="\n")
    urls = [f"{DOMAIN}/" if s == "index" else f"{DOMAIN}/{s}" for s, *_ in pages]
    (SITE / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8", newline="\n")
    (SITE / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n", encoding="utf-8", newline="\n")
    print(f"built {len(pages)} pages, {len(tracks)} tracks")


if __name__ == "__main__":
    main()
