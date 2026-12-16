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
import re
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


# Script de l'IA réellement chargé : SkirmishAI_raw_ (nom écrit dans xgameFinal.exe, RVA 0x14E772) ;
# skirmishai.triggerscript (compilé, sans noms) n'est pas utilisé : nos ajouts y restaient sans effet.
SCRIPT_IA = "data/triggerscripts/skirmishai_raw_.triggerscript"


def mon_joueur(root: ET.Element) -> int:
    v = [x for x in root.find("TriggerVars") if x.get("Name") == "MyPlayer" and x.get("Type") == "Player"]
    if len(v) != 1:
        raise SystemExit("script de l'IA : variable MyPlayer introuvable")
    return int(v[0].get("ID"))
LISTES_IA = {"unsc": "data/aidata/unsctrainlists.ai", "cov": "data/aidata/covtrainlists.ai"}
DBID_TECH_ACTIVATE = 60
UNITE_TYPES_RETIRES = ("Creep", "Rebel")  # rattachement aux créatures de la carte
ESCOUADE_DRAPEAUX_RETIRES = ("Rebel", "Forerunner", "InstantTrainWithRecharge", "AlwaysAttackReviveUnits")
LAISSE_MIN = 15


def script_ia(vanilla: Path, factions: list[str]) -> str:
    """Ajoute au déclencheur de démarrage (ID 20, « Start ») du script de l'IA une activation de corp_ia_<faction>."""
    root = ET.parse(vanilla / SCRIPT_IA).getroot()
    moi = mon_joueur(root)
    t20 = root.find("Triggers/Trigger[@ID='20']")
    if t20 is None or t20.get("Name") != "Start" or t20.get("Active") != "true":
        raise SystemExit("script de l'IA : déclencheur 20 « Start » introuvable")
    effet = 1 + max(int(e.get("ID")) for e in root.iter("Effect"))
    var = 1 + max(int(v.get("ID")) for v in root.find("TriggerVars"))
    vs, es = [], []
    for k, f in enumerate(factions):
        vs.append(f'<TriggerVar ID="{var + k}" Type="Tech" Name="" IsNull="false">corp_ia_{f}</TriggerVar>')
        es.append(f'<Effect ID="{effet + k}" Type="" DBID="{DBID_TECH_ACTIVATE}" Version="1" CommentOut="false">'
                  f'<Input Name="" SigID="1" Optional="false">{moi}</Input>'
                  f'<Input Name="" SigID="2" Optional="false">{var + k}</Input></Effect>')
    return f"""
  <Patch target="{SCRIPT_IA}">
    <Add parent="TriggerVars">
      {(chr(10) + '      ').join(vs)}
    </Add>
    <Add parent="Triggers/Trigger[@ID='20']/TriggerEffectsOnTrue" position="first">
      {(chr(10) + '      ').join(es)}
    </Add>
  </Patch>"""


# Actions et règles de cible du Grognard du jeu (cov_inf_grunt_01.tactics) pour les transits
TRANSIT = {
    "HotDropPickup": (
        "<Action><Name>GarrisonHotDrop</Name><ActionType>Garrison</ActionType><Anim>HotDropUp</Anim>"
        "<WorkRange>15</WorkRange></Action><Action><Name>UngarrisonHotDrop</Name><ActionType>Ungarrison</ActionType>"
        "<Anim>HotDropDown</Anim><WorkRange>0</WorkRange></Action>",
        "<TargetRule><Relation>Self</Relation><TargetType>HotDropPickup</TargetType><Action>GarrisonHotDrop</Action>"
        "</TargetRule><TargetRule><Ability>Ungarrison</Ability><Relation>Self</Relation>"
        "<TargetType>HotDropPickup</TargetType><Action>UngarrisonHotDrop</Action></TargetRule>"),
    "TeleportPickup": (
        "<Action><Name>GarrisonTeleport</Name><ActionType>Garrison</ActionType><Anim>TeleportOut</Anim>"
        "<WorkRange>15</WorkRange></Action><Action><Name>UngarrisonTeleport</Name><ActionType>Ungarrison</ActionType>"
        "<Anim>TeleportIn</Anim><WorkRange>0</WorkRange></Action>",
        "<TargetRule><GaiaOwned /><Relation>Self</Relation><TargetType>TeleportPickup</TargetType>"
        "<Action>GarrisonTeleport</Action></TargetRule><TargetRule><GaiaOwned /><Ability>Ungarrison</Ability>"
        "<Relation>Self</Relation><TargetType>TeleportDropoff</TargetType><Action>UngarrisonTeleport</Action></TargetRule>"),
}


def manques_transit(vanilla: Path, tactiques: str, covenant: bool, aerien: bool) -> list[str]:
    if aerien or not tactiques:
        return []
    f = vanilla / "data" / "tactics" / tactiques
    if not f.exists() and (MOD / "files" / "data" / "tactics" / tactiques).exists():
        f = MOD / "files" / "data" / "tactics" / tactiques
    if not f.exists():
        f = next((x for x in f.parent.iterdir() if x.name.lower() == tactiques.lower()), f)
    regles = {t.findtext("TargetType") for t in ET.parse(f).getroot().iter("TargetRule")}
    return [k for k in TRANSIT if (covenant or k != "HotDropPickup") and k not in regles]


def match_a_mort(vanilla: Path, techs: dict[str, list[str]]) -> str:
    """Match à mort : le jeu y donne toutes les améliorations au départ (deathmatchplayer, déclencheurs 9
    « Cov Player Ready » et 14 « UNSC Player Ready », TechActivate pour le joueur, variable 10) ; on y ajoute
    celles des troupes du mod (réglage activer_<troupe> respecté : la technologie inutile reste sans effet)."""
    f = "data/triggerscripts/deathmatchplayer.triggerscript"
    root = ET.parse(vanilla / f).getroot()
    tv = {v.get("ID"): v for v in root.find("TriggerVars")}
    for t, nom in (("9", "Cov Player Ready"), ("14", "UNSC Player Ready")):
        if root.find(f"Triggers/Trigger[@ID='{t}']").get("Name") != nom:
            raise SystemExit(f"deathmatchplayer : déclencheur {t} inattendu")
    if tv["10"].get("Type") != "Player":
        raise SystemExit("deathmatchplayer : variable 10 (joueur) inattendue")
    var = 1 + max(int(i) for i in tv)
    eff = 1 + max(int(e.get("ID")) for e in root.iter("Effect"))
    vs, adds = [], []
    for faction, t in (("cov", "9"), ("unsc", "14")):
        es = []
        for tech in techs.get(faction, []):
            vs.append(f'<TriggerVar ID="{var}" Type="Tech" Name="" IsNull="false">{tech}</TriggerVar>')
            es.append(f'<Effect ID="{eff}" Type="TechActivate" DBID="{DBID_TECH_ACTIVATE}" Version="1" CommentOut="false">'
                      f'<Input Name="Player" SigID="1" Optional="false">10</Input>'
                      f'<Input Name="Tech" SigID="2" Optional="false">{var}</Input></Effect>')
            var, eff = var + 1, eff + 1
        adds.append(f"""
    <Add parent="Triggers/Trigger[@ID='{t}']/TriggerEffectsOnTrue">
      {(chr(10) + '      ').join(es)}
    </Add>""")
    return f"""
  <!-- Match à mort : améliorations des troupes du mod données au départ, comme celles du jeu -->
  <Patch target="{f}">
    <Add parent="TriggerVars">
      {(chr(10) + '      ').join(vs)}
    </Add>{''.join(adds)}
  </Patch>"""


def production_ia(vanilla: Path, troupes: list, leaders: dict) -> str:
    """Production directe par l'IA (réglage ia_production). Les listes de production seules ne suffisaient
    pas : en partie, l'IA ne formait pas les troupes du mod. Toutes les {{ia_intervalle}} s (après
    {{ia_debut}} s), l'IA essaie les troupes à tour de rôle et commande la première possible à l'un de ses
    bâtiments, par BuildingCommand (effet que le script de l'IA utilise déjà, déclencheur 3086) : coût payé,
    temps de formation normal. Possible = faction du joueur (sans ce test, une IA UNSC commandait des Brutes à
    son QG : MainBaseBuilding est commun aux deux factions), leader de la troupe, moins que l'objectif (« ia »
    de conception.json, en comptant les escouades en formation), bâtiment possédé, réacteurs, ressources et
    population. Puis, au plus une amélioration par passage : celle d'une troupe que l'IA possède, si elle est
    recherchable (prérequis remplis) et payable, au même bâtiment (commande de recherche cachée)."""
    sys.path.insert(0, str(Path(__file__).parent))
    from hwtools.triggers import Bloc, signatures
    ts = vanilla / "data" / "triggerscripts"
    b = Bloc(vanilla / SCRIPT_IA, signatures(ts), marge=400)
    vus, liste = set(), []
    for t in troupes:
        if t[1] not in vus:
            vus.add(t[1])
            liste.append(t)
    recherches = [(cle, u, sq, bat, fac) for cle, sq, bat, _, _, fac, ups in liste for u in ups]
    nom_leader = {(l.findtext("Tech") or "").lower(): n for n, l in leaders.items()}
    moi, n, nr = mon_joueur(ET.parse(vanilla / SCRIPT_IA).getroot()), len(liste), len(recherches)
    faux, vrai = b.v("Bool", False), b.v("Bool", True)
    inf, inf_egal, sup = b.v("Operator", "LessThan"), b.v("Operator", "LessThanOrEqualTo"), b.v("Operator", "GreaterThan")
    egal, sup_egal = b.v("Operator", "EqualTo"), b.v("Operator", "GreaterThanOrEqualTo")
    plus, moins = b.v("MathOperator", "Add"), b.v("MathOperator", "Subtract")
    zero_f, un_f, un, zero = b.v("Float", 0), b.v("Float", 1), b.v("Integer", 1), b.v("Integer", 0)
    debut, pas, prochain = b.v("Time", "{{ia_debut}}000"), b.v("Time", "{{ia_intervalle}}000"), b.v("Time")
    reacteurs, rot, essais, nb = b.v("Float"), b.v("Integer", 0), b.v("Integer"), b.v("Integer", n)
    hasard, liste_bat, bat, etat = b.v("ListPosition", "Random"), b.v("UnitList"), b.v("Unit"), b.v("BuildingCommandState")
    civ, fait, etat_r = b.v("Civ"), b.v("Integer", 0), b.v("BuildingCommandState")
    civs = {"unsc": b.v("Civ", "UNSC"), "cov": b.v("Civ", "Covenant")}
    obtenable, disponible = b.v("TechStatus", "Obtainable"), b.v("TechStatus", "Available")
    T = {k: b.id_trigger() for k in ["init", "tick", *(f"d{i}" for i in range(n)), *(f"t{i}" for i in range(n)),
                                     *(f"s{i}" for i in range(n)), *(f"u{j}" for j in range(nr)),
                                     *(f"v{j}" for j in range(nr))]}
    act = lambda *ks: [b.e("TriggerActivate", Trigger=b.v("Trigger", T[k])) for k in ks]  # noqa: E731
    couts = [(b.v("Cost"), b.v("Float")) for _ in liste]
    couts_r = [(b.v("Cost"), b.v("Float")) for _ in recherches]
    b.trigger(T["init"], "CORP IA : troupes du mod, départ", [], [
        b.e("GetGameTime", DeltaTime=debut, ResultTime=prochain),
        b.e("GetPlayerCiv", Player=moi, Civ=civ),
        *(e for (_, sq, *_), (c, r) in zip(liste, couts) for e in (
            b.e("GetCost", Player=moi, ProtoSquad=b.v("ProtoSquad", sq), Cost=c),
            b.e("CostToFloat", Cost=c, SupplyCoefficient=zero_f, PowerCoefficient=un_f, ChargesCoefficient=zero_f,
                Result=r))),
        *(e for (_, u, *_), (c, r) in zip(recherches, couts_r) for e in (
            b.e("GetCost", Player=moi, Tech=b.v("Tech", u), Cost=c),
            b.e("CostToFloat", Cost=c, SupplyCoefficient=zero_f, PowerCoefficient=un_f, ChargesCoefficient=zero_f,
                Result=r))),
        *act("tick")], actif=True)
    b.trigger(T["tick"], "CORP IA : troupes du mod, essai", [b.c("GameTimeReached", TestTime=prochain)], [
        b.e("GetGameTime", DeltaTime=pas, ResultTime=prochain),
        b.e("GetPlayerEconomy", Player=moi, Power=reacteurs),
        b.e("CopyInt", IntSource=nb, IntCopy=essais),
        b.e("CopyInt", IntSource=zero, IntCopy=fait),
        *act(*(f"d{i}" for i in range(n)), *(f"u{j}" for j in range(nr)), "tick")])
    for i, (cle, sq, batiment, vise, leader, fac, _) in enumerate(liste):
        suivant = (i + 1) % n
        b.trigger(T[f"d{i}"], f"CORP IA : départ du tour à {cle}",
                  [b.c("CompareInteger", FirstInteger=rot, CompareType=egal, SecondInteger=b.v("Integer", i))],
                  act(f"t{i}"), conditionnel=True)
        cond = [b.c("CompareCiv", FirstCiv=civ, CompareType=egal, SecondCiv=civs[fac])]
        if leader:
            cond.append(b.c("PlayerUsingLeader", Player=moi, Leader=b.v("Leader", nom_leader[leader.lower()])))
        psq = b.v("ProtoSquad", sq)
        c, r = couts[i]
        cond += [
            b.c("ComparePlayerSquadCount", Player=moi, ProtoSquad=psq, CompareType=inf, CompareCount=b.v("Integer", vise),
                IncludeTraining=vrai),
            b.c("CanGetUnits", FilterPlayer=moi, FilterObjectType=b.v("ObjectType", batiment), FoundUnits=liste_bat),
            b.c("CanGetOneUnit", UnitList=liste_bat, ListPosition=hasard, FoundUnit=bat),
            b.c("CompareFloat", FirstFloat=r, CompareType=inf_egal, SecondFloat=reacteurs),
            b.c("CanPayCost", Player=moi, ResourceAmount=c),
            b.c("CheckPop", Player=moi, ProtoSquad=psq, CheckBids=vrai)]
        b.trigger(T[f"t{i}"], f"CORP IA : {cle} possible ?", cond, [
            b.e("BuildingCommand", Unit=bat, ProtoSquad=psq, Count=un, NoCost=faux, Player=moi, BuildingCommandState=etat),
            b.e("CopyInt", IntSource=b.v("Integer", suivant), IntCopy=rot)], [
            b.e("MathInt", FirstInt=essais, MathOperator=moins, SecondInt=un, ResultInt=essais), *act(f"s{i}")],
            conditionnel=True)
        b.trigger(T[f"s{i}"], f"CORP IA : après {cle}",
                  [b.c("CompareInteger", FirstInteger=essais, CompareType=sup, SecondInteger=zero)],
                  act(f"t{suivant}"), conditionnel=True)
    # Améliorations : recherchable (comme le déclencheur « Is it available » du jeu : Obtainable ou Available)
    for j, (cle, u, sq, batiment, fac) in enumerate(recherches):
        tech = b.v("Tech", u)
        b.trigger(T[f"u{j}"], f"CORP IA : {u} recherchable ?", [
            b.c("TechStatus", Player=moi, Tech=tech, TechStatus=obtenable),
            b.c("TechStatus", Player=moi, Tech=tech, TechStatus=disponible)], act(f"v{j}"), conditionnel=True, ou=True)
        c, r = couts_r[j]
        b.trigger(T[f"v{j}"], f"CORP IA : {u} possible ?", [
            b.c("CompareInteger", FirstInteger=fait, CompareType=egal, SecondInteger=zero),
            b.c("CompareCiv", FirstCiv=civ, CompareType=egal, SecondCiv=civs[fac]),
            b.c("ComparePlayerSquadCount", Player=moi, ProtoSquad=b.v("ProtoSquad", sq), CompareType=sup_egal,
                CompareCount=un),
            b.c("CanGetUnits", FilterPlayer=moi, FilterObjectType=b.v("ObjectType", batiment), FoundUnits=liste_bat),
            b.c("CanGetOneUnit", UnitList=liste_bat, ListPosition=hasard, FoundUnit=bat),
            b.c("CompareFloat", FirstFloat=r, CompareType=inf_egal, SecondFloat=reacteurs),
            b.c("CanPayCost", Player=moi, ResourceAmount=c)], [
            b.e("BuildingCommand", Unit=bat, Tech=tech, Count=un, NoCost=faux, Player=moi, BuildingCommandState=etat_r),
            b.e("CopyInt", IntSource=un, IntCopy=fait)], conditionnel=True)
    ops = b.operations().replace('<Add parent="TriggerVars">', '<Add parent="TriggerVars" si="ia_production">') \
                        .replace('<Add parent="Triggers">', '<Add parent="Triggers" si="ia_production">')
    return f"""
  <Patch target="{SCRIPT_IA}">
{ops}  </Patch>"""


def listes_ia(lignes: dict[str, list[tuple[str, str, int]]], vanilla: Path) -> str:
    """Lignes des troupes dans les listes de production de l'IA, au MILIEU de chaque liste.
    L'IA commande la première ligne non satisfaite (skirmishai, déclencheurs 2317 → 131 → 136) et, quand
    tout est satisfait, multiplie les quantités et repart du début : en fin de liste, une troupe n'était
    formée qu'une fois toute l'armée prévue réunie, souvent jamais (population pleine)."""
    out = []
    for f, rows in sorted(lignes.items()):
        tables = ET.parse(vanilla / LISTES_IA[f]).getroot().iter("Table")
        adds = []
        for t in tables:
            milieu = len(t.findall("Row")) // 2
            # insérées au même index : dans l'ordre inverse pour garder l'ordre de conception.json
            adds += [f"""
    <Add parent="Table[@Name='{t.get('Name')}']" position="{milieu}" si="activer_{k}">
      <Row><c>{sq}</c><c>{n}</c></Row>
    </Add>""" for k, sq, n in reversed(rows)]
        out.append(f"""
  <Patch target="{LISTES_IA[f]}">{''.join(adds)}
  </Patch>""")
    return "".join(out)


def fichier_art(vanilla: Path, vis: str) -> Path | None:
    """Fichier d'un modèle : celui du module s'il en fournit un (files/art/…), sinon celui du jeu."""
    rel = Path("art", *vis.replace("\\", "/").split("/"))
    for base in (MOD / "files", vanilla):
        f = base / rel
        if not f.parent.is_dir():
            continue
        c = next((x for x in f.parent.iterdir() if x.name.lower() == f.name.lower()), None)
        if c:
            return c
    return None


def anims_vis(vanilla: Path, vis: str | None) -> set[str]:
    f = fichier_art(vanilla, vis) if vis else None
    return set(re.findall(r'<anim[^>]*type="([^"]+)"', f.read_text("utf-8", "replace"))) if f else set()


def sortie_directe(naissance: dict, anims: set[str]) -> dict:
    """Une unité née dans un bâtiment UNSC en sort par ses animations de naissance (Train, TrainAirlock…), du
    point d'apparition au point de sortie. Sans la première (modèles de créatures et de campagne : Rhino, tireurs,
    milice…), elle restait bloquée dans le bâtiment : elle apparaît alors directement au point de sortie."""
    # anim0 / anim1 seulement : les Spartans du jeu n'ont pas TrainAirlock (anim2) et sortent normalement
    # « directe » : l'animation existe mais son trajet est celui d'un autre bâtiment (marines et ODST au QG : leur
    # Train est calé sur la caserne et les menait dans les murs du QG) → sortie directe d'office
    directe = naissance.get("directe")
    naissance = {k: v for k, v in naissance.items() if k != "directe"}
    manque = directe or [v for k, v in naissance.items() if k in ("anim0", "anim1") and v not in anims]
    if not manque or not naissance.get("endPoint") or naissance.get("spawnpoint") == naissance["endPoint"]:
        return naissance
    n = {k: v for k, v in naissance.items() if not k.startswith("anim")}
    n["spawnpoint"] = n["endPoint"]
    return n


def vis_equipage(vanilla: Path, spec: dict) -> str:
    """Modèle dont les pièces liées à une amélioration (tourelle, canon, mitrailleur, passager du Warthog)
    sont visibles d'office : tous les cas (défaut et améliorations) reprennent celui de l'amélioration donnée.
    Écrit dans files/art/ du module ; renvoie le chemin du modèle pour <Visual>."""
    src = fichier_art(vanilla, spec["source"]).read_text("utf-8")
    tech = spec.get("tech", "").lower()

    def bloc(m: re.Match) -> str:
        logic = m.group(0)
        datas = re.findall(r'<logicdata value="([^"]*)".*?</logicdata>', logic, re.S)
        corps = {v.lower(): x for v, x in zip(datas, re.findall(r'<logicdata value="[^"]*".*?</logicdata>', logic, re.S))}
        if not tech or tech not in corps:
            return logic
        for v, x in corps.items():  # chaque cas (défaut, améliorations 1 et 2) prend les pièces de « tech »
            logic = logic.replace(x, re.sub(r'value="[^"]*"', f'value="{v}"', corps[tech], count=1))
        return logic

    out = re.sub(r'<logic type="Tech">.*?</logic>', bloc, src, flags=re.S)
    # « echanger_os » : [os A, os B] échangés dans les balises (tir, effets) seulement : le Mécha d'All The Units
    # tirait depuis le bras opposé à son arme
    if spec.get("echanger_os"):
        a_, b_ = spec["echanger_os"]
        out = re.sub(r'<tag [^>]*>', lambda m: m.group(0).replace(f'"{a_}"', "\0").replace(f'"{b_}"', f'"{a_}"')
                     .replace("\0", f'"{b_}"'), out)
    # « retirer » : pièces ôtées du modèle principal (tourelle) ; « ajouter » : fixations ajoutées (marine) ;
    # « modele » : modèle qui les reçoit (Default par défaut ; Turret pour les passagers du Warthog de transport)
    defaut = re.search(rf'<model name="{spec.get("modele", "Default")}">.*?</model>', out, re.S)
    corps = defaut.group(0) if defaut else ""
    for nom in spec.get("retirer", []):
        corps, k = re.subn(rf'\s*<attach type="ModelRef" name="{nom}"[^>]*/>', "", corps)
        if not k:
            raise SystemExit(f"{spec['nom']} : pièce « {nom} » absente du modèle")
    if spec.get("ajouter"):
        i = corps.index("<attach ") if "<attach " in corps else corps.index("</component>")
        corps = corps[:i] + "".join(a + "\n      " for a in spec["ajouter"]) + corps[i:]
    if defaut:
        out = out[:defaut.start()] + corps + out[defaut.end():]
    dest = MOD / "files" / "art" / Path(*spec["nom"].replace("\\", "/").split("/"))
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(out, "utf-8")
    return spec["nom"]


ATU_OBJETS_DBID, ATU_ESCOUADES_DBID = 9701, 4601


def atu(objects: dict, squads: dict) -> str:
    """Ajoute à objects/squads les définitions reprises d'All The Units et renvoie les opérations qui les
    ajoutent au jeu (identifiants propres au module : 9701+ objets, 4601+ escouades)."""
    d = MOD / "atu"
    if not (d / "objets.xml").is_file():
        return ""
    ops = {"objects": [], "squads": [], "weapontypes": []}
    for fichier, cible, dico, debut in (("objets.xml", "objects", objects, ATU_OBJETS_DBID),
                                         ("escouades.xml", "squads", squads, ATU_ESCOUADES_DBID)):
        for i, e in enumerate(ET.parse(d / fichier).getroot()):
            e.set("dbid", str(debut + i))
            # textes du mod (anglais seulement, absents du jeu) : les copies du module ont les leurs
            for t in ("DisplayNameID", "RolloverTextID", "RoleTextID", "StatsNameID", "PrereqTextID"):
                for x in e.findall(t):
                    e.remove(x)
            dico[e.get("name").lower()] = e
            ops[cible].append(f'\n    <Add parent=".">{ET.tostring(e, "unicode").strip()}</Add>')
    armes = ET.parse(d / "armes.xml").getroot()
    ops["weapontypes"] = [f'\n    <Add parent=".">{ET.tostring(w, "unicode").strip()}</Add>' for w in armes]
    return "".join(f'\n  <Patch target="data/{c}.xml">{"".join(o)}\n  </Patch>' for c, o in ops.items() if o)


def icones_hud(vanilla: Path, spec: dict, copies_par: dict, amel: dict) -> str:
    """Icônes du HUD (hud_menu_unsc/cov.xml) : bouton de formation et portrait de chaque troupe, icône de ses
    améliorations ; image personnalisée d'All The Units (atu/icones.json) sinon celle de la troupe d'origine."""
    atu_ic = MOD / "atu" / "icones.json"
    atu_ic = {k.lower(): v for k, v in json.loads(atu_ic.read_text("utf-8")).items()} if atu_ic.exists() else {}
    van: dict[str, dict] = {}
    for fac in ("unsc", "cov"):
        hud = (vanilla / f"art/ui/flash/hud/hud_menu/hud_menu_{fac}.xml").read_text("utf-8", "ignore")
        for m in re.finditer(r'<Icon ([^>]*)>([^<]*)<', hud):
            at = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1)))
            ic = van.setdefault(at.get("owner", "").lower(), {})
            if at.get("type") == "unitselection":
                ic.setdefault("selection", m.group(2).strip())
            elif at.get("type") == "uniticon" and at.get("texture"):
                ic.setdefault("texture", at["texture"])
    squads = {(x.get("name") or "").lower(): x for x in ET.parse(vanilla / "data/squads.xml").getroot()}
    atu_sq = MOD / "atu" / "escouades.xml"
    if atu_sq.exists():
        squads.update({(x.get("name") or "").lower(): x for x in ET.parse(atu_sq).getroot()})
    adds: dict[str, list[str]] = {"unsc": [], "cov": []}
    for cle, e in spec["escouades"].items():
        src = e["copie_de"]
        unites = [(u.text or "").strip() for u in squads[src.lower()].findall("Units/Unit")]
        cands = [src, src.removeprefix("atu_")] + unites
        tex = next((ic["texture"] for c in cands for ic in (atu_ic.get(c.lower(), {}), van.get(c.lower(), {}))
                    if ic.get("texture")), None)
        # cercle de sélection au sol (image de hud_decal/decal_sets/hud_selection.gfx) : sans lui, cercle générique
        sel = e.get("selection") or next((ic["selection"] for c in cands for ic in (atu_ic.get(c.lower(), {}), van.get(c.lower(), {}))
                    if ic.get("selection")), None)
        fac = "cov" if e["naissance"].startswith("cov") else "unsc"
        for owner in [e["nom_interne"]] + copies_par.get(cle, []):
            if tex:
                adds[fac].append(f'<Icon type="uniticon" name="{cle}" texture="{tex}" owner="{owner}">-1</Icon>')
            if sel:
                adds[fac].append(f'<Icon type="unitselection" name="{cle}" owner="{owner}">{sel}</Icon>')
        if tex:
            adds[fac] += [f'<Icon type="techicon" name="{t}" texture="{tex}" owner="{t}">-1</Icon>' for t in amel.get(cle, [])]
    return "".join(f"""
  <Patch target="art/ui/flash/hud/hud_menu/hud_menu_{fac}.xml">
    <Add parent=".">
      {(chr(10) + '      ').join(dict.fromkeys(lignes))}
    </Add>
  </Patch>""" for fac, lignes in adds.items() if lignes)


def cercles_selection(vanilla: Path, spec: dict, decal_par: dict) -> str:
    """Cercle de sélection au sol : défini par unité dans hud_decal.xml et hud_decal_cov.xml (forme, taille,
    intensités ; owner = nom de l'objet). Sans entrée, l'unité a un cercle générique. Chaque copie reprend
    les entrées de son unité d'origine, sinon celles de l'unité du jeu « decal » de conception.json."""
    fichiers = ("hud_decal", "hud_decal_cov")
    entrees: dict[str, dict[str, list[str]]] = {}
    for f in fichiers:
        texte = (vanilla / f"art/ui/flash/hud/hud_decal/{f}.xml").read_text("utf-8", "ignore")
        for m in re.finditer(r'<Icon [^>]*owner="([^"]*)"[^>]*>[^<]*</Icon>', texte):
            entrees.setdefault(f, {}).setdefault(m.group(1).lower(), []).append(m.group(0))
    adds: dict[str, list[str]] = {f: [] for f in fichiers}
    for cle, copies in decal_par.items():
        esc = spec["escouades"][cle]
        repli = [esc["copie_de"].removeprefix("atu_"), esc.get("decal")]  # escouade d'origine (même nom que son unité)
        for cop, cands in copies:
            src = next((c for c in [*cands, *repli] if c and any(c.lower() in entrees[f] for f in fichiers)), None)
            if not src:
                raise SystemExit(f"{cle} : pas de cercle de sélection pour {cop} (ajouter « decal » à l'escouade)")
            for f in fichiers:
                adds[f] += [re.sub(r'owner="[^"]*"', f'owner="{cop}"', x) for x in entrees[f].get(src.lower(), [])]
    return "".join(f"""
  <Patch target="art/ui/flash/hud/hud_decal/{f}.xml">
    <Add parent=".">
      {(chr(10) + '      ').join(lignes)}
    </Add>
  </Patch>""" for f, lignes in adds.items() if lignes)


def ecrire_copies(vanilla: Path, objects: dict, modeles: list) -> None:
    """copies.txt : fichiers graphiques des troupes absents des archives de l'escarmouche (modèles de la
    campagne, animations des créatures de certaines cartes). L'installeur les recopie depuis le jeu du joueur :
    sans eux, l'unité est invisible ou sans animation (le Rhino l'était)."""
    from art_deps import Index
    ix = Index(vanilla, MOD / "files")
    tactiques = vanilla / "data" / "tactics"
    lignes, total = [], set()
    for cle, vis, tac in modeles:
        visuels = [vis] if vis else []
        t = tactiques / (tac or "")
        if tac and not t.is_file():  # tactiques reprises d'All The Units
            t = MOD / "files" / "data" / "tactics" / tac
        if tac and t.is_file():  # projectiles des armes : leurs modèles aussi
            for proj in set(re.findall(r"<Projectile>([^<]+)<", t.read_text("utf-8", "replace"))):
                o = objects.get(proj.strip().lower())
                if o is not None and o.findtext("Visual"):
                    visuels.append(o.findtext("Visual"))
        manque = sorted({m for v in visuels for m in ix.manquants("art/" + v.replace("\\", "/").lower())} - total)
        if manque:
            lignes.append(f"# {cle}")
            lignes += manque
            total.update(manque)
    (MOD / "copies.txt").write_text(
        "# Généré par tools/gen_forces_speciales.py : fichiers du jeu recopiés tels quels par l'installeur\n"
        "# (absents des archives chargées en escarmouche)\n" + "\n".join(lignes) + "\n", "utf-8")
    print(f"copies : {len(total)} fichiers graphiques à recopier")


def main() -> int:
    vanilla = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "_vanilla"
    data = vanilla / "data"
    spec = json.loads((MOD / "conception.json").read_text("utf-8"))
    objects = index(data / "objects.xml", "Object")
    modeles: list = []
    tac_ops: list = []
    squads = index(data / "squads.xml", "Squad")
    # Troupes reprises d'All The Units (tools/import_atu.py) : objets et escouades ajoutés au jeu (05-atu.xml),
    # puis utilisables comme les autres (copie_de)
    atu_ops = atu(objects, squads)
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
    t_ameliorer = (texte("AMÉLIORATIONS", "UPGRADES"),
                   texte("Affiche les améliorations des troupes de ce menu, chacune à la place de sa troupe.",
                         "Shows the upgrades of this menu's troops, each in its troop's slot."))
    t_troupes = (texte("TROUPES", "TROOPS"), texte("Revient aux troupes de ce menu.", "Returns to this menu's troops."))

    # --- Escouades -------------------------------------------------------------------------------
    sq_ops, obj_ops, up_ops, reglages, amel = [], [], [], {}, {}
    copies_par: dict[str, list[str]] = {}
    decal_par: dict[str, list[tuple[str, list[str]]]] = {}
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
        if e.get("equipage"):  # modèle avec équipage visible d'office (Warthog de reconnaissance)
            e.setdefault("unite", {})["Visual"] = vis_equipage(vanilla, e["equipage"])
        premier_src = (e.get("unite_source") or src.find("Units/Unit").text).strip().lower()
        birth = sortie_directe(spec["naissances"][e["naissance"]],
                               anims_vis(vanilla, e.get("unite", {}).get("Visual") or objects[premier_src].findtext("Visual")))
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
        # Une copie par unité distincte de l'escouade (Lance d'Élite : Élite + Grognards) ; la première
        # porte le nom de l'escouade, les suivantes <nom>_2, <nom>_3…
        noms_src = list(dict.fromkeys((u.text or "").strip() for u in units))
        if len(noms_src) > 1 and e.get("unite_source"):
            raise SystemExit(f"{cle} : « unite_source » demande une escouade d'une seule unité")
        # « unite_source » : copier une autre unité que celle de l'escouade (variante inutilisée du jeu)
        copies = [(objects[(e.get("unite_source") or noms_src[0]).lower()], new, noms_src[0])]
        copies += [(objects[n.lower()], f"{new}_{j}", n) for j, n in enumerate(noms_src[1:], 2)]
        copies_par[cle] = [c for _, c, _ in copies]
        decal_par[cle] = [(c, [u.get("name"), n]) for u, c, n in copies]
        sq_net = []
        for rang, (unit, cop, nom_src) in enumerate(copies):
            pop_op = ""
            if e.get("pop") and rang == 0:
                if unit.find("Pop") is None:
                    raise SystemExit(f"{cle} : l'unité {unit.get('name')} n'a pas de <Pop>")
                pop_op = f'\n    <Set path="Object{q(cop)}/Pop" attribute="Type">{e["pop"]}</Set>'
            # Les sources viennent souvent de la campagne ou des créatures neutres de la carte : on retire ce qui
            # les rattache à ces rôles (type Creep, drapeaux Rebel / formation instantanée…), on leur donne une
            # laisse de troupe normale (laisse 0 = l'escouade ne va pas au contact) et notre nom.
            net = [f'\n    <Set path="Object{q(cop)}/DisplayNameID">{nom}</Set>' if unit.find("DisplayNameID") is not None
                   else f'\n    <Add parent="Object{q(cop)}"><DisplayNameID>{nom}</DisplayNameID></Add>',
                   f'\n    <Set path="Object{q(cop)}/RolloverTextID">{desc}</Set>' if unit.find("RolloverTextID") is not None else ""]
            # « unite_moins » : éléments ôtés de la copie (points d'arme du Hornet absents du modèle de l'Albatros…)
            for chemin in (e.get("unite_moins", []) if rang == 0 else ()):
                net.append(f'\n    <Remove path="Object{q(cop)}/{chemin}" all="true" optional="true" />')
            for t in UNITE_TYPES_RETIRES + tuple(e.get("types_moins", [])):
                if any((x.text or "").strip() == t for x in unit.findall("ObjectType")):
                    net.append(f'\n    <Remove path="Object{q(cop)}/ObjectType[.=\'{t}\']" all="true" />')
            # Troupe covenante copiée d'une créature (rebelles) : types de la faction (améliorations et pouvoirs
            # covenants, bouclier du Prophète, analyse de l'IA)
            cov_types = ["Covenant", "CanBeProtected"] if e.get("naissance", "").startswith("cov") else []
            for t in e.get("types_plus", []) + cov_types:
                if not any((x.text or "").strip() == t for x in unit.findall("ObjectType")):
                    net.append(f'\n    <Add parent="Object{q(cop)}"><ObjectType>{t}</ObjectType></Add>')
            # « unite » : valeurs de la première unité (le chef pour une lance) ; Pop absente : population
            # d'unité (Type="Unit"), sinon l'escouade ne compterait pas
            for tag, val in (e.get("unite", {}).items() if rang == 0 else ()):
                if unit.find(tag) is not None:
                    net.append(f'\n    <Set path="Object{q(cop)}/{tag}">{val}</Set>')
                else:
                    attr = ' Type="Unit"' if tag == "Pop" else ""
                    net.append(f'\n    <Add parent="Object{q(cop)}"><{tag}{attr}>{val}</{tag}></Add>')
            obj_ops.append(f"""
    <Copy path="Object{q(unit.get('name'))}" set-name="{cop}" set-dbid="{obj_dbid}" />{pop_op}{''.join(net)}""")
            obj_dbid += 1
            # « tactiques » : armes et actions propres (copie modifiée d'un fichier .tactics du jeu)
            tac = e.get("tactiques") if rang == 0 else None
            # Téléporteurs Forerunner (toutes) et ascenseur gravitationnel covenant (troupes covenantes) : les
            # tactiques de campagne et de créatures n'ont pas ces actions → l'unité refusait d'y entrer
            manque = manques_transit(vanilla, tac["source"] if tac else unit.findtext("Tactics"),
                                     e.get("naissance", "").startswith("cov"), unit.findtext("MovementType") == "Air")
            if manque and not tac:
                tac = {"source": unit.findtext("Tactics")}
            if tac:
                fichier = f"{cop}.tactics"
                ops = [f'\n    <Set path="{c}">{v}</Set>' for c, v in tac.get("set", [])]
                ops += [f'\n    <Remove path="{c}" all="true" />' for c in tac.get("remove", [])]
                # actions, règles ; 3e élément : position (« first » : armes et actions avant la Tactic qui les cite,
                # comme dans les fichiers du jeu, sinon la règle ne les trouve pas et l'unité n'attaque pas)
                ops += [f'\n    <Add parent="{c}"{"" if not p else f" position={quoteattr(p[0])}"}>{x}</Add>'
                        for c, x, *p in tac.get("ajouts", [])]
                for k in manque:
                    a, r = TRANSIT[k]
                    ops.append(f'\n    <Add parent="." position="first">{a}</Add>\n    <Add parent="Tactic" position="first">{r}</Add>')
                tac_ops.append(f"""
  <!-- {e['fr'][0]} : tactiques propres, d'après {tac['source']} -->
  <Patch target="data/tactics/{fichier}" source="data/tactics/{tac['source']}">{''.join(ops)}
  </Patch>""")
                obj_ops.append(f'\n    <Set path="Object{q(cop)}/Tactics">{fichier}</Set>')
            vis_dep = e["equipage"]["source"] if e.get("equipage") else e.get("unite", {}).get("Visual")
            modeles.append((cle, (vis_dep if rang == 0 else None) or unit.findtext("Visual"),
                            tac["source"] if tac else unit.findtext("Tactics")))
            if len(copies) > 1:
                sq_net.append(f'\n    <Set path="Squad{q(new)}/Units/Unit[.=\'{nom_src}\']">{cop}</Set>')
        for f in ESCOUADE_DRAPEAUX_RETIRES:
            if any((x.text or "").strip() == f for x in src.findall("Flag")):
                sq_net.append(f'\n    <Remove path="Squad{q(new)}/Flag[.=\'{f}\']" all="true" />')
        laisse = e.get("laisse", LAISSE_MIN)
        for tag, mini in (("LeashDistance", laisse), ("LeashDeadzone", 5)):
            v = src.findtext(tag)
            if v is not None and float(v) < mini:
                sq_net.append(f'\n    <Set path="Squad{q(new)}/{tag}">{mini}</Set>')
        # « escouade_plus » : champs de l'escouade (icône absente d'une escouade de campagne…)
        for tag, val in e.get("escouade_plus", {}).items():
            sq_net.append(f'\n    <Set path="Squad{q(new)}/{tag}">{val}</Set>' if src.find(tag) is not None
                          else f'\n    <Add parent="Squad{q(new)}"><{tag}>{val}</{tag}></Add>')
        if e.get("nombre"):
            sq_net.append(f'\n    <Set path="Squad{q(new)}/Units/Unit" attribute="count">{e["nombre"]}</Set>')
        un = f'\n    <Set path="Squad{q(new)}/Units/Unit">{new}</Set>' if len(copies) == 1 else ""
        sq_ops.append(f"""{un}{''.join(sq_net)}""")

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
            for sub, val, *action in am["effets"]:  # 3e valeur facultative : action visée (WorkRate)
                extra = ' allactions="1"' if sub in ("Damage", "MaximumRange") else ""
                extra = f' action="{action[0]}"' if action else extra
                for cop in copies_par[cle]:
                    effs.append(f'<Effect type="Data" amount="{val}" subtype="{sub}"{extra} relativity="Percent">'
                                f'<Target type="ProtoUnit">{cop}</Target></Effect>')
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
    ia_cmds, ia_effets, ia_lignes, ia_prod, dm_techs = {}, {}, {}, [], {}
    for b in spec["batiments"]:
      # « variantes » : autres modèles du même bâtiment (niveaux du QG) ; un double de menu par modèle
      for rang_b, bat_nom in enumerate([b["batiment"]] + b.get("variantes", [])):
        premier = rang_b == 0
        orig = objects.get(bat_nom.lower())
        if orig is None:
            raise SystemExit(f"bâtiment inconnu : {bat_nom}")
        name = orig.get("name")
        twin, twin_a = f"{name}_fs", f"{name}_fa"  # page des troupes, page de leurs améliorations
        basic = "unsc_basic" if name.lower().startswith("unsc") else "cov_basic"
        did = orig.findtext("DisplayNameID", "").strip()
        titre = b.get("titre", {"fr": "FORCES SPÉCIALES", "en": "SPECIAL FORCES"})
        nom = texte(f"{strings['fr'].get(did, name)} — {titre['fr']}", f"{strings['en'].get(did, name)} — {titre['en']}")
        suffixe = f"_{rang_b + 1}" if b.get("variantes") else ""
        t_open, t_close = f"corp_fs_ouvrir_{b['cle']}{suffixe}", f"corp_fs_fermer_{b['cle']}{suffixe}"
        t_amel, t_retour = f"corp_fs_amel_{b['cle']}{suffixe}", f"corp_fs_retour_{b['cle']}{suffixe}"
        # « ouvreur » : case du bouton d'ouverture dans le menu normal (0 par défaut) ; « deplace » : commande
        # du menu normal que ce bouton remplace, reportée en case 4 du sous-menu (QG : VERROUILLER)
        ouvreur, deplace = b.get("ouvreur", 0), b.get("deplace")
        # Page des troupes : retour en 0, six troupes (1-3, 5-7), page des améliorations en 4 ; page des
        # améliorations : retour aux troupes en 0, chaque amélioration à la case de sa troupe, en 4 la commande
        # déplacée (QG : VERROUILLER) ou la destruction
        cmds = [f'      <Command Type="Research" Position="0">{t_close}</Command>',
                f'      <Command Type="Research" Position="4">{t_amel}</Command>']
        cmds_a = [f'      <Command Type="Research" Position="0">{t_retour}</Command>',
                  f'      <Command Type="{deplace or "Kill"}" Position="4" />']
        troop_adds = []
        for pos, entries in sorted(b["emplacements"].items()):
            if pos not in ("1", "2", "3", "5", "6", "7"):
                raise SystemExit(f"{b['cle']} : emplacement {pos} invalide (1-3, 5-7)")
            for en in entries:
                sq = spec["escouades"][en["escouade"]]["nom_interne"]
                # Une escouade est indisponible tant qu'une technologie ne l'active pas : le jeu active les
                # siennes dans unsc_basic / cov_basic (sinon le bouton reste grisé, même conditions remplies).
                # Escouade d'un leader : activée par la technologie du leader seulement (l'IA, qui la forme
                # depuis le bâtiment de base, reste ainsi limitée aux troupes de son leader).
                activer = (f'<Effect type="Data" amount="1" subtype="Enable" relativity="Absolute">'
                           f'<Target type="ProtoSquad">{sq}</Target></Effect>')
                porteur = en.get("leader") or basic
                if premier and activer not in var_ops.get(porteur, []):
                    var_ops.setdefault(porteur, []).insert(0, activer)
                # IA (PLAN A-05) : commande cachée sur le bâtiment de base, désactivée pour tous, activée par
                # corp_ia_<faction> que le script de l'IA d'escarmouche active pour ses joueurs.
                faction = "unsc" if basic == "unsc_basic" else "cov"
                esc = spec["escouades"][en["escouade"]]
                vise = esc.get("ia", 1 if esc.get("pop") else 2)
                if vise:
                    ia_cmds.setdefault(name, []).append((en["escouade"], f'<Command Type="TrainSquad" Position="{pos}">{sq}</Command>'))
                    ce = (f'<Effect type="Data" amount="{{a}}" subtype="CommandEnable" commandType="TrainSquad" '
                          f'CommandData="{sq}" relativity="Absolute"><Target type="ProtoUnit">{name}</Target></Effect>')
                    var_ops.setdefault(basic, []).append(ce.format(a=0))
                    ia_effets.setdefault(faction, []).append(ce.format(a=1))
                ups = amel.get(en["escouade"], [])
                if vise:
                    # améliorations de la troupe : recherche cachée sur le même bâtiment, pour l'IA seulement
                    for u in ups:
                        ia_cmds[name].append((en["escouade"], f'<Command Type="Research" Position="{pos}">{u}</Command>'))
                        cr = (f'<Effect type="Data" amount="{{a}}" subtype="CommandEnable" commandType="Research" '
                              f'CommandData="{u}" relativity="Absolute"><Target type="ProtoUnit">{name}</Target></Effect>')
                        var_ops[basic].append(cr.format(a=0))
                        ia_effets[faction].append(cr.format(a=1))
                    if premier:  # QG : n'importe lequel de ses niveaux (type d'objet commun)
                        ia_lignes.setdefault(faction, []).append((en["escouade"], sq, vise))
                        ia_prod.append((en["escouade"], sq, b.get("type_ia", name), vise, en.get("leader"), faction, ups))
                for u in ups:
                    if u not in dm_techs.setdefault(faction, []):
                        dm_techs[faction].append(u)
                # améliorations : à la case de la troupe, sur la page des améliorations
                tc = [f'      <Command Type="TrainSquad" Position="{pos}">{sq}</Command>']
                ta = [f'      <Command Type="Research" Position="{pos}">{u}</Command>' for u in ups]
                # une case par troupe dans les réglages (§4.2 : disponibilité des unités)
                troop_adds.append(f"""
    <Add parent="Object{q(twin)}" si="activer_{en['escouade']}">
{chr(10).join(tc)}
    </Add>""" + (f"""
    <Add parent="Object{q(twin_a)}" si="activer_{en['escouade']}">
{chr(10).join(ta)}
    </Add>""" if ta else ""))
                if en.get("leader"):
                    if en["leader"].lower() not in techs:
                        raise SystemExit(f"technologie de leader inconnue : {en['leader']}")
                    for ctype, data, cible in [("TrainSquad", sq, twin)] + [("Research", u, twin_a) for u in ups]:
                        eff = (f'<Effect type="Data" amount="{{a}}" subtype="CommandEnable" commandType="{ctype}" '
                               f'CommandData="{data}" relativity="Absolute"><Target type="ProtoUnit">{cible}</Target></Effect>')
                        var_ops.setdefault(basic, []).append(eff.format(a=0))
                        var_ops.setdefault(en["leader"], []).append(eff.format(a=1))
        b_ops.append(f"""
    <!-- {strings['fr'].get(did, name)} ({name}) -->
    <Copy path="Object{q(name)}" set-name="{twin}" set-dbid="{obj_dbid}" />
    <Set path="Object{q(twin)}/DisplayNameID">{nom}</Set>
    <Remove path="Object{q(twin)}/Command" all="true" />
    <Add parent="Object{q(twin)}" position="first">
{chr(10).join(cmds)}
    </Add>
    <Copy path="Object{q(twin)}" set-name="{twin_a}" set-dbid="{obj_dbid + 1}" />
    <Remove path="Object{q(twin_a)}/Command" all="true" />
    <Add parent="Object{q(twin_a)}" position="first">
{chr(10).join(cmds_a)}
    </Add>{''.join(troop_adds)}
    <Add parent="Object{q(name)}" position="first">
      <Command Type="Research" Position="{ouvreur}">{t_open}</Command>
    </Add>""" + (f"""
    <Remove path="Object{q(name)}/Command[@Type='{deplace}']" all="true" />""" if deplace else "") + "".join(f"""
    <Add parent="Object{q(name)}" si="activer_{k}"><!-- IA seulement (cachée : CommandEnable 0) -->
      {c}
    </Add>""" for k, c in ia_cmds.get(name, [])))
        obj_dbid += 2
        ouvrir = (texte(titre["fr"], titre["en"]), texte(*titre["aide"])) if "aide" in titre else t_ouvrir
        for tname, target, (n, r) in ((t_open, twin, ouvrir), (t_close, name, t_fermer), (t_amel, twin_a, t_ameliorer),
                                      (t_retour, twin, t_troupes)):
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

    ia_techs = []
    for faction, effs in ia_effets.items():
        ia_techs.append(f"""      <Tech name="corp_ia_{faction}" type="Normal">
        <DBID>{tech_dbid}</DBID>
        <ResearchPoints>0</ResearchPoints>
        <Status>OBTAINABLE</Status>
        <Effects>
          {(chr(10) + '          ').join(effs)}
        </Effects>
      </Tech>""")
        tech_dbid += 1
    reglages["ia_production"] = {"type": "bool", "defaut": True, "description":
                                 "IA : formation directe des troupes du mod (en plus de ses listes de production)"}
    reglages["ia_debut"] = {"type": "int", "defaut": 300, "min": 0, "max": 1800,
                            "description": "IA : délai avant sa première troupe du mod (secondes)"}
    reglages["ia_intervalle"] = {"type": "int", "defaut": 30, "min": 10, "max": 300,
                                 "description": "IA : intervalle entre deux commandes de troupes du mod (secondes)"}
    dm_patch = match_a_mort(vanilla, dm_techs)
    ia_patch = (script_ia(vanilla, sorted(ia_effets)) + listes_ia(ia_lignes, vanilla)
                + production_ia(vanilla, ia_prod, leaders))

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
    <!-- IA (PLAN A-05) : troupes spéciales formables depuis le bâtiment de base, pour l'IA seulement -->
    <Add parent=".">
{chr(10).join(ia_techs)}
    </Add>
  </Patch>
</Patches>
""", "utf-8")
    (pdir / "05-atu.xml").write_text(HEADER + "<!-- Définitions reprises du mod All The Units (tools/import_atu.py) -->\n"
                                     "<Patches>" + atu_ops + "\n</Patches>\n", "utf-8")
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
    (pdir / "40-ia.xml").write_text(HEADER + f"""<!--
IA d'escarmouche (PLAN A-05) : au démarrage, le script de l'IA active corp_ia_unsc et corp_ia_cov pour son
joueur (les troupes spéciales deviennent formables depuis ses bâtiments de base, celles d'un leader seulement
avec ce leader) ; chaque liste de production de sa faction les reçoit au milieu (sinon presque jamais formées).
-->
<Patches>{ia_patch}{dm_patch}
</Patches>
""", "utf-8")
    (pdir / "15-icones.xml").write_text(HEADER + "<Patches>" + icones_hud(vanilla, spec, copies_par, amel)
                                       + cercles_selection(vanilla, spec, decal_par)
                                       + "\n</Patches>\n", "utf-8")
    if tac_ops:
        (pdir / "25-tactiques.xml").write_text(HEADER + "<Patches>" + "".join(tac_ops) + "\n</Patches>\n", "utf-8")
    ecrire_copies(vanilla, objects, modeles)
    (MOD / "textes.json").write_text(json.dumps(textes, indent=1, ensure_ascii=False) + "\n", "utf-8")
    mj = json.loads((MOD / "module.json").read_text("utf-8"))
    mj["reglages"] = reglages
    (MOD / "module.json").write_text(json.dumps(mj, indent=2, ensure_ascii=False) + "\n", "utf-8")
    print(f"{len(spec['batiments'])} bâtiments, {len(spec['escouades'])} escouades, {len(textes)} textes -> {MOD}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
