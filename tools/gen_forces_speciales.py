"""Génère le module forces-speciales à partir de modules/forces-speciales/conception.json (PLAN R-18, R-19, R-11).

Usage : python tools/gen_forces_speciales.py [_vanilla]

Écrit, dans modules/forces-speciales/ :
  patches/10-batiments.xml  jumeaux des bâtiments (menu « Forces spéciales »), recherches de bascule,
                            variantes par leader ;
  patches/20-escouades.xml  copies `corp_` des escouades (et des unités des héros) : la campagne
                            n'est jamais modifiée ;
  patches/30-heros.xml      catégories de population des héros et plafonds des leaders ;
  textes.json               noms et descriptions (FR, EN) ;
  module.json               réglages cout_<escouade> (valeurs par défaut = conception).
Le jeu d'origine extrait sert à vérifier les noms et à reprendre le nom des bâtiments.
"""
from __future__ import annotations

import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

ROOT = Path(__file__).resolve().parent.parent
MOD = ROOT / "modules" / "forces-speciales"
ICON = r"ui\flash\HUD\hud_menu\hud_menu_icons\final_cov\placeholder"
HEADER = "<!-- Généré par tools/gen_forces_speciales.py depuis conception.json : ne pas modifier à la main -->\n"


def index(path: Path, tag: str, attr: str = "name") -> dict[str, ET.Element]:
    return {e.get(attr, "").lower(): e for e in ET.parse(path).getroot().iter(tag)}


def q(name: str) -> str:
    return f"[@name='{name}']"


def main() -> int:
    vanilla = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "_vanilla"
    data = vanilla / "data"
    spec = json.loads((MOD / "conception.json").read_text("utf-8"))
    objects = index(data / "objects.xml", "Object")
    squads = index(data / "squads.xml", "Squad")
    techs = index(data / "techs.xml", "Tech")
    leaders = index(data / "leaders.xml", "Leader", "Name")
    strings = {lang: {e.get("_locID"): (e.text or "").strip() for e in
                      ET.parse(data / f"stringtable-{lang}.xml").getroot().iter("String")} for lang in ("fr", "en")}

    ids = spec["identifiants"]
    obj_dbid, sq_dbid, tech_dbid = ids["objets_dbid"], ids["escouades_dbid"], ids["techs_dbid"]
    textes: dict[str, dict] = {}
    sid = ids["textes"]

    def texte(fr: str, en: str) -> int:
        nonlocal sid
        textes[str(sid)] = {"fr": fr, "en": en}
        sid += 1
        return sid - 1

    t_ouvrir = (texte("FORCES SPÉCIALES", "SPECIAL FORCES"),
                texte("Ouvre le menu des forces spéciales de ce bâtiment : troupes d'élite et leurs améliorations.",
                      "Opens this building's special forces menu: elite troops and their upgrades."))
    t_fermer = (texte("RETOUR", "BACK"), texte("Revient au menu normal de ce bâtiment.",
                                               "Returns to this building's normal menu."))

    # --- Escouades -------------------------------------------------------------------------------
    sq_ops, obj_ops, up_ops, reglages, amel = [], [], [], {}, {}
    for cle, e in spec["escouades"].items():
        src = squads.get(e["copie_de"].lower())
        if src is None:
            raise SystemExit(f"escouade inconnue : {e['copie_de']}")
        new = e["nom_interne"]
        nom = texte(*([e["fr"][0], e["en"][0]]))
        desc = texte(e["fr"][1], e["en"][1])
        reglages[f"activer_{cle}"] = {"type": "bool", "defaut": True, "description": f"{e['fr'][0]} disponible"}
        reglages[f"cout_{cle}"] = {"type": "int", "defaut": e["cout"], "min": 0, "max": 10000,
                                   "description": f"Coût en ravitaillement : {e['fr'][0]}"}
        birth = spec["naissances"][e["naissance"]]
        battrs = " ".join(f"{k}={quoteattr(v)}" for k, v in birth.items())
        power = f'\n      <Cost resourcetype="Power">{e["puissance"]}</Cost>' if e.get("puissance") else ""
        sq_ops.append(f"""
    <!-- {e['fr'][0]} : copie de {src.get('name')} -->
    <Copy path="Squad{q(src.get('name'))}" set-name="{new}" set-dbid="{sq_dbid}" />
    <Remove path="Squad{q(new)}/Cost" all="true" optional="true" />
    <Remove path="Squad{q(new)}/BuildPoints" optional="true" />
    <Remove path="Squad{q(new)}/Birth" optional="true" />
    <Remove path="Squad{q(new)}/DisplayNameID" optional="true" />
    <Remove path="Squad{q(new)}/RolloverTextID" optional="true" />
    <Add parent="Squad{q(new)}">
      <DisplayNameID>{nom}</DisplayNameID>
      <RolloverTextID>{desc}</RolloverTextID>
      <BuildPoints>{e['temps']}</BuildPoints>
      <Cost resourcetype="Supplies">{{{{cout_{cle}}}}}</Cost>{power}
      <Birth {battrs}>Trained</Birth>
    </Add>""")
        sq_dbid += 1
        # Copie de l'unité : ses améliorations ne touchent qu'elle (la Horde ne profite pas des
        # améliorations des Grognards, et inversement). Héros : catégorie de population propre.
        units = src.findall("Units/Unit")
        if len(units) != 1:
            raise SystemExit(f"{cle} : une seule unité attendue dans {src.get('name')}")
        unit = objects[units[0].text.strip().lower()]
        pop_op = ""
        if e.get("pop"):
            if unit.find("Pop") is None:
                raise SystemExit(f"{cle} : l'unité {unit.get('name')} n'a pas de <Pop>")
            pop_op = f'\n    <Set path="Object{q(new)}/Pop" attribute="Type">{e["pop"]}</Set>'
        obj_ops.append(f"""
    <Copy path="Object{q(unit.get('name'))}" set-name="{new}" set-dbid="{obj_dbid}" />{pop_op}""")
        sq_ops.append(f"""
    <Set path="Squad{q(new)}/Units/Unit">{new}</Set>""")
        obj_dbid += 1

        # Améliorations (PLAN R-20) : 3 niveaux chaînés par prérequis
        amel[cle] = []
        for i, am in enumerate(e.get("ameliorations", []), 1):
            tname = f"corp_amel_{cle}_{i}"
            n, r = texte(am["fr"][0], am["en"][0]), texte(am["fr"][1], am["en"][1])
            prereq = (f"\n        <Prereqs><TechStatus status=\"Active\">corp_amel_{cle}_{i - 1}</TechStatus></Prereqs>"
                      if i > 1 else "")
            power = f'<Cost resourcetype="Power">{am["puissance"]}</Cost>' if am.get("puissance") else ""
            effs = [f'<Effect type="Data" amount="{i}" subtype="Techlevel" allactions="1" relativity="Absolute">'
                    f'<Target type="ProtoSquad">{new}</Target></Effect>']
            for sub, val in am["effets"]:
                extra = ' allactions="1"' if sub == "Damage" else ""
                effs.append(f'<Effect type="Data" amount="{val}" subtype="{sub}"{extra} relativity="Percent">'
                            f'<Target type="ProtoUnit">{new}</Target></Effect>')
            up_ops.append(f"""      <Tech name="{tname}" type="Normal">
        <DBID>{tech_dbid}</DBID>
        <DisplayNameID>{n}</DisplayNameID>
        <RolloverTextID>{r}</RolloverTextID>
        <Cost resourcetype="Supplies">{am['cout']}</Cost>{power}
        <ResearchPoints>{am['temps']}</ResearchPoints>
        <Status>OBTAINABLE</Status>
        <Icon>{ICON}</Icon>{prereq}
        <Effects>
          {(chr(10) + '          ').join(effs)}
        </Effects>
      </Tech>""")
            tech_dbid += 1
            amel[cle].append(tname)

    # --- Bâtiments --------------------------------------------------------------------------------
    b_ops, t_ops, var_ops = [], [], {}
    for b in spec["batiments"]:
        orig = objects.get(b["batiment"].lower())
        if orig is None:
            raise SystemExit(f"bâtiment inconnu : {b['batiment']}")
        name = orig.get("name")
        twin = f"{name}_fs"
        basic = "unsc_basic" if name.lower().startswith("unsc") else "cov_basic"
        did = orig.findtext("DisplayNameID", "").strip()
        nom = texte(f"{strings['fr'].get(did, name)} — FORCES SPÉCIALES", f"{strings['en'].get(did, name)} — SPECIAL FORCES")
        t_open, t_close = f"corp_fs_ouvrir_{b['cle']}", f"corp_fs_fermer_{b['cle']}"
        cmds = [f'      <Command Type="Research" Position="0">{t_close}</Command>',
                '      <Command Type="Kill" Position="4" />']
        troop_adds = []
        for pos, entries in sorted(b["emplacements"].items()):
            for en in entries:
                sq = spec["escouades"][en["escouade"]]["nom_interne"]
                # Une escouade est indisponible tant qu'une technologie ne l'active pas : le jeu active les
                # siennes dans unsc_basic / cov_basic (sinon le bouton reste grisé, même conditions remplies).
                activer = (f'<Effect type="Data" amount="1" subtype="Enable" relativity="Absolute">'
                           f'<Target type="ProtoSquad">{sq}</Target></Effect>')
                if activer not in var_ops.get(basic, []):
                    var_ops.setdefault(basic, []).insert(0, activer)
                ups = amel.get(en["escouade"], [])
                # améliorations : emplacement 8 - emplacement de la troupe (1→7, 2→6, 3→5), comme le jeu
                tc = [f'      <Command Type="TrainSquad" Position="{pos}">{sq}</Command>']
                tc += [f'      <Command Type="Research" Position="{8 - int(pos)}">{u}</Command>' for u in ups]
                # une case par troupe dans les réglages (§4.2 : disponibilité des unités)
                troop_adds.append(f"""
    <Add parent="Object{q(twin)}" si="activer_{en['escouade']}">
{chr(10).join(tc)}
    </Add>""")
                if en.get("leader"):
                    if en["leader"].lower() not in techs:
                        raise SystemExit(f"technologie de leader inconnue : {en['leader']}")
                    for ctype, data in [("TrainSquad", sq)] + [("Research", u) for u in ups]:
                        eff = (f'<Effect type="Data" amount="{{a}}" subtype="CommandEnable" commandType="{ctype}" '
                               f'CommandData="{data}" relativity="Absolute"><Target type="ProtoUnit">{twin}</Target></Effect>')
                        var_ops.setdefault(basic, []).append(eff.format(a=0))
                        var_ops.setdefault(en["leader"], []).append(eff.format(a=1))
        b_ops.append(f"""
    <!-- {strings['fr'].get(did, name)} ({name}) -->
    <Copy path="Object{q(name)}" set-name="{twin}" set-dbid="{obj_dbid}" />
    <Set path="Object{q(twin)}/DisplayNameID">{nom}</Set>
    <Remove path="Object{q(twin)}/Command" all="true" />
    <Add parent="Object{q(twin)}" position="first">
{chr(10).join(cmds)}
    </Add>{''.join(troop_adds)}
    <Add parent="Object{q(name)}" position="first">
      <Command Type="Research" Position="0">{t_open}</Command>
    </Add>""")
        obj_dbid += 1
        for tname, target, (n, r) in ((t_open, twin, t_ouvrir), (t_close, name, t_fermer)):
            t_ops.append(f"""      <Tech name="{tname}" type="Normal">
        <DBID>{tech_dbid}</DBID>
        <DisplayNameID>{n}</DisplayNameID>
        <RolloverTextID>{r}</RolloverTextID>
        <ResearchPoints>0</ResearchPoints>
        <Status>OBTAINABLE</Status>
        <Icon>{ICON}</Icon>
        <Flag>UniqueProtoUnitInstance</Flag>
        <Effects><Effect type="TransformUnit">{target}</Effect></Effects>
      </Tech>""")
            tech_dbid += 1

    variants = "".join(f"""
    <Add parent="Tech{q(t)}/Effects">
      {(chr(10) + '      ').join(effs)}
    </Add>""" for t, effs in var_ops.items())

    # --- Héros : catégories de population ------------------------------------------------------
    pops = spec["heros_pops"]
    new_pops = "".join(f"\n      <Pop>{p}</Pop>" for p, v in pops.items() if not p.startswith("_") and not v.get("existe"))
    caps: dict[str, list[str]] = {}
    for p, v in pops.items():
        if p.startswith("_"):
            continue
        for ld in v["leaders"]:
            if ld.lower() not in leaders:
                raise SystemExit(f"leader inconnu : {ld}")
            caps.setdefault(ld, []).append(f'<Pop Type="{p}" Max="{v["max"]}">{v["max"]}</Pop>')
    cap_ops = "".join(f"""
    <Add parent="Leader[@Name='{ld}']">
      {(chr(10) + '      ').join(c)}
    </Add>""" for ld, c in caps.items())

    pdir = MOD / "patches"
    pdir.mkdir(exist_ok=True)
    for old in pdir.glob("*.xml"):
        old.unlink()
    (pdir / "10-batiments.xml").write_text(HEADER + f"""<!--
Sous-menu « Forces spéciales » (PLAN R-18, solution S1) : l'emplacement 0 d'un bâtiment de production
lance une recherche gratuite et instantanée propre au bâtiment (UniqueProtoUnitInstance) qui le
transforme en son jumeau <bâtiment>_fs ; « Retour » fait l'inverse. Même mécanisme que le changement
de type des tourelles UNSC. Seul le bâtiment cliqué change.
-->
<Patches>
  <Patch target="data/objects.xml">{''.join(b_ops)}
  </Patch>
  <Patch target="data/techs.xml">
    <Add parent=".">
{chr(10).join(t_ops)}
    </Add>
    <!-- Améliorations des troupes spéciales (PLAN R-20) -->
    <Add parent=".">
{chr(10).join(up_ops)}
    </Add>
    <!-- Variantes par leader : masquées par défaut (technologie de faction), activées par le leader -->{variants}
  </Patch>
</Patches>
""", "utf-8")
    (pdir / "20-escouades.xml").write_text(HEADER + f"""<Patches>
  <Patch target="data/objects.xml">{''.join(obj_ops)}
  </Patch>
  <Patch target="data/squads.xml">{''.join(sq_ops)}
  </Patch>
</Patches>
""", "utf-8")
    (pdir / "30-heros.xml").write_text(HEADER + f"""<!-- Un héros = un exemplaire au plus : catégorie de population propre, plafonnée chez les leaders (PLAN R-11) -->
<Patches>
  <Patch target="data/gamedata.xml">
    <Add parent="Pops">{new_pops}
    </Add>
  </Patch>
  <Patch target="data/leaders.xml">{cap_ops}
  </Patch>
</Patches>
""", "utf-8")
    (MOD / "textes.json").write_text(json.dumps(textes, indent=1, ensure_ascii=False) + "\n", "utf-8")
    mj = json.loads((MOD / "module.json").read_text("utf-8"))
    mj["reglages"] = reglages
    (MOD / "module.json").write_text(json.dumps(mj, indent=2, ensure_ascii=False) + "\n", "utf-8")
    print(f"{len(spec['batiments'])} bâtiments, {len(spec['escouades'])} escouades, {len(textes)} textes -> {MOD}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
