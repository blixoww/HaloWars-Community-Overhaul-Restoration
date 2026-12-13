"""Catalogue des conditions et effets de triggerscript utilisés par le jeu (PLAN J-01 / J-02).

Usage : python tools/trigger_catalog.py <_vanilla> <sortie.json> <sortie.md>
Parcourt tous les .triggerscript et scénarios (.scn) et relève, pour chaque (catégorie, type, version) :
DBID, paramètres (entrée ou sortie, nom, SigID, optionnel, types de variable observés), nombre d'usages et exemples de fichiers.
Ce catalogue sert de référence au générateur de triggerscripts : on n'écrit que des signatures réellement vues dans le jeu.
"""
from __future__ import annotations

import json
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path


def main() -> int:
    root, out_json, out_md = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    files = [p for p in root.rglob("*") if p.suffix.lower() in (".triggerscript", ".scn") and p.is_file()]
    cat: dict = {}
    for f in files:
        try:
            tree = ET.parse(f).getroot()
        except ET.ParseError:
            continue
        # Les .scn contiennent un ou plusieurs TriggerSystem ; on ignore les copies de l'éditeur (EditorData)
        systems = [tree] if tree.tag == "TriggerSystem" else list(tree.iter("TriggerSystem"))
        for ts in systems:
            vars_ = {v.get("ID"): v.get("Type") for v in ts.iter("TriggerVar")}
            triggers = ts.find("Triggers")
            if triggers is None:
                continue
            for el in triggers.iter():
                if el.tag not in ("Condition", "Effect") or not el.get("Type"):
                    continue
                key = f"{el.tag}:{el.get('Type')}:v{el.get('Version')}"
                e = cat.setdefault(key, {"category": el.tag, "type": el.get("Type"), "version": el.get("Version"),
                                         "dbid": el.get("DBID"), "count": 0, "files": set(), "params": {}})
                e["count"] += 1
                e["files"].add(f.name)
                for p in el:
                    if p.tag not in ("Input", "Output"):
                        continue
                    pk = p.get("SigID")
                    prm = e["params"].setdefault(pk, {"dir": p.tag, "name": p.get("Name"), "sigid": int(pk),
                                                      "optional": p.get("Optional") == "true", "vartypes": set()})
                    vt = vars_.get((p.text or "").strip())
                    if vt:
                        prm["vartypes"].add(vt)
    for e in cat.values():
        e["files"] = sorted(e["files"])[:5]
        e["params"] = sorted(({**p, "vartypes": sorted(p["vartypes"])} for p in e["params"].values()),
                             key=lambda p: p["sigid"])
    out_json.write_text(json.dumps(dict(sorted(cat.items())), indent=1, ensure_ascii=False), "utf-8")

    lines = ["# Catalogue des triggerscripts (généré par `tools/trigger_catalog.py`)", "",
             f"{sum(1 for e in cat.values() if e['category'] == 'Condition')} conditions et "
             f"{sum(1 for e in cat.values() if e['category'] == 'Effect')} effets distincts (type + version), "
             f"relevés dans {len(files)} fichiers. Données complètes : `docs/triggers-catalogue.json`.", ""]
    for kind in ("Condition", "Effect"):
        lines += [f"## {kind}s", "", "| Type | v | DBID | Usages | Paramètres (SigID : nom ← types) |", "|---|---|---|---|---|"]
        for e in sorted((e for e in cat.values() if e["category"] == kind), key=lambda e: (e["type"].lower(), e["version"])):
            ps = "<br>".join(f"{'→' if p['dir'] == 'Output' else '•'} {p['sigid']} : {p['name']}{' (opt.)' if p['optional'] else ''}"
                             f"{' ← ' + '/'.join(p['vartypes']) if p['vartypes'] else ''}" for p in e["params"])
            lines.append(f"| {e['type']} | {e['version']} | {e['dbid']} | {e['count']} | {ps} |")
        lines.append("")
    out_md.write_text("\n".join(lines), "utf-8")
    print(f"{len(cat)} signatures depuis {len(files)} fichiers -> {out_json.name}, {out_md.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
