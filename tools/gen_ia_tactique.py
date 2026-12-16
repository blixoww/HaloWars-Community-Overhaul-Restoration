"""Génère les patches de déclencheurs du module ia-tactique dans le script de l'IA (SkirmishAI_raw_) :

  - 40-coordination.xml (PLAN A-03, attaques coordonnées entre IA alliées) ;
  - 50-heros.xml (PLAN A-11, repli des héros affaiblis).
"""
from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "tools"))
from hwtools.triggers import Bloc, signatures  # noqa: E402

SCRIPT_IA = "data/triggerscripts/skirmishai_raw_.triggerscript"
PATCHES = RACINE / "modules/ia-tactique/patches"
CREEPS = 15883     # liste des joueurs « créatures » (déclencheur 2018)
BASE = 519         # MyBaseLocation (déclencheurs 93 et 581 ; T601 y renvoie les ouvriers)
# Identifiants au-delà de gen_modes (marge 200) et de forces-speciales (400, plus de 1 200 variables) ;
# chaque bloc d'ici en utilise moins de 100.
MARGES = {"coordination": 3000, "heros": 3100}

COORDINATION = """PLAN A-03 : attaques coordonnées entre IA alliées.
Le script de l'IA ne coordonne pas les IA d'une même équipe : chacune choisit ses cibles seule (les échanges avec
un allié ne visent qu'un humain : fusées, messages). Toutes les {{coordination_intervalle}} s, une IA qui a au
moins un allié en jeu multiplie la valeur des cibles du premier adversaire encore en jeu (créatures neutres
exclues) par AISetPlayerAssetModifier, l'effet que le jeu emploie pour ses attaques éclair (déclencheur 2518).
Les IA d'une équipe voient la même liste d'adversaires, dans le même ordre : elles visent le même joueur, puis
le suivant quand il est éliminé. Sans allié (chacun pour soi), rien ne change. Les autres adversaires gardent
leur multiplicateur (celui de l'attaque éclair du jeu n'est pas écrasé)."""

HEROS = """PLAN A-11 : l'IA protège ses héros.
Le jeu n'en fait rien : un Spartan, l'Arbiter ou le Chef Brute reste dans sa mission jusqu'à sa mort. Toutes les
3 s, chaque escouade de type Hero de l'IA (héros du mod compris) dont la vie tombe sous {{repli_seuil}} (part de
ses points de vie) est retirée de sa mission (AIRemoveFromMissions, comme pour les missions terminées,
déclencheur 1338) et renvoyée à sa base (MyBaseLocation, déplacement simple, comme les ouvriers au
déclencheur 601). Tant qu'il reste sous le seuil, l'ordre est renouvelé : le décideur ne peut pas le renvoyer
au front ; il défend la base s'il y est attaqué."""


def ecrire(nom: str, doc: str, b: Bloc, si: str) -> None:
    ops = b.operations().replace('<Add parent="TriggerVars">', f'<Add parent="TriggerVars" si="{si}">')
    ops = ops.replace('<Add parent="Triggers">', f'<Add parent="Triggers" si="{si}">')
    (PATCHES / nom).write_text(
        f"<!-- Généré par tools/gen_ia_tactique.py : ne pas modifier à la main -->\n<!--\n{doc}\n-->\n<Patches>\n"
        f'  <Patch target="{SCRIPT_IA}">\n{ops}  </Patch>\n</Patches>\n', "utf-8", newline="\n")


def coordination(b: Bloc, moi: int) -> None:
    faux = b.v("Bool", False)
    joue = b.v("PlayerState", "Playing")
    allies, ennemis, cible, nb = b.v("PlayerList"), b.v("PlayerList"), b.v("Player"), b.v("Integer")
    prochain = b.v("Time")
    T = {k: b.id_trigger() for k in ("init", "tick", "choix")}
    act = lambda k: b.e("TriggerActivate", Trigger=b.v("Trigger", T[k]))  # noqa: E731
    b.trigger(T["init"], "CORP IA : cible commune, départ", [], [
        b.e("GetGameTime", DeltaTime=b.v("Time", "{{coordination_intervalle}}000"), ResultTime=prochain),
        act("tick")], actif=True)
    b.trigger(T["tick"], "CORP IA : cible commune, choix", [b.c("GameTimeReached", TestTime=prochain)], [
        b.e("GetGameTime", DeltaTime=b.v("Time", "{{coordination_intervalle}}000"), ResultTime=prochain),
        b.e("GetPlayers2", PlayerList=allies, IncludeGaia=faux, IncludeSelf=faux, TestPlayer=moi,
            RelationType=b.v("Diplomacy", "Ally"), PlayerState=joue),
        b.e("PlayerListGetSize", PlayerList=allies, Size=nb),
        b.e("GetPlayers2", PlayerList=ennemis, IncludeGaia=faux, IncludeSelf=faux, TestPlayer=moi,
            RelationType=b.v("Diplomacy", "Enemy"), PlayerState=joue),
        b.e("PlayerListRemove", SourceList=ennemis, RemovePlayerList=CREEPS, RemoveAll=faux),
        act("choix"), act("tick")])
    b.trigger(T["choix"], "CORP IA : cible commune, application", [
        b.c("CompareInteger", FirstInteger=nb, CompareType=b.v("Operator", "GreaterThan"),
            SecondInteger=b.v("Integer", 0)),
        b.c("CanGetOnePlayer", PlayerList=ennemis, ListPosition=b.v("ListPosition", "First"), FoundPlayer=cible)], [
        b.e("AISetPlayerAssetModifier", ModifyPlayer=cible, Modifier=b.v("Float", "{{priorite_cible_commune}}"),
            Player=moi)], conditionnel=True)


def heros(b: Bloc, moi: int) -> None:
    pas, prochain = b.v("Time", 3000), b.v("Time")
    liste, it, h, pv, seul = b.v("SquadList"), b.v("Iterator"), b.v("Squad"), b.v("Float"), b.v("SquadList")
    faux, vrai = b.v("Bool", False), b.v("Bool", True)
    T = {k: b.id_trigger() for k in ("init", "tick", "liste", "suivant", "test")}
    act = lambda k: b.e("TriggerActivate", Trigger=b.v("Trigger", T[k]))  # noqa: E731
    b.trigger(T["init"], "CORP IA : repli des héros, départ", [], [
        b.e("GetGameTime", DeltaTime=pas, ResultTime=prochain), act("tick")], actif=True)
    b.trigger(T["tick"], "CORP IA : repli des héros, tour", [b.c("GameTimeReached", TestTime=prochain)], [
        b.e("GetGameTime", DeltaTime=pas, ResultTime=prochain), act("liste"), act("tick")])
    b.trigger(T["liste"], "CORP IA : repli des héros, liste", [
        b.c("CanGetSquads", FilterPlayer=moi, FilterObjectType=b.v("ObjectType", "Hero"), FoundSquads=liste)], [
        b.e("IteratorSquadList", SquadList=liste, InitializedIterator=it), act("suivant")], conditionnel=True)
    b.trigger(T["suivant"], "CORP IA : repli des héros, suivant", [b.c("NextSquad", SquadIterator=it, NextSquad=h)], [
        b.e("GetHealth", Squad=h, HitpointsPercent=pv), act("test"), act("suivant")], conditionnel=True)
    b.trigger(T["test"], "CORP IA : repli des héros, affaibli ?", [
        b.c("ComparePercent", FirstPercent=pv, CompareType=b.v("Operator", "LessThan"),
            SecondPercent=b.v("Float", "{{repli_seuil}}"))], [
        b.e("SquadListAdd", AddSquad=h, DestList=seul, ClearExisting=vrai),
        b.e("AIRemoveFromMissions", SquadList=seul),
        b.e("Move", Squad=h, TargetLocation=BASE, AttackMove=faux, QueueOrder=faux)], conditionnel=True)


def main() -> int:
    vanilla = RACINE / "_vanilla"
    script = vanilla / SCRIPT_IA
    root = ET.parse(script).getroot()
    noms = {v.get("Name"): int(v.get("ID")) for v in root.find("TriggerVars") if v.get("Name")}
    moi = noms["MyPlayer"]
    assert noms["creeps"] == CREEPS and noms["MyBaseLocation"] == BASE
    sigs = signatures(vanilla / "data/triggerscripts")
    for nom, doc, f, si in (("40-coordination.xml", COORDINATION, coordination, "coordination"),
                            ("50-heros.xml", HEROS, heros, "repli_heros")):
        b = Bloc(script, sigs, marge=MARGES[si if si == "coordination" else "heros"])
        f(b, moi)
        ecrire(nom, doc, b, si)
        print(f"{nom} : déclencheurs {b.trig - len(b.triggers)}-{b.trig - 1}, variables jusqu'à {b.var - 1}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
