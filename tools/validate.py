"""Validateur de références croisées d'un build (PLAN M-04).

Usage : python tools/validate.py build/<nom> [--vanilla _vanilla] [--tout]

Les données vues par le jeu = fichiers du build par-dessus _vanilla. Vérifie :
  - commandes des objets : TrainSquad → escouade, BuildOther/Build/TrainUnit → objet, Research → technologie ;
  - objets enfants (ChildObjects) → objet ; unités des escouades → objet ;
  - effets des technologies : CommandData selon commandType, Target ProtoUnit/ProtoSquad/Tech,
    TransformProtoUnit / TransformProtoSquad (FromType/ToType) ;
  - leaders : StartingUnit (+ BuildOther), StartingSquad, Tech ;
  - DisplayNameID des objets, escouades et technologies → chaîne présente en anglais ET en français.
Le jeu d'origine contient déjà des références cassées : seules les erreurs **nouvelles** (absentes
de _vanilla seul) font échouer la validation (code de sortie 1). `--tout` les liste toutes.
"""
from __future__ import annotations

import argparse
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = ("objects", "squads", "techs", "leaders")


def _pick(rel: str, build: Path | None, vanilla: Path) -> Path | None:
    for base in ([build] if build else []) + [vanilla]:
        p = base / rel
        if p.exists():
            return p
    return None


def _load(rel, build, vanilla):
    p = _pick(rel, build, vanilla)
    return ET.parse(p).getroot() if p else None


def _names(root, tag):
    return {e.get("name").lower() for e in root.iter(tag) if e.get("name")} if root is not None else set()


def check(vanilla: Path, build: Path | None) -> set[str]:
    """Renvoie l'ensemble des problèmes (chaînes stables, comparables entre deux exécutions)."""
    d = {f: _load(f"data/{f}.xml", build, vanilla) for f in FILES}
    upd = {f: _load(f"data/{f}_update.xml", build, vanilla) for f in ("objects", "squads", "techs")}
    objects = _names(d["objects"], "Object") | _names(upd["objects"], "Object")
    squads = _names(d["squads"], "Squad") | _names(upd["squads"], "Squad")
    techs = _names(d["techs"], "Tech") | _names(upd["techs"], "Tech")
    strings = {}
    for lang in ("en", "fr"):
        st = _load(f"data/stringtable-{lang}.xml", build, vanilla)
        strings[lang] = {s.get("_locID") for s in st.iter("String")} if st is not None else set()

    issues: set[str] = set()

    def need(kind, name, where, pool):
        n = (name or "").strip().lower()
        if n and n not in pool:
            issues.add(f"{where} : {kind} inconnu(e) « {name.strip()} »")

    def need_string(el, where):
        sid = (el.findtext("DisplayNameID") or "").strip()
        if sid:
            for lang in ("en", "fr"):
                if sid not in strings[lang]:
                    issues.add(f"{where} : DisplayNameID {sid} absent de stringtable-{lang}")

    kinds = {"TrainSquad": ("escouade", squads), "BuildOther": ("objet", objects), "Build": ("objet", objects),
             "TrainUnit": ("objet", objects), "Research": ("technologie", techs)}
    for root in (d["objects"], upd["objects"]):
        if root is None:
            continue
        for o in root.iter("Object"):
            w = f"objet {o.get('name')}"
            for c in o.iter("Command"):
                if c.get("Type") in kinds and (c.text or "").strip():
                    need(*kinds[c.get("Type")][:1], c.text, w, kinds[c.get("Type")][1])
            for co in o.iter("ChildObjects"):
                for x in co:
                    need("objet", x.text, w + " (enfant)", objects)
            need_string(o, w)
    for root in (d["squads"], upd["squads"]):
        if root is None:
            continue
        for s in root.iter("Squad"):
            w = f"escouade {s.get('name')}"
            for u in s.iter("Unit"):
                need("objet", u.text, w, objects)
            need_string(s, w)
    target_pool = {"protounit": ("objet", objects), "protosquad": ("escouade", squads), "tech": ("technologie", techs)}
    for root in (d["techs"], upd["techs"]):
        if root is None:
            continue
        for t in root.iter("Tech"):
            w = f"technologie {t.get('name')}"
            for e in t.iter("Effect"):
                ct = e.get("commandType")
                if ct in kinds and e.get("CommandData"):
                    need(kinds[ct][0], e.get("CommandData"), w, kinds[ct][1])
                if e.get("type") in ("TransformProtoUnit", "TransformProtoSquad"):
                    kind, pool = ("objet", objects) if e.get("type") == "TransformProtoUnit" else ("escouade", squads)
                    for a in ("FromType", "ToType"):
                        need(kind, e.get(a), w, pool)
                for tg in e.iter("Target"):
                    tp = (tg.get("type") or "").lower()
                    if tp in target_pool:
                        need(target_pool[tp][0], tg.text, w, target_pool[tp][1])
            need_string(t, w)
    if d["leaders"] is not None:
        for l in d["leaders"].iter("Leader"):
            w = f"leader {l.get('Name')}"
            for su in l.iter("StartingUnit"):
                need("objet", su.text, w, objects)
                if su.get("BuildOther"):
                    need("objet", su.get("BuildOther"), w, objects)
            for sq in l.iter("StartingSquad"):
                need("escouade", sq.text, w, squads)
            for tc in l.findall("Tech"):
                need("technologie", tc.text, w, techs)
    return issues


def main() -> int:
    ap = argparse.ArgumentParser(description="Vérifie les références croisées d'un build.")
    ap.add_argument("build", type=Path)
    ap.add_argument("--vanilla", type=Path, default=ROOT / "_vanilla")
    ap.add_argument("--tout", action="store_true", help="lister aussi les erreurs déjà présentes dans le jeu d'origine")
    args = ap.parse_args()
    if not args.build.is_dir():
        print(f"ERREUR : {args.build} n'est pas un dossier", file=sys.stderr)
        return 1
    base = check(args.vanilla, None)
    merged = check(args.vanilla, args.build)
    new, fixed = sorted(merged - base), sorted(base - merged)
    print(f"Jeu d'origine : {len(base)} référence(s) déjà cassée(s) (ignorées)")
    if args.tout:
        for i in sorted(base):
            print("  [origine]", i)
    if fixed:
        print(f"Corrigées par le build : {len(fixed)}")
    if new:
        print(f"ÉCHEC : {len(new)} nouvelle(s) erreur(s) introduite(s) par le build")
        for i in new:
            print("  ", i)
        return 1
    print("OK : aucune nouvelle référence cassée")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
