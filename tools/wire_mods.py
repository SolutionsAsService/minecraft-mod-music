#!/usr/bin/env python3
"""Wire the soundtrack into the three Minecraft mods (and stage the standalone mod's resources).

    PYTHONPATH=tools python3 tools/wire_mods.py [--mods-dir DIR]      # default: the folder that holds this repository

For each of minecraft-khemet / -olympia / -asgard beside this repository it writes
    src/main/java/dev/shadw/<ns>/ModMusic.java          the cue engine (mod-src/ModMusic.java with the package filled in)
    src/main/resources/assets/<ns>/music_cues.json      what plays where
    src/main/resources/assets/<ns>/sounds.json          the tracks as sound events music.<id>
    src/main/resources/assets/<ns>/sounds/music/*.ogg   the tracks
and patches the client entrypoint to call ModMusic.init and fabric.mod.json to mark the mod as having built-in music.
The standalone mod (mod/) gets the same engine, all three cue files and all 18 tracks under the namespace `modmusic`.
Idempotent: running it again rewrites the same files.
"""
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"

CUES = {
    "khemet": dict(
        home_biome_tags=["khemet:has_structure/ra_shrine", "khemet:has_structure/desert_ruin", "khemet:has_structure/obelisk_field"],
        bosses=[dict(entity="khemet:forgotten_pharaoh", track="khemet_forgotten_pharaoh", range=64), dict(entity="khemet:sun_pharaoh", track="khemet_sun_pharaoh", range=64)],
        shrine_block_suffixes=["_altar"], day=["khemet_nile_dawn"], night=["khemet_night_of_nut"], shrine=["khemet_offering"], underground=["khemet_duat"]),
    "olympia": dict(
        home_biome_tags=["olympia:has_structure/olive_grove", "olympia:has_structure/temple_of_zeus", "olympia:has_structure/hermes_shrine"],
        bosses=[dict(entity="olympia:minotaur", track="olympia_minotaur", range=64)],
        shrine_block_suffixes=["_altar"], day=["olympia_agora_morning"], night=["olympia_olive_dusk"], shrine=["olympia_temple_of_zeus"],
        underground=["olympia_labyrinth"], high=["olympia_olympus"], high_y=130, high_anywhere=True),
    "asgard": dict(
        home_biome_tags=["asgard:has_structure/yggdrasil", "asgard:has_structure/thors_shrine", "asgard:has_structure/rune_circle"],
        bosses=[dict(entity="asgard:fenrir", track="asgard_gleipnir_breaks", range=64), dict(entity="asgard:jotunn", track="asgard_frost_hall", range=48),
                dict(entity="asgard:draugr_lord", track="asgard_frost_hall", range=48)],
        shrine_block_suffixes=["_altar"], shrine_blocks=["asgard:yggdrasil_log", "asgard:yggdrasil_rune", "asgard:rune_stone"],
        day=["asgard_fjord_light"], night=["asgard_huginn_muninn"], shrine=["asgard_world_tree"], underground=["asgard_barrow"]),
}
MODS = {"khemet": "minecraft-khemet", "olympia": "minecraft-olympia", "asgard": "minecraft-asgard"}


def cue_json(ns):
    return json.dumps(dict(namespace=ns, **CUES[ns]), indent=2) + "\n"


def sounds_json(sound_ns, ids):
    return json.dumps({f"music.{i}": {"sounds": [{"name": f"{sound_ns}:music/{i}", "stream": True}]} for i in ids}, indent=2) + "\n"


def write(p: Path, text: str):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8", newline="\n")


def stage_tracks(res: Path, sound_ns, ids):
    d = res / "assets" / sound_ns / "sounds" / "music"
    d.mkdir(parents=True, exist_ok=True)
    for old in d.glob("*.ogg"):
        old.unlink()
    for i in ids:
        shutil.copyfile(SITE / "audio" / f"{i}.ogg", d / f"{i}.ogg")
    write(res / "assets" / sound_ns / "sounds.json", sounds_json(sound_ns, ids))


def wire_mod(repo: Path, ns: str, tracks):
    ids = [t["id"] for t in tracks if t["game"] == ns]
    res = repo / "src" / "main" / "resources"
    pkg = f"dev.shadw.{ns}"
    java = repo / "src" / "main" / "java" / "dev" / "shadw" / ns
    write(java / "ModMusic.java", (ROOT / "mod-src" / "ModMusic.java").read_text(encoding="utf-8").replace("__PKG__", pkg))
    write(res / "assets" / ns / "music_cues.json", cue_json(ns))
    stage_tracks(res, ns, ids)
    # client entrypoint
    cl = next(java.glob("*Client.java"))
    s = cl.read_text(encoding="utf-8")
    call = f'ModMusic.init("{ns}", net.minecraft.resources.ResourceLocation.fromNamespaceAndPath("{ns}", "music_cues.json"), "{ns}");'
    if call not in s:
        s, n = re.subn(r"(public void onInitializeClient\(\)\s*\{\n)", r"\1\t\t// soundtrack: Minecraft Music (cues in assets/%s/music_cues.json)\n\t\t%s\n" % (ns, call.replace("\\", "\\\\")), s, count=1)
        assert n == 1, f"{cl}: no onInitializeClient"
        cl.write_text(s, encoding="utf-8", newline="\n")
    # fabric.mod.json marks built-in music so the standalone mod stands aside
    fj = res / "fabric.mod.json"
    m = json.loads(fj.read_text(encoding="utf-8"))
    m.setdefault("custom", {})["minecraft-mod-music"] = True
    fj.write_text(json.dumps(m, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    return ids


def stage_standalone(tracks):
    res = ROOT / "mod" / "src" / "main" / "resources"
    pkg = "dev.shadw.modmusic"
    write(ROOT / "mod" / "src" / "main" / "java" / "dev" / "shadw" / "modmusic" / "ModMusic.java",
          (ROOT / "mod-src" / "ModMusic.java").read_text(encoding="utf-8").replace("__PKG__", pkg))
    for ns in MODS:
        write(res / "assets" / "modmusic" / "cues" / f"{ns}.json", cue_json(ns))
    stage_tracks(res, "modmusic", [t["id"] for t in tracks])


def main():
    mods_dir = Path(sys.argv[sys.argv.index("--mods-dir") + 1]) if "--mods-dir" in sys.argv else ROOT.parent
    tracks = json.loads((SITE / "tracks.json").read_text(encoding="utf-8"))
    for ns, repo in MODS.items():
        p = mods_dir / repo
        if not p.exists():
            print("skip", repo, "(not found in", mods_dir, ")")
            continue
        print("wired", repo, len(wire_mod(p, ns, tracks)), "tracks")
    stage_standalone(tracks)
    print("staged mod/ with", len(tracks), "tracks")


if __name__ == "__main__":
    main()
