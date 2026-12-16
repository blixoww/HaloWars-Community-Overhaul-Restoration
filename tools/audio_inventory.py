"""S-01/S-02. Inventaire local en lecture seule, sans extraction ni décodage.

python tools/audio_inventory.py [--game DOSSIER_HW] [--mcc DOSSIER_MCC] [--search skyline]
"""
import argparse
import json
import struct
from collections import Counter
from pathlib import Path

from hwtools.install import _steam_roots, find_game

GAMES = ("halo2", "halo3", "halo3odst", "haloreach", "halo4")


def read_exact(stream, size):
    if size > 64 * 1024 * 1024:
        raise ValueError("table trop grande pour ce lecteur")
    data = stream.read(size)
    if len(data) != size:
        raise ValueError("table tronquée")
    return data


def wwise(stream, length):
    """Index AKPK v1 de Halo Wars DE. Les entrées localisées peuvent partager un identifiant."""
    magic, size, version, languages, banks, media, external = struct.unpack("<4s6I", read_exact(stream, 28))
    if magic != b"AKPK" or version != 1 or size != 20 + languages + banks + media + external:
        raise ValueError("en-tête AKPK non pris en charge")
    if size + 8 > length or external != 4:
        raise ValueError("taille invalide ou sources externes non gérées")
    read_exact(stream, languages)
    result = {}
    for key, length_table in (("banques", banks), ("medias", media)):
        count, = struct.unpack("<I", read_exact(stream, 4))
        if length_table != 4 + 20 * count:
            raise ValueError(f"{key} : taille de table incohérente")
        table = read_exact(stream, count * 20)
        ids = set()
        for ident, block, nb, offset, _lang in struct.iter_unpack("<5I", table):
            start = offset * block
            if not nb or start < size + 8 or start + nb > length:
                raise ValueError(f"{key} : entrée {ident} hors limites")
            ids.add(ident)
        result[key] = {"entrees": count, "ids_distincts": len(ids)}
    if read_exact(stream, 4) != bytes(4):
        raise ValueError("table externe non vide")
    return result


def fsb_names(stream, length):
    """Noms de la banque SFX FSB5 v1. Un nom ne garantit pas l'identité musicale."""
    magic, version, count, headers, names, data = struct.unpack("<4s5I", read_exact(stream, 24))
    if magic != b"FSB5" or version != 1 or 60 + headers + names + data > length or names < count * 4:
        raise ValueError("banque FSB5 incompatible ou tronquée")
    stream.seek(60 + headers)
    table = read_exact(stream, names)
    for offset, in struct.iter_unpack("<I", table[:count * 4]):
        end = table.find(b"\0", offset)
        if offset < count * 4 or end < 0:
            raise ValueError("nom FSB5 hors limites")
        yield table[offset:end].decode("utf8", errors="replace")


def inspect_mcc(folder, search):
    formats = Counter()
    result = {"formats": formats}
    for path in sorted(folder.rglob("*")):
        ext = path.suffix.lower()
        if ext not in (".fsb", ".pck") or not path.is_file():
            continue
        with path.open("rb") as stream:
            magic = stream.read(4)
            signature = magic.decode("ascii") if magic in (b"AKPK", b"FSB5", b"FSB4") else "autre"
            formats[f"{ext} ({signature})"] += 1
            if magic == b"FSB5" and path.name.lower() == "sfx.fsb":
                stream.seek(0)
                names = list(fsb_names(stream, path.stat().st_size))
                result[path.relative_to(folder).as_posix()] = {
                    "entrees": len(names),
                    "noms_correspondants": sorted({n for n in names if search.casefold() in n.casefold()})
                }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game", type=Path)
    parser.add_argument("--mcc", type=Path)
    parser.add_argument("--search", default="skyline")
    args = parser.parse_args()
    game = args.game or find_game()
    mcc = args.mcc or next((p for r in _steam_roots()
                            if (p := r / "steamapps/common/Halo The Master Chief Collection").is_dir()), None)
    report = {"recherche": args.search, "HaloWarsDE": None, "MCC": {}}
    try:
        if game:
            package = next((game / "sound").rglob("Sounds.pck"), None)
            if package:
                with package.open("rb") as stream:
                    report["HaloWarsDE"] = wwise(stream, package.stat().st_size)
        for key in GAMES:
            report["MCC"][key] = inspect_mcc(mcc / key, args.search) if mcc and (mcc / key).is_dir() else None
    except (OSError, ValueError) as err:
        parser.error(str(err))
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
