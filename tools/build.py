#!/usr/bin/env python3
"""Render every score in scores/ with the vendored gdmusic, then write the site data into site/.

    PYTHONPATH=tools python3 tools/build.py            # needs numpy, Pillow, soundfile
    PYTHONPATH=tools python3 tools/build.py --force    # ignore the render cache

Inputs : scores/<mode>/<id>.json   (gdmusic scores; the source of truth for the library)
Outputs: site/audio/<id>.ogg, site/spec/<id>.png, site/scores/<id>.json, site/tracks.json, site/figures.json, site/meta.json, sitemap, robots, og.png
The pages themselves are a Vue 3 app in web/ (npm run build renders one static HTML file per route into site/).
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
DOMAIN = "https://minecraft-mod-music.shadw.app"
TITLE = "Minecraft Mod Music"
JAR = "minecraft-mod-music-1.0.0.jar"

# One entry per mode. `ramp` colours the spectrogram strip on the dark page: (background, accent, highlight); `a`/`b` are the page accents.
GAMES = {
    "khemet": dict(name="Khemet", repo="minecraft-khemet", modid="khemet", line="Egypt in Minecraft", ramp=((15, 26, 34), (58, 166, 185), (247, 226, 160)), a="#e8c872", b="#3aa6b9",
                   blurb="Sand, lapis and gold: the desert by day and by stars, the shrines, the Duat under the sand, two pharaohs."),
    "olympia": dict(name="Olympia", repo="minecraft-olympia", modid="olympia", line="Greece in Minecraft", ramp=((13, 21, 34), (226, 119, 74), (243, 239, 230)), a="#e2774a", b="#4aa3df",
                    blurb="Marble, terracotta and Aegean blue: the agora, the olive groves, the temples, the Labyrinth, Olympus."),
    "asgard": dict(name="Asgard", repo="minecraft-asgard", modid="asgard", line="The Norse world in Minecraft", ramp=((16, 20, 25), (224, 70, 60), (222, 240, 246)), a="#8fc4d6", b="#e0463c",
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
    rgb = np.where(t < .5, r0 + (r1 - r0) * (t / .5), r1 + (r2 - r1) * ((t - .5) / .5))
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
        if sid in old and old[sid].get("key") == key and ogg.exists():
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
        dec, _ = sf.read(ogg, dtype="float32")   # the strip is drawn from the decoded OGG, so it shows what is shipped
        spectrogram_strip(dec.T, game, png)
        shutil.copyfile(p, SITE / "scores" / f"{sid}.json")
        tracks.append(t)
    return tracks


# ---------------------------------------------------------------- banner art (generated SVG, one scene per mode)
def art(game: str, uid: str = "a") -> str:
    """A wide, quiet scene for each mode, built from gradients and flat shapes. Decorative (aria-hidden); cropped with `slice`."""
    u = f"{game}{uid}"
    stars = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" opacity="{o}"/>' for x, y, r, o in
                    [(90, 40, 1.4, .8), (210, 90, 1, .6), (330, 30, 1.2, .7), (470, 70, 1, .5), (610, 36, 1.5, .8), (760, 80, 1, .6), (930, 34, 1.3, .7), (1080, 76, 1.1, .6), (1150, 28, 1, .5), (150, 150, 1, .4), (540, 130, .9, .4)])
    if game == "khemet":
        body = f'''<defs><linearGradient id="sk{u}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a1822"/><stop offset=".55" stop-color="#17505c"/><stop offset=".86" stop-color="#d9a84e"/><stop offset="1" stop-color="#f3d78a"/></linearGradient>
<radialGradient id="su{u}"><stop offset="0" stop-color="#fff3c4"/><stop offset=".6" stop-color="#f6c65a"/><stop offset="1" stop-color="#e59a2e"/></radialGradient></defs>
<rect width="1200" height="420" fill="url(#sk{u})"/>{stars}
<circle cx="830" cy="292" r="128" fill="url(#su{u})"/>
<polygon points="190,350 330,196 470,350" fill="#0c1c25"/><polygon points="330,196 470,350 330,350" fill="#143240"/>
<polygon points="430,350 620,138 810,350" fill="#0b1a22"/><polygon points="620,138 810,350 620,350" fill="#14303c"/>
<polygon points="930,350 1030,236 1130,350" fill="#0c1c25"/><polygon points="1030,236 1130,350 1030,350" fill="#143240"/>
<path d="M0 350 C150 322 300 340 470 334 S780 318 980 338 S1130 330 1200 336 V420 H0Z" fill="#0a1419"/>
<path d="M0 384 C200 360 380 392 600 376 S960 360 1200 382 V420 H0Z" fill="#070e12"/>
<path d="M0 372 C200 358 420 376 640 366" stroke="#3aa6b9" stroke-width="3" fill="none" opacity=".55"/>'''
    elif game == "olympia":
        cols = "".join(f'<rect x="{x}" y="206" width="22" height="116" fill="#0b1426"/><rect x="{x + 17}" y="206" width="5" height="116" fill="#f3efe6" opacity=".16"/>' for x in range(660, 1040, 62))
        shimmer = "".join(f'<rect x="{x}" y="{y}" width="{w}" height="2" fill="#f7c9a0" opacity=".35"/>' for x, y, w in [(160, 346, 120), (300, 362, 80), (90, 378, 150), (420, 392, 60), (230, 400, 110)])
        body = f'''<defs><linearGradient id="sk{u}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a1428"/><stop offset=".5" stop-color="#2f4580"/><stop offset=".78" stop-color="#e2774a"/><stop offset="1" stop-color="#f4b27c"/></linearGradient>
<linearGradient id="se{u}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2b4d86"/><stop offset="1" stop-color="#0c1d3b"/></linearGradient></defs>
<rect width="1200" height="420" fill="url(#sk{u})"/>{stars}
<circle cx="420" cy="236" r="78" fill="#fbe0b8" opacity=".95"/>
<rect y="322" width="1200" height="98" fill="url(#se{u})"/>{shimmer}
<polygon points="640,206 850,128 1060,206" fill="#0b1426"/><polygon points="700,206 850,148 1000,206" fill="#14233f"/>
<rect x="640" y="196" width="420" height="12" fill="#0b1426"/>{cols}
<rect x="624" y="322" width="452" height="14" fill="#0b1426"/><rect x="610" y="336" width="480" height="14" fill="#0e1a32"/>'''
    else:
        body = f'''<defs><linearGradient id="sk{u}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#070c12"/><stop offset="1" stop-color="#1a3342"/></linearGradient>
<linearGradient id="au{u}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8fc4d6" stop-opacity="0"/><stop offset=".35" stop-color="#7fe0c4" stop-opacity=".7"/><stop offset=".7" stop-color="#8fc4d6" stop-opacity=".55"/><stop offset="1" stop-color="#e0463c" stop-opacity="0"/></linearGradient>
<filter id="bl{u}"><feGaussianBlur stdDeviation="16"/></filter></defs>
<rect width="1200" height="420" fill="url(#sk{u})"/>{stars}
<g filter="url(#bl{u})"><path d="M-40 120 C220 40 420 190 640 100 S1000 30 1240 110 L1240 170 C1000 90 800 190 600 160 S200 90 -40 190Z" fill="url(#au{u})"/></g>
<polygon points="0,330 150,190 250,270 380,150 520,300 640,230 760,330 0,330" fill="#0f1c26"/>
<polygon points="380,150 420,205 380,190 350,215" fill="#cfe4ee" opacity=".35"/><polygon points="150,190 180,230 150,222 130,240" fill="#cfe4ee" opacity=".3"/>
<polygon points="380,350 560,240 700,320 850,210 1010,330 1200,260 1200,420 380,420" fill="#0a141b"/>
<polygon points="850,210 880,250 850,242 828,262" fill="#cfe4ee" opacity=".3"/>
<path d="M0 372 C200 350 420 384 640 368 S1000 352 1200 372 V420 H0Z" fill="#060b0f"/>
<path d="M1010 372 C1022 300 1016 262 1000 210 L1040 210 C1030 260 1036 304 1048 372Z" fill="#05090c"/>
<ellipse cx="1020" cy="196" rx="120" ry="58" fill="#05090c"/><ellipse cx="950" cy="224" rx="70" ry="36" fill="#05090c"/><ellipse cx="1100" cy="226" rx="72" ry="34" fill="#05090c"/>
{"".join(f'<circle cx="{x}" cy="{y}" r="3" fill="#e0463c"/>' for x, y in [(990, 190), (1040, 178), (1080, 214), (940, 222), (1020, 230)])}'''
    return f'<svg class="art art-{game}" viewBox="0 0 1200 420" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">{body}</svg>'


def mmss(s: float) -> str:
    s = int(round(s))
    return f"{s // 60}:{s % 60:02d}"


def jar_info():
    p = SITE / "downloads" / JAR
    if not p.exists():
        return None
    return dict(name=JAR, size=p.stat().st_size, sha=hashlib.sha256(p.read_bytes()).hexdigest())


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
    im = Image.new("RGB", (W, H), (11, 13, 16))
    d = ImageDraw.Draw(im)
    colw = 360
    for gi_, g in enumerate(GAMES):
        ts = [x for x in tracks if x["game"] == g]
        x0 = 40 + gi_ * (colw + 30)
        for i, t in enumerate(ts):
            sp = Image.open(SITE / "spec" / f"{t['id']}.png").resize((colw, 44), Image.LANCZOS)
            im.paste(sp, (x0, 200 + i * 66))
        d.rectangle([x0, 168, x0 + colw, 172], fill=GAMES[g]["a"])
    try:
        f1 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 76)
        f2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
        f3 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 26)
    except OSError:
        f1 = f2 = f3 = ImageFont.load_default()
    d.text((40, 36), "Minecraft Mod Music", font=f1, fill=(236, 234, 228))
    for gi_, g in enumerate(GAMES):
        d.text((40 + gi_ * (colw + 30), 134), GAMES[g]["name"].upper(), font=f2, fill=GAMES[g]["a"])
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
    jar = jar_info()
    (SITE / "meta.json").write_text(json.dumps({"jar": jar}, indent=2) + "\n", encoding="utf-8", newline="\n")
    slugs = ["", "khemet", "olympia", "asgard", "mod", "scores", "about"] + [f"t-{t['id']}" for t in tracks]
    urls = [f"{DOMAIN}/{s}" for s in slugs]
    (SITE / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8", newline="\n")
    (SITE / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n", encoding="utf-8", newline="\n")
    print(f"built data for {len(slugs)} pages, {len(tracks)} tracks; run `npm run build` to render the pages")


if __name__ == "__main__":
    main()
