"""Génère le module batiments à partir de modules/batiments/conception.json (PLAN R-04, G-04).

Usage : python tools/gen_batiments.py [_vanilla]

Les tourelles conservent les châssis constructibles natifs (physique, animations, sélection).
Les rôles de campagne sont appliqués par les tactiques. Les modèles de la mission 11 sont absents.
La station reprend le chantier de la plateforme sans ses fonctions de ravitaillement.

Écrit, dans modules/batiments/ :
  patches/10-tourelles.xml  objets, menu des emplacements de tourelles, activation et améliorations (techs),
                            icônes et cercles de sélection, listes de construction de l'IA ;
  patches/20-bases.xml  bâtiments de base et accès par faction (tactiques dans 30-tactiques.xml) ;
  patches/40-specialisations.xml  recherches et variantes propres à chaque bâtiment ;
  textes.json, module.json (réglages activer_<tourelle>, cout_<tourelle>), copies.txt.
"""
from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hwtools.tourelles import TIRS

ROOT = Path(__file__).resolve().parent.parent
MOD = ROOT / "modules" / "batiments"
HEADER = "<!-- Généré par tools/gen_batiments.py depuis conception.json : ne pas modifier à la main -->\n"

FACTIONS = {
    "unsc": {"tourelle": "unsc_bldg_turret_01", "emplacement": "unsc_bldg_turretSocket_01", "base": "unsc_basic",
             "ameliorations": ("unsc_turret_upgrade1", "unsc_turret_upgrade2"), "liste": "data/aidata/unscbuildlists.ai"},
    "cov": {"tourelle": "cov_bldg_turret_01", "emplacement": "cov_bldg_turretSocket_01", "base": "cov_basic",
            "ameliorations": ("cov_turret_upgrade1", "cov_turret_upgrade2"), "liste": "data/aidata/covbuildlists.ai"},
}
REMPLACES = ("DisplayNameID", "RolloverTextID", "RoleTextID", "Hitpoints", "Cost", "BuildPoints",
             "Command", "Tactics", "LOS", "AttackGradeDPS")


def q(name: str) -> str:
    return f"[@name='{name}']"


def icones(vanilla: Path, fichier: str, owner: str) -> list[str]:
    texte = (vanilla / fichier).read_text("utf-8", "ignore")
    return [m.group(0) for m in re.finditer(r'<Icon [^>]*owner="([^"]*)"[^>]*>[^<]*</Icon>', texte)
            if m.group(1).lower() == owner.lower()]


def specialisations(vanilla, spec, textes, reglages):
    """Copier les deux variantes AVANT d'ajouter les recherches au bâtiment initial.

    Les copies gardent la démolition, sans hériter des choix de spécialisation.
    Les tactiques partent du résultat de 30-tactiques.xml, y compris ses corrections.
    """
    sub = ET.SubElement
    racine = ET.Element("Patches")
    reglages["specialisations"] = {"type": "bool", "defaut": True,
                                  "description": "Recherches de spécialisation des bâtiments de base"}
    dbid, tech_id, txt = 10201, 3101, 62101
    for cle, branches in spec["specialisations"].items():
        base = spec["bases"][cle]
        fac = base["faction"]
        nom = f"corp_bldg_{cle}_01"
        menu = f"art/ui/flash/hud/hud_menu/hud_menu_{fac}.xml"
        condition = {"si": f"activer_{cle}"}
        objets = sub(racine, "Patch", target="data/objects.xml", **condition)
        techs = sub(racine, "Patch", target="data/techs.xml", **condition)
        recherches = sub(techs, "Add", parent=".")
        activation = sub(techs, "Add", parent=f"Tech{q(FACTIONS[fac]['base'])}/Effects")
        hud = sub(sub(racine, "Patch", target=menu, **condition), "Add", parent=".")
        commandes = ET.Element("Add", parent="Object" + q(nom), si="specialisations")
        for position, (branche, choix) in enumerate(branches.items(), 1):
            variante = f"corp_bldg_{cle}_{branche}"
            recherche = f"corp_spec_{cle}_{branche}"
            chemin = "Object" + q(variante)
            sub(objets, "Copy", path="Object" + q(nom), **{"set-name": variante, "set-dbid": str(dbid)})
            for langue, i in (("fr", 0), ("en", 1)):
                titre = choix["nom"][i]
                textes.setdefault(str(txt), {})[langue] = titre
                textes.setdefault(str(txt + 1), {})[langue] = choix["desc"][i]
                textes.setdefault(str(txt + 2), {})[langue] = f"{base['nom'][i]} ({titre})"
            valeurs = {"DisplayNameID": txt + 2, "RolloverTextID": txt + 1, **choix.get("objet", {})}
            if "tactique" in choix:
                valeurs["Tactics"] = variante + ".tactics"
                tac = sub(racine, "Patch", target=f"data/tactics/{variante}.tactics",
                          source=f"data/tactics/{nom}.tactics", **condition)
                for path, valeur in choix["tactique"].items():
                    sub(tac, "Set", path=path).text = str(valeur)
            for tag, valeur in valeurs.items():
                sub(objets, "Set", path=f"{chemin}/{tag}").text = str(valeur)
            sub(commandes, "Command", Type="Research", Position=str(position)).text = recherche
            tech = sub(recherches, "Tech", name=recherche, type="Normal")
            sub(tech, "DBID").text = str(tech_id)
            sub(tech, "DisplayNameID").text = str(txt)
            sub(tech, "RolloverTextID").text = str(txt + 1)
            sub(tech, "Cost", resourcetype="Supplies").text = str(choix["cout"])
            sub(tech, "ResearchPoints").text = str(choix["temps"])
            sub(tech, "Status").text = "OBTAINABLE"
            sub(tech, "Icon").text = r"ui\flash\HUD\hud_menu\hud_menu_icons\final_cov\placeholder"
            sub(tech, "Flag").text = "UniqueProtoUnitInstance"
            sub(sub(tech, "Effects"), "Effect", type="TransformUnit").text = variante
            effet = sub(activation, "Effect", type="Data", amount="1", subtype="Enable", relativity="Absolute")
            sub(effet, "Target", type="ProtoUnit").text = variante
            icone = next(ET.fromstring(x) for x in icones(vanilla, menu, choix["icone"]) if 'type="techicon"' in x)
            icone.set("owner", recherche)
            icone.set("name", recherche)
            hud.append(icone)
            dbid += 1
            tech_id += 1
            txt += 3
        objets.append(commandes)
    ET.indent(racine)
    (MOD / "patches/40-specialisations.xml").write_text(
        HEADER + ET.tostring(racine, encoding="unicode") + "\n", "utf-8")


def main() -> int:
    vanilla = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "_vanilla"
    spec = json.loads((MOD / "conception.json").read_text("utf-8"))
    objets = {o.get("name", "").lower(): o for o in ET.parse(vanilla / "data/objects.xml").getroot()}
    ids = spec["identifiants"]
    dbid, txt = ids["objets_dbid"], ids["textes"]
    textes, reglages, modeles = {}, {}, []
    obj, socket, techs, hud, decal, ia = [], [], [], {}, {}, {}

    def enregistrer(cle, t, src):
        nonlocal txt
        n_id, d_id = txt, txt + 1
        txt += 2
        textes[str(n_id)] = {"fr": t["nom"][0], "en": t["nom"][1]}
        textes[str(d_id)] = {"fr": t["desc"][0], "en": t["desc"][1]}
        reglages[f"activer_{cle}"] = {"type": "bool", "defaut": True, "description": f"{t['nom'][0].capitalize()} constructible"}
        reglages[f"cout_{cle}"] = {"type": "int", "defaut": t["cout"], "min": 0, "max": 5000,
                                   "description": f"{t['nom'][0].capitalize()} : coût (ravitaillement)"}
        modele = objets[t["base"].lower()] if "base" in t else objets[FACTIONS[t["faction"]]["tourelle"].lower()]
        modeles.append((cle, modele.findtext("Visual"), src.findtext("Tactics")))
        return n_id, d_id

    for cle, t in spec["tourelles"].items():
        fac = FACTIONS[t["faction"]]
        src = objets[t["source"].lower()]
        base = objets[fac["tourelle"].lower()]
        nom = f"corp_bldg_{cle}_01"
        si = f'si="activer_{cle}"'
        n_id, d_id = enregistrer(cle, t, src)

        retirer = [f'    <Remove path="Object{q(nom)}/{tag}" all="true" optional="true" />'
                   for tag in REMPLACES]
        tir = TIRS[cle]
        tactique = f"{nom}.tactics"
        repris = [f"<Tactics>{tactique}</Tactics>"]
        for tag in ("LOS", "AttackGradeDPS"):
            value = src.findtext(tag) or base.findtext(tag)
            if value:
                repris.append(f"<{tag}>{value}</{tag}>")
        obj.append(f"""
    <!-- {cle} : {fac['tourelle']} avec la tactique de {t['source']} -->
    <Copy path="Object{q(fac['tourelle'])}" set-name="{nom}" set-dbid="{dbid}" />
    <Set path="Object{q(nom)}/Visual">corp\\tourelles\\{cle}.vis</Set>
    <Set path="Object{q(nom)}/PortraitIcon">ui\\flash\\shared\\textures\\corp\\{cle}</Set>
    <Copy path="Object{q('fx_proj_' + tir.projectile + '_01')}" set-name="corp_proj_{cle}" set-dbid="{dbid+10}" />
    <Set path="Object{q('corp_proj_' + cle)}/Visual">corp\\tourelles\\tir_{cle}.vis</Set>
    <Set path="Object{q('corp_proj_' + cle)}/Velocity">{tir.vitesse}</Set>
{chr(10).join(retirer)}
    <Add parent="Object{q(nom)}">
      {(chr(10) + '      ').join(repris)}
      <DisplayNameID>{n_id}</DisplayNameID>
      <RolloverTextID>{d_id}</RolloverTextID>
      <Hitpoints>{t['pv']}</Hitpoints>
      <BuildPoints>{t['temps']}</BuildPoints>
      <Cost ResourceType="Supplies">{{{{cout_{cle}}}}}</Cost>
      <Command Type="Kill" Position="4" />
    </Add>""")
        dbid += 1
        socket.append(f"""
    <Add parent="Object{q(fac['emplacement'])}" {si}>
      <Command Type="BuildOther" Position="{t['position']}">{nom}</Command>
    </Add>""")
        # activation (comme la tourelle du jeu, dans la technologie de base) et améliorations de la base
        techs.append(f"""
    <Add parent="Tech{q(fac['base'])}/Effects" {si}>
      <Effect type="Data" amount="1" subtype="Enable" relativity="Absolute"><Target type="ProtoUnit">{nom}</Target></Effect>
    </Add>""")
        racine_t = ET.parse(vanilla / "data/techs.xml").getroot()
        for am in fac["ameliorations"]:
            effs = [e for e in racine_t.find(f"Tech[@name='{am}']").iter("Effect")
                    if e.get("subtype") in ("Damage", "Hitpoints") and any(
                        (x.text or "").lower() == fac["tourelle"].lower() for x in e.findall("Target"))]
            lignes = [re.sub(r">[^<]*</Target>", f">{nom}</Target>", ET.tostring(e, "unicode").strip()) for e in effs]
            techs.append(f"""
    <Add parent="Tech{q(am)}/Effects" {si}>
      {(chr(10) + '      ').join(lignes)}
    </Add>""")
        # icône calculée sur la géométrie du canon
        f_hud = f"art/ui/flash/hud/hud_menu/hud_menu_{t['faction']}.xml"
        hud.setdefault(f_hud, []).append(
            fr'<Icon type="buildingicon" name="{nom}" texture="art\ui\flash\shared\textures\corp\{cle}" owner="{nom}">-1</Icon>')
        # cercle de sélection au sol (hud_decal) : celui de la source, sinon celui de la tourelle du jeu
        for f in ("hud_decal", "hud_decal_cov"):
            chemin = f"art/ui/flash/hud/hud_decal/{f}.xml"
            ent = icones(vanilla, chemin, t["source"]) or icones(vanilla, chemin, fac["tourelle"])
            decal.setdefault(chemin, []).extend(re.sub(r'owner="[^"]*"', f'owner="{nom}"', x) for x in ent)
        ia.setdefault(fac["liste"], []).append((cle, nom, fac["tourelle"]))

    # IA : une tourelle de chaque type ajoutée après la ligne de la tourelle du jeu, dans chaque liste qui en a
    ia_ops = []
    for liste, tours in ia.items():
        adds = []
        for table in ET.parse(vanilla / liste).getroot().iter("Table"):
            rangs = table.findall("Row")
            pos = next((i for i, r in enumerate(rangs) if (r.findtext("c") or "").lower() == tours[0][2].lower()), None)
            if pos is None:
                continue
            col3 = [c.text for c in rangs[pos].findall("c")][2:]
            adds += [f"""
    <Add parent="Table[@Name='{table.get('Name')}']" position="{pos + 1}" si="activer_{k}">
      <Row><c>{nom}</c><c>1</c>{''.join(f'<c>{x}</c>' for x in col3)}</Row>
    </Add>""" for k, nom, _ in reversed(tours)]
        ia_ops.append(f"""
  <Patch target="{liste}">{''.join(adds)}
  </Patch>""")

    def patch(cible: str, ops: list[str]) -> str:
        return f"""
  <Patch target="{cible}">{''.join(ops)}
  </Patch>"""

    def ajout(cible: str, lignes: list[str]) -> str:
        return patch(cible, [f"""
    <Add parent=".">
      {(chr(10) + '      ').join(dict.fromkeys(lignes))}
    </Add>"""])

    (MOD / "patches").mkdir(exist_ok=True)
    (MOD / "patches" / "10-tourelles.xml").write_text(
        HEADER + "<Patches>" + patch("data/objects.xml", obj + socket) + patch("data/techs.xml", techs)
        + "".join(ajout(c, l) for c, l in {**hud, **decal}.items() if l) + "".join(ia_ops) + "\n</Patches>\n", "utf-8")
    bases = []
    cases = set()
    for cle, t in spec["bases"].items():
        faction = t["faction"]
        src = objets[t["source"].lower()]
        n_id, d_id = enregistrer(cle, t, src)
        nom = f"corp_bldg_{cle}_01"
        chemin = "Object" + q(nom)
        emplacement = f"{faction}_bldg_socket_01"
        pos = t["position"]
        if (emplacement, pos) in cases or objets[emplacement].find(f"Command[@Position='{pos}']") is not None:
            raise ValueError(f"{emplacement} : case {pos} déjà occupée")
        cases.add((emplacement, pos))
        # Garder l'assise, le décalage, le volume de sélection et les drapeaux du bâtiment natif.
        retirer = ["Command", "RoleTextID", "PrereqTextID", "Cost", "Tactics"]
        if cle == "soin":
            retirer += ["RallyPoint", "AutoParkingLot", "Rate", "UIVisual", "Sound[@Type='Create']",
                        "ObjectType[.='_UnscSupplyPad']", "ObjectType[.='_SupplyGeneratorBuilding']"]
        ops = [f'    <Remove path="{chemin}/{tag}" all="true" optional="true" />' for tag in retirer]
        if cle == "soin":
            ops.append(f'    <Set path="{chemin}/Visual">corp\\soin\\station.vis</Set>')
            ops.append(fr'    <Set path="{chemin}/PortraitIcon">ui\flash\shared\textures\corp\poste_medical</Set>')
        elif cle == "megatourelle":
            ops.append(f'    <Set path="{chemin}/LOS">95</Set>')
            ops.append(f'    <Add parent="{chemin}"><ShieldType>cov_bldg_shieldMed_01</ShieldType></Add>')
        menu = f"art/ui/flash/hud/hud_menu/hud_menu_{faction}.xml"
        icone = next(x for x in icones(vanilla, menu, t["source"])
                     if 'type="buildingicon"' in x or 'type="uniticon"' in x)
        icone = re.sub(r'owner="[^"]*"', f'owner="{nom}"', icone).replace('type="uniticon"', 'type="buildingicon"')
        if cle == "soin":
            icone = (fr'<Icon type="buildingicon" name="{nom}" '
                     fr'texture="art\ui\flash\shared\textures\corp\poste_medical" owner="{nom}">-1</Icon>')
        bases.append(f"""
  <Patch target="data/objects.xml" si="activer_{cle}">
    <Copy path="Object{q(t['base'])}" set-name="{nom}" set-dbid="{dbid}" />
{chr(10).join(ops)}
    <Set path="{chemin}/DisplayNameID">{n_id}</Set>
    <Set path="{chemin}/RolloverTextID">{d_id}</Set>
    <Set path="{chemin}/Hitpoints">{t['pv']}</Set>
    <Set path="{chemin}/BuildPoints">{t['temps']}</Set>
    <Add parent="{chemin}">
      <Cost ResourceType="Supplies">{{{{cout_{cle}}}}}</Cost>
      <Cost ResourceType="Power">{t['niveau']}</Cost>
      <Tactics>{nom}.tactics</Tactics>
      <Command Type="Kill" Position="4" />
    </Add>
    <Add parent="Object{q(emplacement)}">
      <Command Type="BuildOther" Position="{pos}" AutoClose="true">{nom}</Command>
    </Add>
  </Patch>
  <Patch target="data/techs.xml" si="activer_{cle}">
    <Add parent="Tech{q(FACTIONS[faction]['base'])}/Effects">
      <Effect type="Data" amount="1" subtype="Enable" relativity="Absolute"><Target type="ProtoUnit">{nom}</Target></Effect>
    </Add>
  </Patch>
  <Patch target="{menu}" si="activer_{cle}">
    <Add parent=".">{icone}</Add>
  </Patch>""")
        dbid += 1
    (MOD / "patches" / "20-bases.xml").write_text(
        HEADER + "<Patches>" + "".join(bases) + "\n</Patches>\n", "utf-8")
    specialisations(vanilla, spec, textes, reglages)
    (MOD / "textes.json").write_text(json.dumps(textes, indent=1, ensure_ascii=False) + "\n", "utf-8")
    mj = json.loads((MOD / "module.json").read_text("utf-8"))
    mj["reglages"] = reglages
    (MOD / "module.json").write_text(json.dumps(mj, indent=2, ensure_ascii=False) + "\n", "utf-8")
    ecrire_copies(vanilla, objets, modeles)
    print(f"{len(spec['tourelles'])} tourelles, {len(bases)} bâtiments de base -> {MOD}")
    return 0


def ecrire_copies(vanilla: Path, objets: dict, modeles: list) -> None:
    """copies.txt : modèles de la campagne absents des archives de l'escarmouche, recopiés par l'installeur
    depuis le jeu du joueur (sinon le bâtiment est invisible)."""
    from art_deps import Index
    ix = Index(vanilla)
    lignes, total = [], set()
    for cle, vis, tac in modeles:
        visuels = [vis] if vis else []
        t = vanilla / "data" / "tactics" / (tac or "")
        if tac and t.is_file():  # projectiles des armes
            for proj in set(re.findall(r"<Projectile>([^<]+)<", t.read_text("utf-8", "replace"))):
                o = objets.get(proj.strip().lower())
                if o is not None and o.findtext("Visual"):
                    visuels.append(o.findtext("Visual"))
        manque = sorted({m for v in visuels for m in ix.manquants("art/" + v.replace("\\", "/").lower())} - total)
        if manque:
            lignes.append(f"# {cle}")
            lignes += manque
            total.update(manque)
    (MOD / "copies.txt").write_text(
        "# Généré par tools/gen_batiments.py : fichiers du jeu recopiés tels quels par l'installeur\n"
        "# (absents des archives chargées en escarmouche)\n" + "\n".join(lignes) + "\n", "utf-8")
    print(f"copies : {len(total)} fichiers graphiques à recopier")


if __name__ == "__main__":
    raise SystemExit(main())
