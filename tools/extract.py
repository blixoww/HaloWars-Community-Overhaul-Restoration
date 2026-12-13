"""Extrait toutes les .era du jeu vers un arbre de fichiers (XMB convertis en XML).

Usage : python tools/extract.py <dossier du jeu> <dossier de sortie> [motif .era]
Produit <sortie>/_index.json : chemin -> archive d'origine, et la liste des collisions entre archives.
"""
from __future__ import annotations

import fnmatch
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from hwtools.era import EraArchive  # noqa: E402
from hwtools.xmb import xmb_to_xml  # noqa: E402


def era_order(p: Path) -> tuple:
    # root d'abord, les *_update en dernier (ils écrasent), le reste par nom
    n = p.stem.lower()
    return (0 if n == "root" else 2 if n.endswith("_update") else 1, n)


def main() -> int:
    game, out = Path(sys.argv[1]), Path(sys.argv[2])
    pattern = sys.argv[3] if len(sys.argv) > 3 else "*.era"
    out.mkdir(parents=True, exist_ok=True)
    index_path = out / "_index.json"
    index = json.loads(index_path.read_text("utf-8")) if index_path.exists() else {"files": {}, "collisions": {}}
    errors = []
    for era in sorted((p for p in game.glob("*.era") if fnmatch.fnmatch(p.name, pattern)), key=era_order):
        t = time.time()
        arc = EraArchive(era)
        for e in arc.files:
            rel = e.name.replace("\\", "/")
            data = arc.read(e)
            if rel.lower().endswith(".xmb"):
                rel = rel[:-4]
                try:
                    data = xmb_to_xml(data)
                except Exception as ex:  # conserve le binaire si la conversion échoue
                    errors.append(f"{era.name}:{e.name}: {ex}")
                    rel += ".xmb"
            prev = index["files"].get(rel)
            if prev and prev != era.name:
                index["collisions"].setdefault(rel, [prev]).append(era.name)
            index["files"][rel] = era.name
            target = out / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        print(f"{era.name}: {len(arc.files)} fichiers en {time.time() - t:.1f} s", flush=True)
    index["errors"] = errors
    index_path.write_text(json.dumps(index, indent=1, sort_keys=True), "utf-8")
    print(f"Total {len(index['files'])} fichiers, {len(index['collisions'])} collisions, {len(errors)} erreurs XMB")
    for err in errors[:20]:
        print("  ", err)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
