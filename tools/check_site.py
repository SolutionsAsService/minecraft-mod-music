#!/usr/bin/env python3
"""Re-derive every figure on the site from the scores and the audio, and check the pages and the export. Exit 1 on any failure.

    PYTHONPATH=tools python3 tools/check_site.py
"""
import json
import re
import sys
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
DOMAIN = "https://minecraft-mod-music.shadw.app/"
fails = []


def check(ok, msg):
    if not ok:
        fails.append(msg)
        print("FAIL", msg)


tracks = json.loads((SITE / "tracks.json").read_text(encoding="utf-8"))
figs = {f["label"]: f["value"] for f in json.loads((SITE / "figures.json").read_text(encoding="utf-8"))}
scores = {p.stem: p for p in (ROOT / "scores").glob("*/*.json")}
check(set(scores) == {t["id"] for t in tracks}, "tracks.json and scores/ list different tracks")

total, worst_seam, peak, size = 0.0, 0.0, -99.0, 0
for t in tracks:
    sid = t["id"]
    ogg = SITE / "audio" / f"{sid}.ogg"
    check(ogg.exists() and (SITE / "spec" / f"{sid}.png").exists() and (SITE / f"t-{sid}" / "index.html").exists(), f"{sid}: audio, strip or page missing")
    check((SITE / "scores" / f"{sid}.json").read_bytes() == scores[sid].read_bytes(), f"{sid}: site/scores copy differs from scores/")
    check(scores[sid].parent.name == t["game"] and sid.startswith(t["game"] + "_"), f"{sid}: id and mode folder disagree")
    check((SITE / "spec" / f"{sid}.png").read_bytes()[:8] == bytes.fromhex("89504e470d0a1a0a"), f"{sid}: strip is not a PNG")
    check(ogg.read_bytes()[:4] == b"OggS", f"{sid}: not an Ogg file")
    x, sr = sf.read(ogg, dtype="float32")
    dur = len(x) / sr
    pk = 20 * np.log10(np.abs(x).max() + 1e-12)
    check(x.ndim == 2 and x.shape[1] == 2, f"{sid}: not stereo")
    check(abs(dur - t["duration_s"]) < 0.15, f"{sid}: duration {dur:.2f} vs {t['duration_s']}")
    check(pk < -1.0, f"{sid}: decoded peak {pk:.2f} dBFS is not below -1")
    check(t["seam_ratio"] < 1.5, f"{sid}: loop seam {t['seam_ratio']} is not under 1.5")
    check(60 <= dur <= 240, f"{sid}: length {dur:.0f}s outside 1 to 4 minutes")
    total += t["duration_s"]
    worst_seam = max(worst_seam, t["seam_ratio"])
    peak = max(peak, t["ogg_peak_dbfs"])
    size += ogg.stat().st_size

m, s = divmod(int(round(total)), 60)
check(figs["Tracks"] == len(scores), "figure Tracks")
check(figs["Total length"] == f"{m}:{s:02d}", f"figure Total length {figs['Total length']} vs {m}:{s:02d}")
check(figs["Boss themes"] == len([t for t in tracks if t["cue"] == "Boss"]), "figure Boss themes")
check(figs["Worst loop seam"] == worst_seam, "figure Worst loop seam")
check(figs["Highest peak"] == peak, "figure Highest peak")
check(figs["OGG size"] == f"{size // 1024} KB", "figure OGG size")
for g in ("khemet", "olympia", "asgard"):
    check(len([t for t in tracks if t["game"] == g]) == 6, f"{g}: expected 6 tracks")

# the export: every file exists, every sounds.json name resolves, every ogg is named
import export_pack  # noqa: E402
with tempfile.TemporaryDirectory() as td:
    out = Path(td)
    written = export_pack.export(out)
    for modid, ids in written.items():
        base = out / modid / "assets" / modid
        sj = json.loads((base / "sounds.json").read_text(encoding="utf-8"))
        files = {p.stem for p in (base / "sounds" / "music").glob("*.ogg")}
        named = set()
        for ev, spec in sj.items():
            check(ev.startswith("music.") and spec["sounds"][0].get("stream") is True, f"{modid}: {ev} must be music.* and streamed")
            nm = spec["sounds"][0]["name"]
            check(nm.startswith(f"{modid}:music/") and nm.split("/", 1)[1] in files, f"{modid}: {ev} names a missing file {nm}")
            named.add(nm.split("/", 1)[1])
        check(named == files == set(ids), f"{modid}: sounds.json, files and tracks disagree")
        for f in files:
            check((base / "sounds" / "music" / f"{f}.ogg").read_bytes()[:4] == b"OggS", f"{modid}/{f}: exported file is not Ogg")

BOSS_BAR = {"khemet_forgotten_pharaoh": "ForgottenPharaoh", "khemet_sun_pharaoh": "SunPharaoh", "olympia_minotaur": "Minotaur", "asgard_gleipnir_breaks": "Fenrir"}
# the downloadable mod: the jar holds every track, its sounds.json resolves, and it is the build of this repo's mod/
import zipfile  # noqa: E402
jars = sorted((SITE / "downloads").glob("*.jar"))
check(len(jars) == 1, f"expected one jar in site/downloads, found {len(jars)}")
for j in jars:
    z = zipfile.ZipFile(j)
    names = set(z.namelist())
    meta = json.loads(z.read("fabric.mod.json"))
    check(meta["id"] == "modmusic" and meta["environment"] == "client", "jar: fabric.mod.json id/environment")
    sj = json.loads(z.read("assets/modmusic/sounds.json"))
    check(set(sj) == {"music." + t["id"] for t in tracks}, "jar: sounds.json does not list the 18 tracks")
    for ev, spec in sj.items():
        check(f"assets/modmusic/sounds/{spec['sounds'][0]['name'].split(':', 1)[1]}.ogg" in names, f"jar: {ev} names a missing file")
    for t in tracks:
        check(z.read(f"assets/modmusic/sounds/music/{t['id']}.ogg") == (SITE / "audio" / f"{t['id']}.ogg").read_bytes(), f"jar: {t['id']}.ogg differs from site/audio")
    for ns in ("khemet", "olympia", "asgard"):
        check(f"assets/modmusic/cues/{ns}.json" in names, f"jar: cues/{ns}.json missing")
    check(any(n.startswith("dev/shadw/modmusic/ModMusic") for n in names), "jar: engine classes missing")
# the cue files every wired mod carries must name only tracks that exist
for ns in ("khemet", "olympia", "asgard"):
    cj = json.loads(z.read(f"assets/modmusic/cues/{ns}.json"))
    ids = {t["id"] for t in tracks}
    used = set(cj.get("day", []) + cj.get("night", []) + cj.get("shrine", []) + cj.get("underground", []) + cj.get("high", []) + [b["track"] for b in cj.get("bosses", [])])
    check(used <= ids and used, f"cues/{ns}.json names unknown tracks {used - ids}")
# the mods beside this repo: boss tracks must name bosses that have a boss bar
for game, repo in (("khemet", "minecraft-khemet"), ("olympia", "minecraft-olympia"), ("asgard", "minecraft-asgard")):
    src = ROOT.parent / repo / "src" / "main" / "java"
    if not src.exists():
        print("note:", repo, "not beside this repo; boss bars not re-checked")
        continue
    bars = {p.stem for p in src.rglob("*.java") if "BossBar" in p.read_text(encoding="utf-8", errors="ignore")}
    for sid, cls in BOSS_BAR.items():
        if sid.startswith(game + "_"):
            check(cls in bars, f"{sid}: {cls} has no boss bar in {repo}")

# pages
pages = sorted([SITE / "index.html"] + [p for p in SITE.glob("*/index.html") if p.parent.name not in ("audio", "spec", "downloads", "_nuxt")])
PN = lambda p: p.parent.name if p.name == "index.html" and p.parent != SITE else p.name
check(len(pages) == 7 + len(tracks), f"expected {7 + len(tracks)} pages, found {len(pages)}")
for p in pages:
    h = p.read_text(encoding="utf-8")
    check('<link rel="icon" href="/favicon.svg" type="image/svg+xml">' in h, f"{PN(p)}: favicon link")
    check(re.search(r'<link rel="canonical" href="' + re.escape(DOMAIN), h) is not None, f"{PN(p)}: canonical")
    check(h.count("<h1") == 1, f"{PN(p)}: needs exactly one h1 (rendered by the Vue app)")
    check("__NUXT__" in h or "id=\"__nuxt\"" in h, f"{PN(p)}: not a Nuxt page")
    check("Terraria" not in h.replace("Terraria Music library", ""), f"{PN(p)}: mentions Terraria")
    for ref in re.findall(r'(?:href|src)="([^"#]+)', h):
        if ref.startswith(("http://", "https://", "mailto:")):
            check(ref.startswith((DOMAIN, "https://github.com/SolutionsAsService/")), f"{PN(p)}: external reference {ref}")
            continue
        r = ref.lstrip("/")
        ok = (SITE / r).is_file() or (SITE / r / "index.html").exists() or (r == "" and (SITE / "index.html").exists()) or (SITE / (r + ".html")).exists()
        check(ok, f"{PN(p)}: broken link {ref}")
css = "".join(f.read_text(encoding="utf-8") for f in (SITE / "_nuxt").rglob("*.css"))
check(css != "", "no built css in site/_nuxt (run npm run build)")
check("\r" not in css, "style.css has CRLF")
for g in ("khemet", "olympia", "asgard"):
    check(f".m-{g}" in css, f"style.css: no theme for {g}")
for f in ("vercel.json", "site/vercel.json"):
    v = json.loads((ROOT / f).read_text(encoding="utf-8"))
    check(v.get("framework") is None and v.get("cleanUrls") is True and v.get("fluid") is True, f"{f}: framework null, cleanUrls, fluid")
check(json.loads((ROOT / "vercel.json").read_text())["outputDirectory"] == "site" and json.loads((SITE / "vercel.json").read_text())["outputDirectory"] == ".", "outputDirectory")
print("site check:", "FAILED" if fails else "ok", f"({len(tracks)} tracks, {len(pages)} pages)")
sys.exit(1 if fails else 0)
