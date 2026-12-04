#!/usr/bin/env python3
"""Write each mod's music as a drop-in assets folder: OGG files and a sounds.json for its namespace.

    python3 tools/export_pack.py [outdir]        # default: export/   (git-ignored; run build.py first)

    <outdir>/<modid>/assets/<modid>/sounds.json
    <outdir>/<modid>/assets/<modid>/sounds/music/<track id>.ogg

A track `khemet_duat` becomes the sound event `khemet:music.khemet_duat`, streamed (Minecraft's setting for long music).
"""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODS = ("khemet", "olympia", "asgard")


def sounds_for(modid: str, ids) -> dict:
    return {f"music.{i}": {"category": "music", "sounds": [{"name": f"{modid}:music/{i}", "stream": True}]} for i in ids}


def export(out: Path) -> dict:
    tracks = json.loads((ROOT / "site" / "tracks.json").read_text(encoding="utf-8"))
    written = {}
    for modid in MODS:
        ids = [t["id"] for t in tracks if t["game"] == modid]
        base = out / modid / "assets" / modid
        (base / "sounds" / "music").mkdir(parents=True, exist_ok=True)
        for i in ids:
            shutil.copyfile(ROOT / "site" / "audio" / f"{i}.ogg", base / "sounds" / "music" / f"{i}.ogg")
        (base / "sounds.json").write_text(json.dumps(sounds_for(modid, ids), indent=2) + "\n", encoding="utf-8", newline="\n")
        written[modid] = ids
    return written


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "export"
    for m, ids in export(out).items():
        print(f"{m}: {len(ids)} tracks -> {out / m / 'assets' / m}")
