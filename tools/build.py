"""Compilateur du mod (PLAN M-03).

Usage :
  python tools/build.py <édition | module...> --out build/<nom> [--vanilla _vanilla]
                        [--set module.reglage=valeur ...]

Part du jeu d'origine extrait (_vanilla, lecture seule), applique les modules dans l'ordre des
dépendances, et n'écrit dans la sortie QUE les fichiers ajoutés ou modifiés : le jeu charge ces
fichiers libres par-dessus ses archives .era (ModManifest.txt). XML écrits en UTF-8.
Un récapitulatif est écrit à côté de la sortie : build/<nom>.build.json.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from hwtools.modules import ANCIENNES, ModuleError, load_all, load_edition, resolve_order  # noqa: E402
BOM = b"\xef\xbb\xbf"
from hwtools.patch import PatchError, apply_operation, dump_xml, load_xml, parse_patch_file  # noqa: E402
from hwtools.source import DirSource  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
STRING_ID_MIN = 60000  # 0-59999 réservés par le jeu (index en tête des stringtables)
STRING_LANGS = ["cs", "de", "en", "es", "fr", "hu", "it", "ja", "ko", "mx", "pl", "ru", "zh"]


class BuildError(Exception):
    pass


def _key(rel: str) -> str:
    return rel.replace("\\", "/").lower()  # le jeu ignore la casse des chemins


def build(selection: list[str], out: Path, vanilla, overrides: dict, root: Path = ROOT,
          log=print, out_guard: Path | None = None) -> dict:
    """vanilla : dossier extrait (Path) ou source de hwtools.source (EraSource chez le joueur).
    out_guard : dossier sous lequel la sortie peut être écrasée (build/ par défaut)."""
    source = vanilla if hasattr(vanilla, "read") else DirSource(vanilla)
    available = load_all(root / "modules")
    module_ids = []
    for s in selection:
        if (root / "editions" / f"{ANCIENNES.get(s, s)}.json").exists():
            module_ids += [m for m in load_edition(root / "editions", s) if m not in module_ids]
        elif s not in module_ids:
            module_ids.append(s)
    order = resolve_order(module_ids, available)

    # Espace de travail : chemin normalisé -> (chemin d'origine, arbre XML ou octets)
    work: dict[str, tuple[str, object]] = {}
    origin: dict[str, str] = {}

    nouveaux: set[str] = set()  # fichiers créés depuis un autre (<Patch source=…>) : toujours écrits
    boms: set[str] = set()  # fichiers d'origine en UTF-8 avec BOM : sans lui, le jeu lit de l'ANSI (accents cassés)

    def get_tree(rel: str, depuis: str | None = None):
        k = _key(rel)
        if k in work:
            name, obj = work[k]
            if isinstance(obj, bytes):
                if obj.startswith(BOM):
                    boms.add(k)
                obj = load_xml(obj)
                work[k] = (name, obj)
            return obj
        if not source.exists(rel) and depuis and _key(depuis) in work:  # copie d'un fichier fourni par un module
            brut = work[_key(depuis)][1]
            if not isinstance(brut, bytes):
                brut = ET.tostring(brut.getroot(), "utf-8")
            nouveaux.add(k)
            if brut.startswith(BOM):
                boms.add(k)
            work[k] = (rel, load_xml(brut))
            return work[k][1]
        lu = rel if source.exists(rel) else depuis  # nouveau fichier : copie d'un fichier du jeu
        if not lu or not source.exists(lu):
            raise BuildError(f"fichier cible introuvable dans {source.name} : {rel}")
        raw = source.read(lu)
        if lu != rel:
            nouveaux.add(k)
        if raw.startswith(BOM):
            boms.add(k)
        tree = load_xml(raw)
        work[k] = (rel, tree)
        return tree

    report = {"modules": [], "fichiers": {}}
    for mod in order:
        settings = mod.settings(overrides.get(mod.id))
        touched = 0
        if mod.files_dir.is_dir():
            for f in sorted(p for p in mod.files_dir.rglob("*") if p.is_file()):
                rel = f.relative_to(mod.files_dir).as_posix()
                work[_key(rel)] = (rel, f.read_bytes())
                origin[_key(rel)] = mod.id
                touched += 1
        # copies.txt : fichiers du jeu recopiés tels quels (modèles de la campagne absents de l'escarmouche),
        # lus dans les archives du joueur : rien de Microsoft n'est distribué
        copies = mod.path / "copies.txt"
        if copies.is_file():
            for ligne in copies.read_text("utf-8").splitlines():
                rel = ligne.strip()
                if not rel or rel.startswith("#"):
                    continue
                if not source.exists(rel):
                    raise BuildError(f"{mod.id}/copies.txt : fichier introuvable dans {source.name} : {rel}")
                work[_key(rel)] = (rel, source.read(rel))
                origin[_key(rel)] = mod.id
                touched += 1
        if mod.id in ("remaster", "textures-hd", "bases-vivantes", "batiments"):

            def enregistrer_visuel(rel, tree):
                nonlocal touched
                work[_key(rel)] = (rel, tree)
                origin[_key(rel)] = mod.id
                touched += 1

            try:
                if mod.id == "batiments":
                    from hwtools import infirmerie, tourelles
                    tourelles.appliquer(source, enregistrer_visuel)
                    if settings["activer_soin"]:
                        infirmerie.appliquer(source, enregistrer_visuel)
                elif mod.id == "remaster":
                    from hwtools import remaster
                    remaster.appliquer(source, settings, source.particles(), get_tree, enregistrer_visuel)
                elif mod.id == "textures-hd":
                    from hwtools import hd
                    hd.appliquer(source, settings, enregistrer_visuel, log)
                else:
                    from hwtools import vie
                    vie.appliquer(source, settings, get_tree, enregistrer_visuel,
                                  lambda rel: _key(rel) in work)
            except (ValueError, ET.ParseError, OSError) as exc:
                raise BuildError(f"{mod.id} : {exc}") from exc
        for pf in mod.patches:
            try:
                for target, ops in parse_patch_file(pf.read_text("utf-8"), settings):
                    tree = get_tree(target, getattr(target, "source", None))
                    changed = 1 if _key(target) in nouveaux and _key(target) not in origin else 0
                    for op in ops:
                        try:
                            changed += apply_operation(tree.getroot(), op)
                        except PatchError as e:
                            raise BuildError(f"{mod.id}/{pf.name} → {target} : {e}") from e
                    if changed:  # un fichier seulement lu (réglages neutres) n'est pas écrit
                        origin.setdefault(_key(target), mod.id)
                    touched += changed
            except PatchError as e:
                raise BuildError(f"{mod.id}/{pf.name} : {e}") from e
        report["modules"].append({"id": mod.id, "version": mod.version, "reglages": settings})
        log(f"  {mod.id} {mod.version} : {touched} opérations ou fichiers")

    # Textes des modules (PLAN M-09) : modules/<id>/textes.json = {"60001": {"fr": "...", "en": "..."}}
    # Ajoutés à toutes les tables de langue ; une langue absente reçoit l'anglais, sinon le français.
    textes: dict[str, tuple[str, dict]] = {}
    for mod in order:
        f = mod.path / "textes.json"
        if not f.is_file():
            continue
        for sid, tr in json.loads(f.read_text("utf-8")).items():
            if not sid.isdigit() or int(sid) < STRING_ID_MIN:
                raise BuildError(f"{mod.id}/textes.json : identifiant {sid} hors de la plage du mod (≥ {STRING_ID_MIN})")
            if sid in textes:
                raise BuildError(f"{mod.id}/textes.json : identifiant {sid} déjà utilisé par {textes[sid][0]}")
            textes[sid] = (mod.id, tr)
    if textes:
        for lang in STRING_LANGS:
            rel = f"data/stringtable-{lang}.xml"
            if not source.exists(rel):
                continue
            table = get_tree(rel).getroot()
            parent = table.find("Language")
            parent = table if parent is None else parent
            for sid, (mid, tr) in sorted(textes.items(), key=lambda kv: int(kv[0])):
                el = ET.SubElement(parent, "String", {"_locID": sid, "category": "Mod", "subtitle": "false"})
                el.text = tr.get(lang) or tr.get("en") or tr.get("fr") or ""
            origin.setdefault(_key(rel), "textes")
        log(f"  textes : {len(textes)} chaînes ajoutées à {len(STRING_LANGS)} langues")

    # Écriture : on repart d'une sortie vide (uniquement sous build/, par sécurité)
    out = out.resolve()
    if out.exists():
        guard = (out_guard or root / "build").resolve()
        if guard not in out.parents:
            raise BuildError(f"{out} existe et n'est pas sous {guard} : refus de l'écraser")
        shutil.rmtree(out)
    out.mkdir(parents=True)
    for k, (rel, obj) in sorted(work.items()):
        if k not in origin:  # lu mais jamais modifié
            continue
        data = obj if isinstance(obj, bytes) else dump_xml(obj)
        if k in boms and not data.startswith(BOM):
            data = BOM + data
        dest = out / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        report["fichiers"][rel] = origin.get(k, "?")
    report["selection"] = selection
    report["date"] = time.strftime("%Y-%m-%d %H:%M:%S")
    out.with_suffix(".build.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), "utf-8")
    return report


def parse_overrides(items: list[str]) -> dict:
    res: dict[str, dict] = {}
    for it in items:
        if "=" not in it or "." not in it.split("=", 1)[0]:
            raise BuildError(f"--set attend module.reglage=valeur, reçu « {it} »")
        k, v = it.split("=", 1)
        mod, key = k.split(".", 1)
        res.setdefault(mod, {})[key] = v
    return res


def main() -> int:
    ap = argparse.ArgumentParser(description="Compile le mod à partir du jeu d'origine extrait.")
    ap.add_argument("selection", nargs="+", help="édition (editions/<id>.json) ou identifiants de modules")
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--vanilla", type=Path, default=ROOT / "_vanilla")
    ap.add_argument("--set", dest="sets", action="append", default=[], metavar="module.reglage=valeur")
    args = ap.parse_args()
    try:
        t = time.time()
        print(f"Build {' + '.join(args.selection)} -> {args.out}")
        rep = build(args.selection, args.out, args.vanilla, parse_overrides(args.sets))
        print(f"{len(rep['fichiers'])} fichiers écrits en {time.time() - t:.1f} s")
        for rel, mid in rep["fichiers"].items():
            print(f"  {rel}  ({mid})")
    except (BuildError, ModuleError) as e:
        print(f"ERREUR : {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
