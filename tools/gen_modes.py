"""Génère les modes de jeu du module conditions-victoire (PLAN G-10) : modules/conditions-victoire/patches/10-modes.xml.

Usage : python tools/gen_modes.py [_vanilla]

Chaque mode = une entrée de gamemodes.xml (proposée par le salon) + des scripts dérivés de ceux de l'escarmouche
standard, auxquels on AJOUTE des déclencheurs (les règles d'origine restent : la destruction totale fait toujours
perdre). Les déclencheurs sont écrits avec hwtools.triggers, d'après les signatures relevées dans les scripts du jeu.

  ANÉANTISSEMENT (guerre d'usure) — script de joueur : chaque seconde, les escouades militaires disparues depuis la
      seconde précédente sont décomptées des renforts du joueur ({{renforts}} au départ, affichés en haut de l'écran).
      À zéro : défaite. Un marqueur invisible (corp_usure_marqueur) signale le mode au script de l'IA.
  ROI DE LA COLLINE — script du monde : zone au centre des bases de départ ({{colline_rayon}} m), révélée à tous,
      marquée par une flèche (corp_colline_fleche) et une icône de minicarte dont la couleur suit l'état de la zone
      (libre, équipe 1, équipe 2, contestée). Chaque équipe a un chrono ({{colline_secondes}} s) qui ne tourne que
      lorsqu'elle seule a des unités au sol dans la zone. Chrono à zéro : l'équipe gagne, l'autre perd.
  IA (skirmishai.triggerscript) — chaque IA cherche ces marqueurs au début de la partie :
      colline : toutes les 15 s, si la zone est vide ou tenue par l'ennemi (sinon toutes les 45 s, pour la garder),
          elle demande à son décideur une mission sur la zone, par le mécanisme du jeu (SpecialMission =
          « CreateMissionAtLocation », comme le mode drapeau) : le décideur y envoie ses réserves ;
      usure : elle lance ses attaques deux fois moins vite (DecreasePerSecond × 0,5) : elle attend un meilleur
          rapport de force avant d'engager ses escouades.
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

# Objets du module (identifiants 9980 et plus ; forces-speciales utilise 9901 et suivants)
FLECHE, ICONE, MARQUEUR = "corp_colline_fleche", "corp_colline_icone", "corp_usure_marqueur"

# Variables du script compilé de l'IA (skirmishai.triggerscript ; les noms ne sont que dans skirmishai_raw_,
# dont les identifiants diffèrent) : relevées d'après leurs usages (déclencheurs 32, 2519, 2824, 2833, 2953).
IA_JOUEUR = 7               # MyPlayer
IA_MISSION_SPECIALE = 2588  # SpecialMission (String)
IA_PAS_DE_MISSION = 2587    # « NotSet »
IA_MISSION_LIEU = 3192      # « CreateMissionAtLocation »
IA_LIEU_MISSION = 3194      # SpecialTargetLocation
IA_MISSIONS_DECIDEUR = 3213 # NumDeciderMissions
IA_DECROISSANCE = 226       # DecreasePerSecond (seuil de lancement des attaques)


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
    bases, lieu_base = b.v("UnitList"), b.v("Vector")
    type_base, marqueur = b.v("ObjectType", "MainBaseBuilding"), b.v("ProtoObject", MARQUEUR)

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
        # Marqueur invisible à la base du joueur : il signale le mode au script de l'IA
        b.e("GetUnits", FilterPlayer=moi, FilterObjectType=type_base, FoundUnits=bases),
        b.e("GetMeanLocation", UnitList=bases, MeanLocation=lieu_base),
        b.e("CreateObject", ProtoObject=marqueur, Player=moi, Location=lieu_base),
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
    sup_egal, egal, different = (b.v("Operator", "GreaterThanOrEqualTo"), b.v("Operator", "EqualTo"),
                                 b.v("Operator", "NotEqualTo"))
    seconde, trois = b.v("Time", 1000), b.v("Time", 3000)
    it_vue, it_perd, it_gagne = b.v("Iterator"), b.v("Iterator"), b.v("Iterator")
    p_vue, p_perd, p_gagne = b.v("Player"), b.v("Player"), b.v("Player")
    vue = b.v("Float", "{{colline_rayon}}")
    gaia = b.v("Player", 0)
    fleche, icone_type = b.v("ProtoObject", FLECHE), b.v("IconType", ICONE)
    icone = b.v("Object")
    # État de la zone : 0 libre, 1 équipe 1 seule, 2 équipe 2 seule, 3 contestée
    p1, p2, nouvel, etat = b.v("Integer", 0), b.v("Integer", 0), b.v("Integer", 0), b.v("Integer", -1)
    n0, n1, n2, n3 = b.v("Integer", 0), b.v("Integer", 1), b.v("Integer", 2), b.v("Integer", 3)
    mult = b.v("MathOperator", "Multiply")
    deux_p2 = b.v("Integer")
    couleurs = [b.v("Color", c) for c in ("252,252,252", "10,171,240", "188,18,18", "250,155,40")]

    ids = {k: b.id_trigger() for k in ("init", "vue", "tick", "p1", "p2", "etat", "change", "c0", "c1", "c2", "c3",
                                       "fin1", "fin2", "perd", "gagne")}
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
        b.e("CreateObject", ProtoObject=fleche, Player=gaia, Location=zone),
        b.e("CreateIconObject", IconType=icone_type, Player=gaia, Location=zone, IconColor=couleurs[0],
            VisibleToAll=vrai, IconObject=icone),
        *chrono(chrono1, lib1), *chrono(chrono2, lib2),
        b.e("ShowMessage", PlayerList=tous, Message=msg, duration=msg_duree),
        b.e("IteratorPlayerList", PlayerList=tous, InitializedIterator=it_vue),
        b.e("GetGameTime", ResultTime=prochain),
        b.e("TriggerActivate", Trigger=tv["vue"]),
        b.e("TriggerActivate", Trigger=tv["tick"]),
        b.e("TriggerActivate", Trigger=tv["fin1"]),
        b.e("TriggerActivate", Trigger=tv["fin2"])], actif=True)
    # La zone est révélée à chaque joueur, et signalée sur sa minicarte
    b.trigger(ids["vue"], "Colline : zone visible", [b.c("NextPlayer", PlayerIterator=it_vue, NextPlayer=p_vue)], [
        b.e("Revealer", Owner=p_vue, Location=zone, LOS=vue),
        b.e("FlareMinimapNormal", FlaringPlayer=p_vue, FlareLocation=zone),
        b.e("TriggerActivate", Trigger=tv["vue"])], conditionnel=True)
    b.trigger(ids["tick"], "Colline : chaque seconde", [b.c("GameTimeReached", TestTime=prochain)], [
        b.e("MathTime", FirstTime=prochain, MathOperator=plus, SecondTime=seconde, ResultTime=prochain),
        b.e("TriggerActivate", Trigger=tv["p1"]),
        b.e("TriggerActivate", Trigger=tv["tick"])])

    def present(joueurs):
        return b.c("CanGetSquads", FilterPlayerList=joueurs, FilterLocation=zone, FilterRadius=rayon,
                   FilterObjectType=militaire, IgnoreAirUnits=vrai)

    # Présence de chaque équipe, puis état = p1 + 2 × p2
    b.trigger(ids["p1"], "Colline : équipe 1 présente ?", [present(j1)],
              [b.e("CopyInt", IntSource=n1, IntCopy=p1), b.e("TriggerActivate", Trigger=tv["p2"])],
              [b.e("CopyInt", IntSource=n0, IntCopy=p1), b.e("TriggerActivate", Trigger=tv["p2"])], conditionnel=True)
    b.trigger(ids["p2"], "Colline : équipe 2 présente ?", [present(j2)],
              [b.e("CopyInt", IntSource=n1, IntCopy=p2), b.e("TriggerActivate", Trigger=tv["etat"])],
              [b.e("CopyInt", IntSource=n0, IntCopy=p2), b.e("TriggerActivate", Trigger=tv["etat"])], conditionnel=True)
    b.trigger(ids["etat"], "Colline : état", [], [
        b.e("MathInt", FirstInt=p2, MathOperator=mult, SecondInt=n2, ResultInt=deux_p2),
        b.e("MathInt", FirstInt=p1, MathOperator=plus, SecondInt=deux_p2, ResultInt=nouvel),
        b.e("TriggerActivate", Trigger=tv["change"])])
    b.trigger(ids["change"], "Colline : l'état change ?",
              [b.c("CompareInteger", FirstInteger=nouvel, CompareType=different, SecondInteger=etat)], [
        b.e("CopyInt", IntSource=nouvel, IntCopy=etat),
        b.e("Destroy", Object=icone),
        b.e("TimerSetPaused", TimerID=chrono1, Paused=vrai),
        b.e("TimerSetPaused", TimerID=chrono2, Paused=vrai),
        *[b.e("TriggerActivate", Trigger=tv[f"c{k}"]) for k in range(4)]], conditionnel=True)
    for k, n in enumerate((n0, n1, n2, n3)):
        effets = [b.e("CreateIconObject", IconType=icone_type, Player=gaia, Location=zone, IconColor=couleurs[k],
                      VisibleToAll=vrai, IconObject=icone)]
        if k in (1, 2):
            effets.append(b.e("TimerSetPaused", TimerID=chrono1 if k == 1 else chrono2, Paused=faux))
        b.trigger(ids[f"c{k}"], f"Colline : état {k}",
                  [b.c("CompareInteger", FirstInteger=etat, CompareType=egal, SecondInteger=n)], effets, conditionnel=True)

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


def ia(b: Bloc) -> None:
    """Ajouts au script de l'IA d'escarmouche (une instance par joueur IA)."""
    moi = IA_JOUEUR
    sup_egal, inf_egal, egal = (b.v("Operator", "GreaterThanOrEqualTo"), b.v("Operator", "LessThanOrEqualTo"),
                                b.v("Operator", "EqualTo"))
    cinq, quinze, minute = b.v("Time", 5000), b.v("Time", 15000), b.v("Time", 60000)
    vrai, faux = b.v("Bool", True), b.v("Bool", False)
    en_jeu = b.v("PlayerState", "Playing")
    ennemi, allie = b.v("Diplomacy", "Enemy"), b.v("Diplomacy", "Ally")
    fleche, marqueur = b.v("ProtoObject", FLECHE), b.v("ProtoObject", MARQUEUR)
    objets, marqueurs, colline, ennemis, allies = (b.v("ObjectList"), b.v("ObjectList"), b.v("Vector"),
                                                   b.v("PlayerList"), b.v("PlayerList"))
    rayon = b.v("Float", "{{colline_rayon}}")
    militaire = b.v("ObjectType", "Military")
    garde, trois, zero, deux = b.v("Integer", 0), b.v("Integer", 3), b.v("Integer", 0), b.v("Integer", 2)
    demi, mult = b.v("Float", 0.5), b.v("MathOperator", "Multiply")

    ids = {k: b.id_trigger() for k in ("attente", "cherche", "usure", "encore", "tick", "besoin", "garde", "mission")}
    tv = {k: b.v("Trigger", i) for k, i in ids.items()}

    # Recherche des marqueurs toutes les 5 s pendant la première minute (ensuite : partie ordinaire, rien ne tourne)
    b.trigger(ids["attente"], "CORP : attente des marqueurs de mode",
              [b.c("TriggerActiveTime", CompareType=sup_egal, CompareTime=cinq)],
              [b.e("TriggerActivate", Trigger=tv["cherche"])], actif=True)
    b.trigger(ids["cherche"], "CORP : colline ?", [b.c("CanGetObjects", FilterProtoObject=fleche, FoundObjects=objets)], [
        b.e("GetMeanLocation", ObjectList=objets, MeanLocation=colline),
        b.e("GetPlayers2", IncludeGaia=faux, IncludeSelf=faux, PlayerState=en_jeu, TestPlayer=moi, RelationType=ennemi,
            PlayerList=ennemis),
        b.e("GetPlayers2", IncludeGaia=faux, IncludeSelf=vrai, PlayerState=en_jeu, TestPlayer=moi, RelationType=allie,
            PlayerList=allies),
        b.e("TriggerActivate", Trigger=tv["tick"])],
        [b.e("TriggerActivate", Trigger=tv["usure"])], conditionnel=True)
    b.trigger(ids["usure"], "CORP : guerre d'usure ?", [b.c("CanGetObjects", FilterProtoObject=marqueur, FilterPlayer=moi, FoundObjects=marqueurs)], [
        # Attaques lancées deux fois moins vite : l'IA attend un meilleur rapport de force (chaque perte compte)
        b.e("MathFloat", FirstFloat=IA_DECROISSANCE, MathOperator=mult, SecondFloat=demi, ResultFloat=IA_DECROISSANCE)],
        [b.e("TriggerActivate", Trigger=tv["encore"])], conditionnel=True)
    b.trigger(ids["encore"], "CORP : chercher encore ?", [b.c("GameTime", CompareType=inf_egal, CompareTime=minute)],
              [b.e("TriggerActivate", Trigger=tv["attente"])], conditionnel=True)

    # Colline : toutes les 15 s
    b.trigger(ids["tick"], "CORP : colline, toutes les 15 s",
              [b.c("TriggerActiveTime", CompareType=sup_egal, CompareTime=quinze)], [
        b.e("TriggerActivate", Trigger=tv["tick"]),
        b.e("TriggerActivate", Trigger=tv["besoin"])])

    def present(joueurs, invert=False):
        return b.c("CanGetSquads", invert=invert, FilterPlayerList=joueurs, FilterLocation=colline, FilterRadius=rayon,
                   FilterObjectType=militaire, IgnoreAirUnits=vrai)

    # Zone tenue par l'ennemi ou vide : y aller ; tenue par notre camp : y renvoyer des troupes toutes les 45 s
    b.trigger(ids["besoin"], "CORP : colline à prendre ?", [present(ennemis), present(allies, invert=True)], [
        b.e("CopyInt", IntSource=zero, IntCopy=garde),
        b.e("TriggerActivate", Trigger=tv["mission"])], [
        b.e("IntIncrement", OriginalInt=garde, IncrementedInt=garde),
        b.e("TriggerActivate", Trigger=tv["garde"])], conditionnel=True, ou=True)
    b.trigger(ids["garde"], "CORP : renforcer la colline ?",
              [b.c("CompareInteger", FirstInteger=garde, CompareType=sup_egal, SecondInteger=trois)], [
        b.e("CopyInt", IntSource=zero, IntCopy=garde),
        b.e("TriggerActivate", Trigger=tv["mission"])], conditionnel=True)
    # Mission demandée au décideur comme le fait le jeu (déclencheurs 2833 / 2824 / 2746), s'il est libre
    b.trigger(ids["mission"], "CORP : mission sur la colline", [
        b.c("CompareString", FirstString=IA_PAS_DE_MISSION, CompareType=egal, SecondString=IA_MISSION_SPECIALE),
        b.c("CompareInteger", FirstInteger=IA_MISSIONS_DECIDEUR, CompareType=inf_egal, SecondInteger=deux)], [
        b.e("CopyString", StringSource=IA_MISSION_LIEU, StringCopy=IA_MISSION_SPECIALE),
        b.e("CopyLocation", LocationSource=colline, LocationCopy=IA_LIEU_MISSION)], conditionnel=True)


def objets() -> str:
    """Objets du module : flèche et icône de la colline, marqueur de la guerre d'usure."""
    return f"""  <Patch target="data/objects.xml">
    <!-- Flèche au centre de la colline (celle des tutoriels), rattachée à Gaïa, visible de tous -->
    <Copy path="Object[@name='fx_vertArrowPointer_01']" set-name="{FLECHE}" set-dbid="9980" si="roi_colline" />
    <!-- Icône de minicarte « point de capture » animée, visible de tous (couleur donnée par le script) -->
    <Copy path="Object[@name='sys_icon_2_01']" set-name="{ICONE}" set-dbid="9981" si="roi_colline" />
    <Remove path="Object[@name='{ICONE}']/Flag[.='VisibleForOwnerOnly']" si="roi_colline" />
    <Set path="Object[@name='{ICONE}']/MinimapIcon" attribute="size" si="roi_colline">14</Set>
    <!-- Marqueur invisible de la guerre d'usure (lu par le script de l'IA) -->
    <Copy path="Object[@name='fx_creepDisruptionPowerNullRing']" set-name="{MARQUEUR}" set-dbid="9982" si="aneantissement" />
    <Remove path="Object[@name='{MARQUEUR}']/Lifespan" si="aneantissement" />
    <Add parent="Object[@name='{MARQUEUR}']" si="aneantissement">
      <ObjectClass>Object</ObjectClass>
      <Flag>NonCollideable</Flag>
      <Flag>VisibleForOwnerOnly</Flag>
    </Add>
  </Patch>
"""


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
    b_ia = Bloc(vanilla / TS / "skirmishai.triggerscript", sigs, marge=200)
    ia(b_ia)

    out = HEADER + """<!--
Conditions de victoire (cahier des charges §4.2, PLAN G-10) : modes ajoutés à gamemodes.xml, proposés par le salon
avec les autres (il les énumère tous, 19 au plus). Scripts créés depuis ceux de l'escarmouche standard
(<Patch source=…>) + déclencheurs ajoutés ; l'IA d'escarmouche reconnaît les modes par leurs marqueurs.
Voir tools/gen_modes.py.
-->
<Patches>
  <Patch target="data/gamemodes.xml">
""" + mode("CorpAttrition", "CorpAttritionPlayer.triggerscript", "SkirmishWorld.triggerscript", 60200, 60201, "aneantissement") \
        + mode("CorpKingOfTheHill", "SkirmishPlayer.triggerscript", "CorpHillWorld.triggerscript", 60202, 60203, "roi_colline") + """  </Patch>

""" + objets() + """
  <!-- ANÉANTISSEMENT : guerre d'usure -->
  <Patch target="data/triggerscripts/corpattritionplayer.triggerscript" source="data/triggerscripts/skirmishplayer.triggerscript" si="aneantissement">
    <Set path="." attribute="Name">CorpAttritionPlayer.triggerscript</Set>
""" + b_usure.operations() + """  </Patch>

  <!-- ROI DE LA COLLINE -->
  <Patch target="data/triggerscripts/corphillworld.triggerscript" source="data/triggerscripts/skirmishworld.triggerscript" si="roi_colline">
    <Set path="." attribute="Name">CorpHillWorld.triggerscript</Set>
""" + b_colline.operations() + """  </Patch>

  <!-- IA : jouer l'objectif du mode (sans effet dans les autres modes : les marqueurs n'y existent pas) -->
  <Patch target="data/triggerscripts/skirmishai.triggerscript">
""" + b_ia.operations() + """  </Patch>
</Patches>
"""
    (MOD / "patches" / "10-modes.xml").write_text(out, "utf-8")
    print(f"modes écrits -> {MOD / 'patches' / '10-modes.xml'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
