"""Inventaire du contenu jouable et inutilisé (PLAN F-05 / F-06).

Usage : python tools/inventory.py <_vanilla> <sortie.md>
Une escouade ou un bâtiment est « accessible en escarmouche » s'il est produit par une commande
(TrainSquad / BuildOther) d'un objet lui-même accessible, ou présent au départ d'un leader jouable.
Le reste est classé selon ses références dans les scénarios et les triggerscripts (campagne ou nulle part).
"""
from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

TOKEN = re.compile(r"[A-Za-z0-9_]+")


def load(p: Path) -> ET.Element:
    return ET.parse(p).getroot()


def reachable(root: Path) -> set:
    """Noms (minuscules) des objets, escouades et technologies accessibles en escarmouche."""
    return analyse(root)["reach"]


def analyse(root: Path) -> dict:
    data = root / "data"
    # Le moteur ignore la casse des noms (ex. game_base_Socket_01 / game_base_socket_01) : tout en minuscules
    squads = {s.get("name").lower(): s for s in load(data / "squads.xml").iter("Squad")}
    objects = {o.get("name").lower(): o for o in load(data / "objects.xml").iter("Object") if o.get("name")}
    techs = {t.get("name").lower(): t for t in load(data / "techs.xml").iter("Tech") if t.get("name")}
    leaders = [l for l in load(data / "leaders.xml").iter("Leader") if l.get("Name") not in (None, "Gaia")]
    known = squads.keys() | objects.keys() | techs.keys()

    def refs(el):
        """Noms connus (escouades, objets, technologies) cités dans un élément XML."""
        toks = set()
        for x in el.iter():
            for s in [x.text or "", *x.attrib.values()]:
                toks.update(t.lower() for t in TOKEN.findall(s))
        return toks & known

    # Graphe de production (noms en minuscules) :
    #   objet -> commandes (TrainSquad, BuildOther, Research…) + objets enfants (emplacements de construction)
    #   escouade -> ses unités ; technologie -> tout nom cité par ses effets (déblocages, transformations)
    edges = defaultdict(set)
    for name, o in objects.items():
        for c in o.iter("Command"):
            if (c.text or "").strip():
                edges[name].add(c.text.strip().lower())
        for co in o.iter("ChildObjects"):
            edges[name] |= {(x.text or "").strip().lower() for x in co}
    squad_units = {n: {(u.text or "").strip().lower() for u in s.iter("Unit")} for n, s in squads.items()}
    for n, units in squad_units.items():
        edges[n] |= units
    for n, t in techs.items():
        edges[n] |= refs(t) - {n}

    # Parcours depuis ce que possède chaque leader jouable au départ
    reach = set()
    stack = []
    leader_civ = {}
    for l in leaders:
        leader_civ[l.get("Name")] = l.findtext("Civ")
        for su in l.iter("StartingUnit"):
            stack += [(su.text or "").strip().lower(), (su.get("BuildOther") or "").lower()]
        stack += [(x.text or "").strip().lower() for x in l.iter() if x.tag in ("StartingSquad", "Tech")]
    while stack:
        n = stack.pop()
        if n and n not in reach:
            reach.add(n)
            stack += edges.get(n, ())
    return dict(squads=squads, objects=objects, squad_units=squad_units, reach=reach, leader_civ=leader_civ)


def main() -> int:
    root, out = Path(sys.argv[1]), Path(sys.argv[2])
    data = root / "data"
    strings = {s.get("_locID"): (s.text or "").strip() for s in load(data / "stringtable-fr.xml").iter("String")}
    a = analyse(root)
    squads, objects, squad_units, reach, leader_civ = (a[k] for k in ("squads", "objects", "squad_units", "reach", "leader_civ"))

    def cls(name):
        o = objects.get(name)
        return o.findtext("ObjectClass") if o is not None else None

    def label(el):
        if el is None:
            return ""
        return strings.get(el.findtext("DisplayNameID") or "", "")

    reach_obj, reach_sq = reach & objects.keys(), reach & squads.keys()
    # Escouades citées par les technologies et les pouvoirs (amélioration, transformation, invocation)
    tech_text = (data / "techs.xml").read_text("utf-8") + (data / "powers.xml").read_text("utf-8")
    tech_tokens = {t.lower() for t in TOKEN.findall(tech_text)}

    # Références de campagne : scénarios + triggerscripts
    usage = defaultdict(set)
    sources = list((root / "scenario").rglob("*")) + list((data / "triggerscripts").rglob("*"))
    for f in sources:
        if f.is_file() and f.suffix.lower() in (".scn", ".sc2", ".sc3", ".triggerscript", ".xml"):
            for tok in {t.lower() for t in TOKEN.findall(f.read_text("utf-8", errors="ignore"))}:
                usage[tok].add(f"ts:{f.name.split('.')[0]}" if "triggerscripts" in f.parts else f.parent.name)

    def where(n):
        u = sorted(usage.get(n, ()))
        return ", ".join(u[:6]) + (f" (+{len(u) - 6})" if len(u) > 6 else "")

    lines = ["# Inventaire du contenu (généré par `tools/inventory.py`)", ""]
    lines.append(f"Leaders jouables : {', '.join(f'{k} ({v})' for k, v in leader_civ.items())}")
    lines.append("")
    lines.append(f"- Escouades : {len(squads)}, dont **{len(reach_sq & squads.keys())} accessibles en escarmouche**")
    blds = [n for n in objects if cls(n) == "Building"]
    lines.append(f"- Bâtiments : {len(blds)}, dont **{len([b for b in blds if b in reach_obj])} constructibles en escarmouche**")
    lines.append("")

    def table(title, rows, header):
        lines.extend([f"## {title} ({len(rows)})", "", "| " + " | ".join(header) + " |",
                      "|" + "---|" * len(header)])
        lines.extend("| " + " | ".join(r) + " |" for r in rows)
        lines.append("")

    unused_sq = [n for n in squads if n not in reach_sq]
    rows = []
    for n in sorted(unused_sq, key=lambda n: (bool(usage.get(n)), n), reverse=True):
        s = squads[n]
        units = ", ".join(sorted(squad_units[n]))
        rows.append((f"`{n}`", label(s), units, "oui" if n in tech_tokens else "", where(n) or "**aucune**"))
    table("Escouades absentes de l'escarmouche", rows, ["Escouade", "Nom FR", "Unités", "Tech/pouvoir", "Références campagne"])

    in_squad = set().union(*squad_units.values())
    rows = []
    for n in sorted(objects):
        if cls(n) in ("Unit", "Squad") and n not in in_squad and n not in reach_obj:
            rows.append((f"`{n}`", cls(n), label(objects[n]), where(n) or "**aucune**"))
    table("Unités sans escouade (non produites)", rows, ["Objet", "Classe", "Nom FR", "Références campagne"])

    rows = []
    for n in sorted(blds):
        if n not in reach_obj:
            rows.append((f"`{n}`", label(objects[n]), where(n) or "**aucune**"))
    table("Bâtiments non constructibles en escarmouche", rows, ["Bâtiment", "Nom FR", "Références campagne"])

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), "utf-8")
    print(f"{len(unused_sq)} escouades, {len(rows)} bâtiments hors escarmouche -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
