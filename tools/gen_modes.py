"""Génère les modes de jeu du module conditions-victoire (PLAN G-10) : modules/conditions-victoire/patches/10-modes.xml.

Usage : python tools/gen_modes.py [_vanilla]

Chaque mode = une entrée de gamemodes.xml (proposée par le salon) + des scripts dérivés de ceux de l'escarmouche
standard, auxquels on AJOUTE des déclencheurs (les règles d'origine restent : la destruction totale fait toujours
perdre). Les déclencheurs sont écrits avec hwtools.triggers, d'après les signatures relevées dans les scripts du jeu.

  ANÉANTISSEMENT (guerre d'usure) — script de joueur : chaque seconde, les escouades militaires disparues depuis la
      seconde précédente sont décomptées des renforts du joueur ({{renforts}} au départ, affichés en haut de l'écran).
      À zéro : défaite.
  ROI DE LA COLLINE — script du monde : zone au centre des bases de départ ({{colline_rayon}} m). Chaque équipe a
      un chrono ({{colline_secondes}} s) qui ne tourne que lorsqu'elle seule a des unités au sol dans la zone.
      Chrono à zéro : l'équipe gagne, l'autre perd.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hwtools.triggers import Bloc, signatures  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MOD = ROOT / "modules" / "conditions-victoire"
TS = "data/triggerscripts"
HEADER = "<!-- Généré par tools/gen_modes.py : ne pas modifier à la main -->\n"


def usure(b: Bloc) -> None:
    moi = 0  # variable 0 du script de joueur : le joueur (fournie par le jeu)
    renforts = b.v("Integer", "{{renforts}}", "Renforts")
    avant, maintenant, partis = b.v("SquadList"), b.v("SquadList"), b.v("SquadList")
    pertes = b.v("Integer")
    militaire = b.v("ObjectType", "Military")
    moins = b.v("MathOperator", "Subtract")
    inf_egal, sup_egal = b.v("Operator", "LessThanOrEqualTo"), b.v("Operator", "GreaterThanOrEqualTo")
    zero = b.v("Integer", 0)
    seconde, deux = b.v("Time", 1000), b.v("Time", 2000)
    texte, etiquette = b.v("String"), b.v("String", "RENFORTS")
    en_jeu, battu = b.v("PlayerState", "Playing"), b.v("PlayerState", "Defeated")
    vrai = b.v("Bool", True)
    couleur = b.v("Color", "252,252,252")
    x1, x2, y = b.v("Float", 585), b.v("Float", 595), b.v("Float", 27)
    idx1, idx2 = b.v("MessageIndex", 1), b.v("MessageIndex", 2)
    droite, gauche, point = b.v("MessageJustify", 2), b.v("MessageJustify", 0), b.v("MessagePoint", 12)
    msg_debut, msg_fin, duree = b.v("LocStringID", 60204), b.v("LocStringID", 60205), b.v("Time", 10000)

    prochain, plus = b.v("Time"), b.v("MathOperator", "Add")
    t_init, t_tick, t_test = b.id_trigger(), b.id_trigger(), b.id_trigger()
    v_tick, v_test = b.v("Trigger", t_tick), b.v("Trigger", t_test)

    def afficher():
        return [b.e("AsString", Int=renforts, String=texte),
                b.e("UserMessage", Player=moi, String=texte, MessageIndex=idx2, XPos=x2, YPos=y, MessageJustify=gauche,
                    MessagePoint=point, Color=couleur, Enabled=vrai)]

    b.trigger(t_init, "Usure : départ", [b.c("TriggerActiveTime", CompareType=sup_egal, CompareTime=deux)], [
        b.e("GetSquads", FilterPlayer=moi, FilterObjectType=militaire, FoundSquads=avant),
        b.e("UserMessage", Player=moi, String=etiquette, MessageIndex=idx1, XPos=x1, YPos=y, MessageJustify=droite,
            MessagePoint=point, Color=couleur, Enabled=vrai),
        *afficher(),
        b.e("ShowMessage", Player=moi, Message=msg_debut, duration=duree),
        b.e("GetGameTime", ResultTime=prochain),
        b.e("TriggerActivate", Trigger=v_tick)], actif=True)
    # Boucle d'une seconde comme celles du jeu (GameTimeReached + MathTime, le déclencheur se réactive)
    b.trigger(t_tick, "Usure : décompte des pertes", [
        b.c("GameTimeReached", TestTime=prochain),
        b.c("PlayerInState", Player=moi, PlayerState=en_jeu)], [
        b.e("MathTime", FirstTime=prochain, MathOperator=plus, SecondTime=seconde, ResultTime=prochain),
        b.e("GetSquads", FilterPlayer=moi, FilterObjectType=militaire, FoundSquads=maintenant),
        b.e("SquadListDiff", ListA=avant, ListB=maintenant, OnlyInA=partis),
        b.e("SquadListGetSize", SquadList=partis, Size=pertes),
        b.e("MathInt", FirstInt=renforts, MathOperator=moins, SecondInt=pertes, ResultInt=renforts),
        b.e("CopySquadList", SquadListSource=maintenant, SquadListCopy=avant),
        *afficher(),
        b.e("TriggerActivate", Trigger=v_test),
        b.e("TriggerActivate", Trigger=v_tick)])
    b.trigger(t_test, "Usure : plus de renforts", [
        b.c("CompareInteger", FirstInteger=renforts, CompareType=inf_egal, SecondInteger=zero)], [
        b.e("ShowMessage", Player=moi, Message=msg_fin, duration=duree),
        b.e("SetPlayerState", Player=moi, PlayerState=battu)], conditionnel=True)


def colline(b: Bloc) -> None:
    eq1, eq2 = b.v("Team", 1), b.v("Team", 2)
    j1, j2, tous = b.v("PlayerList"), b.v("PlayerList"), b.v("PlayerList")
    faux, vrai = b.v("Bool", False), b.v("Bool", True)
    en_jeu, battu, gagne = b.v("PlayerState", "Playing"), b.v("PlayerState", "Defeated"), b.v("PlayerState", "Won")
    bases, zone = b.v("UnitList"), b.v("Vector")
    type_base, militaire = b.v("ObjectType", "MainBaseBuilding"), b.v("ObjectType", "Military")
    rayon = b.v("Float", "{{colline_rayon}}")
    duree = b.v("Time", "{{colline_secondes}}000")
    prochain, plus = b.v("Time"), b.v("MathOperator", "Add")
    zero_t = b.v("Time", 0)
    chrono1, chrono2 = b.v("Integer"), b.v("Integer")
    lib1, lib2 = b.v("LocStringID", 60207), b.v("LocStringID", 60208)
    msg, msg_duree = b.v("LocStringID", 60206), b.v("Time", 12000)
    sup_egal = b.v("Operator", "GreaterThanOrEqualTo")
    seconde, trois = b.v("Time", 1000), b.v("Time", 3000)
    it_vue, it_perd, it_gagne = b.v("Iterator"), b.v("Iterator"), b.v("Iterator")
    p_vue, p_perd, p_gagne = b.v("Player"), b.v("Player"), b.v("Player")
    vue = b.v("Float", "{{colline_rayon}}")

    ids = {k: b.id_trigger() for k in ("init", "vue", "tick", "eq1", "eq2", "fin1", "fin2", "perd", "gagne")}
    tv = {k: b.v("Trigger", i) for k, i in ids.items()}

    def chrono(sortie, libelle):
        return [b.e("TimerCreate", CountUp=faux, StartTime=duree, StopTime=zero_t, Label=libelle, PlayerList=tous,
                    TimerID=sortie),
                b.e("TimerSetPaused", TimerID=sortie, Paused=vrai)]

    b.trigger(ids["init"], "Colline : départ", [b.c("TriggerActiveTime", CompareType=sup_egal, CompareTime=trois)], [
        b.e("GetTeamPlayers", Team=eq1, PlayerList=j1),
        b.e("GetTeamPlayers", Team=eq2, PlayerList=j2),
        b.e("GetPlayers", IncludeGaia=faux, PlayerState=en_jeu, PlayerList=tous),
        b.e("GetUnits", FilterObjectType=type_base, FoundUnits=bases),
        b.e("GetMeanLocation", UnitList=bases, MeanLocation=zone),
        *chrono(chrono1, lib1), *chrono(chrono2, lib2),
        b.e("ShowMessage", PlayerList=tous, Message=msg, duration=msg_duree),
        b.e("IteratorPlayerList", PlayerList=tous, InitializedIterator=it_vue),
        b.e("GetGameTime", ResultTime=prochain),
        b.e("TriggerActivate", Trigger=tv["vue"]),
        b.e("TriggerActivate", Trigger=tv["tick"]),
        b.e("TriggerActivate", Trigger=tv["fin1"]),
        b.e("TriggerActivate", Trigger=tv["fin2"])], actif=True)
    # La zone est révélée à chaque joueur
    b.trigger(ids["vue"], "Colline : zone visible", [b.c("NextPlayer", PlayerIterator=it_vue, NextPlayer=p_vue)], [
        b.e("Revealer", Owner=p_vue, Location=zone, LOS=vue),
        b.e("TriggerActivate", Trigger=tv["vue"])], conditionnel=True)
    b.trigger(ids["tick"], "Colline : chaque seconde", [b.c("GameTimeReached", TestTime=prochain)], [
        b.e("MathTime", FirstTime=prochain, MathOperator=plus, SecondTime=seconde, ResultTime=prochain),
        b.e("TriggerActivate", Trigger=tv["eq1"]),
        b.e("TriggerActivate", Trigger=tv["eq2"]),
        b.e("TriggerActivate", Trigger=tv["tick"])])

    def present(joueurs, invert=False):
        return b.c("CanGetSquads", invert=invert, FilterPlayerList=joueurs, FilterLocation=zone, FilterRadius=rayon,
                   FilterObjectType=militaire, IgnoreAirUnits=vrai)

    for k, mien, autre, ch in (("eq1", j1, j2, chrono1), ("eq2", j2, j1, chrono2)):
        b.trigger(ids[k], f"Colline : contrôle {k}", [present(mien), present(autre, invert=True)],
                  [b.e("TimerSetPaused", TimerID=ch, Paused=faux)],
                  [b.e("TimerSetPaused", TimerID=ch, Paused=vrai)], conditionnel=True)
    for k, ch, gagnants, perdants, autre in (("fin1", chrono1, j1, j2, "fin2"), ("fin2", chrono2, j2, j1, "fin1")):
        b.trigger(ids[k], f"Colline : victoire {k}", [b.c("TimerIsDone", TimerID=ch)], [
            b.e("TriggerDeactivate", Trigger=tv["tick"]),
            b.e("TriggerDeactivate", Trigger=tv[autre]),
            b.e("IteratorPlayerList", PlayerList=perdants, InitializedIterator=it_perd),
            b.e("IteratorPlayerList", PlayerList=gagnants, InitializedIterator=it_gagne),
            b.e("TriggerActivate", Trigger=tv["perd"]),
            b.e("TriggerActivate", Trigger=tv["gagne"])])
    b.trigger(ids["perd"], "Colline : perdants", [b.c("NextPlayer", PlayerIterator=it_perd, NextPlayer=p_perd)], [
        b.e("SetPlayerState", Player=p_perd, PlayerState=battu),
        b.e("TriggerActivate", Trigger=tv["perd"])], conditionnel=True)
    b.trigger(ids["gagne"], "Colline : gagnants", [b.c("NextPlayer", PlayerIterator=it_gagne, NextPlayer=p_gagne)], [
        b.e("SetPlayerState", Player=p_gagne, PlayerState=gagne),
        b.e("TriggerActivate", Trigger=tv["gagne"])], conditionnel=True)


def mode(nom: str, joueur: str, monde: str, titre: int, desc: int, si: str) -> str:
    return f"""    <Add parent="." si="{si}">
      <GameMode>
        <Name>{nom}</Name>
        <WorldScript>{monde}</WorldScript>
        <PlayerScript>{joueur}</PlayerScript>
        <Tech />
        <DisplayNameID>{titre}</DisplayNameID>
        <DescriptionID>{desc}</DescriptionID>
        <LongDescriptionID>{desc}</LongDescriptionID>
        <NPC />
      </GameMode>
    </Add>
"""


def main() -> int:
    vanilla = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "_vanilla"
    sigs = signatures(vanilla / TS)
    joueur, monde = vanilla / TS / "skirmishplayer.triggerscript", vanilla / TS / "skirmishworld.triggerscript"

    b_usure = Bloc(joueur, sigs)
    usure(b_usure)
    b_colline = Bloc(monde, sigs)
    colline(b_colline)

    out = HEADER + """<!--
Conditions de victoire (cahier des charges §4.2, PLAN G-10) : modes ajoutés à gamemodes.xml, proposés par le salon
avec les autres (il les énumère tous, 19 au plus). Scripts créés depuis ceux de l'escarmouche standard
(<Patch source=…>) + déclencheurs ajoutés. Voir tools/gen_modes.py.
-->
<Patches>
  <Patch target="data/gamemodes.xml">
""" + mode("CorpAttrition", "CorpAttritionPlayer.triggerscript", "SkirmishWorld.triggerscript", 60200, 60201, "aneantissement") \
        + mode("CorpKingOfTheHill", "SkirmishPlayer.triggerscript", "CorpHillWorld.triggerscript", 60202, 60203, "roi_colline") + """  </Patch>

  <!-- ANÉANTISSEMENT : guerre d'usure -->
  <Patch target="data/triggerscripts/corpattritionplayer.triggerscript" source="data/triggerscripts/skirmishplayer.triggerscript" si="aneantissement">
    <Set path="." attribute="Name">CorpAttritionPlayer.triggerscript</Set>
""" + b_usure.operations() + """  </Patch>

  <!-- ROI DE LA COLLINE -->
  <Patch target="data/triggerscripts/corphillworld.triggerscript" source="data/triggerscripts/skirmishworld.triggerscript" si="roi_colline">
    <Set path="." attribute="Name">CorpHillWorld.triggerscript</Set>
""" + b_colline.operations() + """  </Patch>
</Patches>
"""
    (MOD / "patches" / "10-modes.xml").write_text(out, "utf-8")
    print(f"modes écrits -> {MOD / 'patches' / '10-modes.xml'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
