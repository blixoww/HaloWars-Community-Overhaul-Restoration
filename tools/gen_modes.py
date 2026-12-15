"""Génère les modes de jeu du module conditions-victoire (PLAN G-10) : modules/conditions-victoire/patches/10-modes.xml.

Usage : python tools/gen_modes.py [_vanilla]

Chaque mode = une entrée de gamemodes.xml (proposée par le salon) + des scripts dérivés de ceux de l'escarmouche
standard, auxquels on AJOUTE des déclencheurs (les règles d'origine restent : la destruction totale fait toujours
perdre). Les déclencheurs sont écrits avec hwtools.triggers, d'après les signatures relevées dans les scripts du jeu.

  ANÉANTISSEMENT (guerre d'usure) — script de joueur : chaque seconde, les escouades militaires disparues depuis la
      seconde précédente sont décomptées des renforts du joueur ({{renforts}} au départ, affichés en haut de l'écran).
      À zéro : défaite. Un marqueur invisible (corp_usure_marqueur) signale le mode au script de l'IA.
  ROI DE LA COLLINE — script du monde : zones successives ({{colline_rayon}} m) au centre de la carte (moyenne
      des bases de départ), sur un sol praticable par un char, jamais à moins de 0,55 R d'une base de départ
      (R : distance du centre aux bases de l'équipe 1) ; cycle : zone centrale, zone décalée, sa symétrique.
      Pause sans zone, annonce 10 s avant (flèche, icône grise), zone active ; l'équipe seule dans la zone marque
      3, 2 puis 1 pt/s selon ce qu'elle y a déjà pris. Score en direct ; victoire à {{colline_victoire}} points.
  DÉFENSE — script du monde : vagues Covenant du joueur PNJ de la carte (« Creeps », ennemi de tous) contre la
      base de chaque joueur (humain ou IA) : première après {{defense_premiere}} s, puis toutes les
      {{defense_intervalle}} s, de plus en plus fortes (VAGUES) ; apparition entre la base et le centre, signalée sur
      la minicarte ; escouades oisives relancées. Dernière vague ({{defense_vagues}}) repoussée : les survivants gagnent.
  IA (SkirmishAI_raw_.triggerscript, le script que le jeu charge) — chaque IA cherche ces marqueurs au début de la partie :
      colline : toutes les 15 s, si la zone est vide ou tenue par l'ennemi (sinon toutes les 45 s, pour la garder),
          elle demande à son décideur une mission sur la zone, par le mécanisme du jeu (SpecialMission =
          « CreateMissionAtLocation », comme le mode drapeau) : le décideur y envoie ses réserves ;
      usure : elle lance ses attaques deux fois moins vite (DecreasePerSecond × 0,5) : elle attend un meilleur
          rapport de force avant d'engager ses escouades.
"""
from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hwtools.triggers import Bloc, signatures  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MOD = ROOT / "modules" / "conditions-victoire"
TS = "data/triggerscripts"
HEADER = "<!-- Généré par tools/gen_modes.py : ne pas modifier à la main -->\n"

# Objets du module (identifiants 9980 et plus ; forces-speciales utilise 9901 et suivants)
FLECHE, ICONE, MARQUEUR = "corp_colline_fleche", "corp_colline_icone", "corp_usure_marqueur"
COLLINE_MARQUEUR = "corp_colline_marqueur"
BALISE = "corp_colline_balise"  # petite icône grise permanente : zone en cours ou prochaine zone
PALIERS = (30, 75)  # points déjà pris par une équipe dans la zone : 3 pts/s en dessous de 30, 2 jusqu'à 75, puis 1

# Script de l'IA réellement chargé (nom écrit dans xgameFinal.exe) : SkirmishAI_raw_, aux variables nommées.
# skirmishai.triggerscript (compilé) n'est pas utilisé : la v0.15 y ajoutait ces déclencheurs sans effet.
SCRIPT_IA = "skirmishai_raw_.triggerscript"
IA_NOMS = {"joueur": "MyPlayer", "mission": "SpecialMission", "lieu": "SpecialTargetLocation",
           "missions": "NumDeciderMissions", "decroissance": "DecreasePerSecond"}


def variables_ia(script: Path) -> dict[str, int]:
    tv = ET.parse(script).getroot().find("TriggerVars")
    out = {}
    for k, nom in IA_NOMS.items():
        v = [x for x in tv if x.get("Name") == nom]
        if len(v) != 1:
            raise SystemExit(f"script de l'IA : variable {nom} introuvable ou en double")
        out[k] = int(v[0].get("ID"))
    return out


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
    """Zones successives : pause sans zone → annonce (10 s) → zone active → fermeture, et ainsi de suite.
    Lieux : au centre (≤ 0,15 R), puis décalé (≤ 0,45 R) et son symétrique (équité), loin des bases de départ.
    Points par seconde à l'équipe seule dans la zone, dégressifs selon ce qu'elle y a déjà pris (domination)."""
    eq1, eq2 = b.v("Team", 1), b.v("Team", 2)
    j1, j2, tous = b.v("PlayerList"), b.v("PlayerList"), b.v("PlayerList")
    faux, vrai = b.v("Bool", False), b.v("Bool", True)
    en_jeu, battu, gagne = b.v("PlayerState", "Playing"), b.v("PlayerState", "Defeated"), b.v("PlayerState", "Won")
    bases, centre, zone, hasard, ecart = (b.v("UnitList"), b.v("Vector"), b.v("Vector"), b.v("Vector", "0,0,0"),
                                          b.v("Vector"))
    type_base, militaire = b.v("ObjectType", "MainBaseBuilding"), b.v("ObjectType", "Military")
    rayon, vue = b.v("Float", "{{colline_rayon}}"), b.v("Float", "{{colline_rayon}}")
    distance, portee, repli = b.v("Float"), b.v("Float"), b.v("Float", 120)
    # Lieux des zones : au centre de la carte (moyenne des bases de départ), tirés au hasard sur un sol
    # praticable par un char (obstacles compris), jamais à moins de 0,55 R d'une base de départ (R : distance du
    # centre aux bases de l'équipe 1). Cycle : zone centrale (≤ 0,15 R), zone décalée (≤ 0,45 R), sa symétrique.
    char, premier, faux_liste = b.v("ProtoSquad", "unsc_veh_scorpion_01"), b.v("ListPosition", "First"), b.v("Bool", False)
    bases1, base1, cand, miroir_l = b.v("UnitList"), b.v("Vector"), b.v("Vector"), b.v("Vector")
    exclusion, r_centre, r_zone, r_affine = b.v("Float"), b.v("Float"), b.v("Float"), b.v("Float", 15)
    f_exclusion, f_centre, f_zone = b.v("Float", 0.55), b.v("Float", 0.15), b.v("Float", 0.45)
    cycle, essais, n_essais, zero_i = b.v("Integer", 0), b.v("Integer"), b.v("Integer", 15), b.v("Integer", 0)
    victoire = b.v("Integer", "{{colline_victoire}}")
    d_zone, d_pause, d_premiere = (b.v("Time", "{{colline_duree}}000"), b.v("Time", "{{colline_pause}}000"),
                                   b.v("Time", "{{colline_premiere}}000"))
    d_annonce, delta = b.v("Time", 10000), b.v("Time")
    zero_t, seconde, trois = b.v("Time", 0), b.v("Time", 1000), b.v("Time", 3000)
    prochain, t_annonce = b.v("Time"), b.v("Time")
    plus, moins, mult = b.v("MathOperator", "Add"), b.v("MathOperator", "Subtract"), b.v("MathOperator", "Multiply")
    inf_egal = b.v("Operator", "LessThanOrEqualTo")
    sup_egal, egal, different, inf = (b.v("Operator", "GreaterThanOrEqualTo"), b.v("Operator", "EqualTo"),
                                      b.v("Operator", "NotEqualTo"), b.v("Operator", "LessThan"))
    chrono_pause, chrono_zone = b.v("Integer"), b.v("Integer")
    lib_pause, lib_zone = b.v("LocStringID", 60207), b.v("LocStringID", 60208)
    msg_intro, msg_annonce, msg_active, msg_fermee = (b.v("LocStringID", 60206), b.v("LocStringID", 60209),
                                                      b.v("LocStringID", 60210), b.v("LocStringID", 60211))
    msg_duree = b.v("Time", 8000)
    it_vue, it_perd, it_gagne = b.v("Iterator"), b.v("Iterator"), b.v("Iterator")
    p_vue, p_perd, p_gagne = b.v("Player"), b.v("Player"), b.v("Player")
    gaia = b.v("Player", 0)
    fleche_type, marqueur_type, icone_type = (b.v("ProtoObject", FLECHE), b.v("ProtoObject", COLLINE_MARQUEUR),
                                              b.v("IconType", ICONE))
    fleche, icone, revelateurs = b.v("Object"), b.v("Object"), b.v("ObjectList")
    balise_type, balise, gris_balise = b.v("IconType", BALISE), b.v("Object"), b.v("Color", "170,170,170")
    # Comme la capture du drapeau du jeu (capflagworld) : une icône de minicarte n'est dessinée que si le lieu est
    # vu ; petits révélateurs (10 m) pour chaque joueur sous la balise, sinon elle reste cachée par le brouillard
    rev_balise, vue_balise, it_bal, p_bal, vider = (b.v("ObjectList"), b.v("Float", 10), b.v("Iterator"),
                                                    b.v("Player"), b.v("Bool", True))
    choisi = b.v("Integer", 0)
    attente_tri = b.v("Time", 5000)
    # phase : 0 pas de zone, 1 zone annoncée, 2 zone active ; k : numéro de zone ; par : 1 = lieu au hasard
    phase, k, par = b.v("Integer", 0), b.v("Integer", 0), b.v("Integer", 1)
    n0, n1, n2, n3 = b.v("Integer", 0), b.v("Integer", 1), b.v("Integer", 2), b.v("Integer", 3)
    p1, p2, deux_p2, nouvel, etat = b.v("Integer", 0), b.v("Integer", 0), b.v("Integer"), b.v("Integer", 0), b.v("Integer", -1)
    s1, s2, dom1, dom2, gain = b.v("Integer", 0), b.v("Integer", 0), b.v("Integer", 0), b.v("Integer", 0), b.v("Integer", 0)
    palier1, palier2 = b.v("Integer", PALIERS[0]), b.v("Integer", PALIERS[1])
    tmp, aff1, aff2 = b.v("Integer"), b.v("Integer"), b.v("Integer")
    couleurs = [b.v("Color", c) for c in ("252,252,252", "10,171,240", "188,18,18", "250,155,40", "140,140,140")]
    blanc, bleu, rouge, jaune = couleurs[0], couleurs[1], couleurs[2], b.v("Color", "245,214,3")
    # Affichage en haut de l'écran (UserMessage : emplacements 1 à 7)
    txt1, txt2, txtv, statut = b.v("String"), b.v("String"), b.v("String"), b.v("String", "PAS DE ZONE")
    etiq1, etiq2, etiqv = b.v("String", "ÉQUIPE 1"), b.v("String", "ÉQUIPE 2"), b.v("String", "OBJECTIF")
    statuts = {k_: b.v("String", t) for k_, t in (("libre", "ZONE LIBRE"), ("contestee", "ZONE CONTESTÉE"),
                                                  ("attente", "PAS DE ZONE"), ("annonce", "ZONE À VENIR"),
                                                  *((f"e{e}r{r}", f"ÉQUIPE {e} : +{r} PTS/S") for e in (1, 2) for r in (3, 2, 1)))}
    y, y2 = b.v("Float", 27), b.v("Float", 52)
    xs = {k_: b.v("Float", x) for k_, x in (("e1", 500), ("n1", 510), ("e2", 680), ("n2", 690), ("ev", 860),
                                            ("nv", 870), ("st", 640))}
    droite, gauche, centre_j, point = (b.v("MessageJustify", 2), b.v("MessageJustify", 0), b.v("MessageJustify", 1),
                                       b.v("MessagePoint", 12))
    idx = [b.v("MessageIndex", i) for i in range(1, 8)]

    T = {n: b.id_trigger() for n in (
        "init", "portee", "rayons", "tick", "ph0", "choix", "balise", "balise_vue", "ph1", "ph2", "annonce", "lieu0", "essai",
        "e_centre", "e_zone", "e_miroir", "verif", "epuise", "garde_hasard", "cycle_suiv", "cycle_raz", "montrer", "vue",
        "activer", "p1", "p2", "etat", "change", "c0", "c1", "c2", "c3", "st0", "st3", "g1", "g1b", "g1c", "g2",
        "g2b", "g2c", "ajout1", "ajout2", "fermer", "ui", "fin1", "fin2", "perd", "gagne")}
    tv = {n: b.v("Trigger", i) for n, i in T.items()}
    act = lambda *ns: [b.e("TriggerActivate", Trigger=tv[n]) for n in ns]  # noqa: E731

    def message(index, texte, x, yy, justif, couleur):
        return b.e("UserMessage", PlayerList=tous, String=texte, MessageIndex=idx[index - 1], XPos=xs[x], YPos=yy,
                   MessageJustify=justif, MessagePoint=point, Color=couleur, Enabled=vrai)

    def icone_couleur(c):
        return [b.e("Destroy", Object=icone),
                b.e("CreateIconObject", IconType=icone_type, Player=gaia, Location=zone, IconColor=couleurs[c],
                    VisibleToAll=vrai, IconObject=icone)]

    # --- Départ -------------------------------------------------------------------------------------------
    b.trigger(T["init"], "Colline : départ", [b.c("TriggerActiveTime", CompareType=sup_egal, CompareTime=trois)], [
        b.e("GetTeamPlayers", Team=eq1, PlayerList=j1),
        b.e("GetTeamPlayers", Team=eq2, PlayerList=j2),
        b.e("GetPlayers", IncludeGaia=faux, PlayerState=en_jeu, PlayerList=tous),
        b.e("GetUnits", FilterObjectType=type_base, FoundUnits=bases),
        b.e("GetMeanLocation", UnitList=bases, MeanLocation=centre),
        # marqueur permanent du mode (lu par le script de l'IA)
        b.e("CreateObject", ProtoObject=marqueur_type, Player=gaia, Location=centre),
        b.e("TowSetVisible", visible=vrai),
        b.e("AsString", Int=victoire, String=txtv),
        message(1, etiq1, "e1", y, droite, bleu), message(3, etiq2, "e2", y, droite, rouge),
        message(5, etiqv, "ev", y, droite, blanc), message(6, txtv, "nv", y, gauche, blanc),
        b.e("ShowMessage", PlayerList=tous, Message=msg_intro, duration=msg_duree),
        b.e("TimerCreate", CountUp=faux, StartTime=d_premiere, StopTime=zero_t, Label=lib_pause, PlayerList=tous,
            TimerID=chrono_pause),
        b.e("MathTime", FirstTime=d_premiere, MathOperator=moins, SecondTime=d_annonce, ResultTime=delta),
        b.e("GetGameTime", DeltaTime=delta, ResultTime=t_annonce),
        b.e("GetGameTime", DeltaTime=attente_tri, ResultTime=prochain),  # laisse le tri des emplacements finir
        *act("portee", "tick", "ui", "fin1", "fin2")], actif=True)
    # R : distance du centre aux bases de l'équipe 1 (repli : 120 m), puis rayons des zones
    b.trigger(T["portee"], "Colline : taille de la carte",
              [b.c("CanGetUnits", FilterPlayerList=j1, FilterObjectType=type_base, FoundUnits=bases1)], [
        b.e("GetMeanLocation", UnitList=bases1, MeanLocation=base1),
        b.e("GetDistanceLocationLocation", Location1=centre, Location2=base1, Distance=distance), *act("rayons")],
        [b.e("CopyFloat", FloatSource=repli, FloatCopy=distance), *act("rayons")], conditionnel=True)
    b.trigger(T["rayons"], "Colline : rayons des zones", [], [
        b.e("MathFloat", FirstFloat=distance, MathOperator=mult, SecondFloat=f_exclusion, ResultFloat=exclusion),
        b.e("MathFloat", FirstFloat=distance, MathOperator=mult, SecondFloat=f_centre, ResultFloat=r_centre),
        b.e("MathFloat", FirstFloat=distance, MathOperator=mult, SecondFloat=f_zone, ResultFloat=r_zone)])

    # --- Chaque seconde : phase en cours, puis affichage -----------------------------------------------------
    b.trigger(T["tick"], "Colline : chaque seconde", [b.c("GameTimeReached", TestTime=prochain)], [
        b.e("MathTime", FirstTime=prochain, MathOperator=plus, SecondTime=seconde, ResultTime=prochain),
        *act("ph0", "ph1", "ph2", "ui", "tick")])
    est = lambda v, n: b.c("CompareInteger", FirstInteger=v, CompareType=egal, SecondInteger=n)  # noqa: E731
    b.trigger(T["ph0"], "Colline : pas de zone", [est(phase, n0)], act("choix", "annonce"), conditionnel=True)
    # Lieu de la prochaine zone choisi dès le début de la pause : balise discrète permanente sur la minicarte
    b.trigger(T["choix"], "Colline : choisir la prochaine zone", [est(choisi, n0)],
              [b.e("CopyInt", IntSource=n1, IntCopy=choisi), *act("lieu0")], conditionnel=True)
    b.trigger(T["balise"], "Colline : balise de la zone", [], [
        b.e("Destroy", Object=balise), b.e("Destroy", ObjectList=rev_balise),
        b.e("CreateIconObject", IconType=balise_type, Player=gaia, Location=zone, IconColor=gris_balise,
            VisibleToAll=vrai, IconObject=balise),
        b.e("CopyBool", BoolSource=vrai, BoolCopy=vider),
        b.e("IteratorPlayerList", PlayerList=tous, InitializedIterator=it_bal), *act("balise_vue")])
    b.trigger(T["balise_vue"], "Colline : balise vue de tous", [b.c("NextPlayer", PlayerIterator=it_bal, NextPlayer=p_bal)], [
        b.e("Revealer", Owner=p_bal, Location=zone, LOS=vue_balise, AddToObjectList=rev_balise, ClearExisting=vider),
        b.e("CopyBool", BoolSource=faux, BoolCopy=vider), *act("balise_vue")], conditionnel=True)
    b.trigger(T["ph1"], "Colline : zone annoncée", [est(phase, n1)], act("activer"), conditionnel=True)
    b.trigger(T["ph2"], "Colline : zone active", [est(phase, n2)], act("p1", "fermer"), conditionnel=True)

    # Annonce (10 s avant) : choix du lieu, flèche, icône grise, zone révélée, signal sur la minicarte
    b.trigger(T["annonce"], "Colline : annonce ?", [b.c("GameTimeReached", TestTime=t_annonce)], act("montrer"),
              conditionnel=True)
    tirage = lambda origine, rayon: b.e(  # noqa: E731
        "RandomLocation", OrigLocation=origine, OuterRadius=rayon, TestObstructions=vrai, TestPathing=vrai,
        TestProtoSquad=char, RandLocation=cand)
    b.trigger(T["lieu0"], "Colline : choisir un lieu", [], [
        b.e("CopyInt", IntSource=n_essais, IntCopy=essais),
        b.e("MathLocation", FirstLocation=centre, MathOperator=moins, SecondLocation=hasard, ResultLocation=ecart),
        b.e("MathLocation", FirstLocation=centre, MathOperator=plus, SecondLocation=ecart, ResultLocation=miroir_l),
        *act("essai")])
    b.trigger(T["essai"], "Colline : tirage", [], act("e_centre", "e_zone", "e_miroir"))
    b.trigger(T["e_centre"], "Colline : tirage central", [est(cycle, n0)], [tirage(centre, r_centre), *act("verif")],
              conditionnel=True)
    b.trigger(T["e_zone"], "Colline : tirage décalé", [est(cycle, n1)], [tirage(centre, r_zone), *act("verif")],
              conditionnel=True)
    b.trigger(T["e_miroir"], "Colline : tirage symétrique", [est(cycle, n2)], [tirage(miroir_l, r_affine), *act("verif")],
              conditionnel=True)
    # Accepté s'il n'y a aucune base de départ à moins de 0,55 R ; sinon nouveau tirage ; après 15 tirages
    # (base de départ proche du centre, sur une carte pleine), zone au centre plutôt que près d'une base
    accepter = [b.e("CopyLocation", LocationSource=cand, LocationCopy=zone), *act("garde_hasard", "cycle_suiv", "balise")]
    b.trigger(T["verif"], "Colline : loin des bases de départ ?", [
        b.c("CanGetUnits", True, FilterUnitList=bases, FilterLocation=cand, FilterDistance=exclusion)],
        accepter, act("epuise"), conditionnel=True)
    b.trigger(T["epuise"], "Colline : tirages épuisés ?", [
        b.c("CompareInteger", FirstInteger=essais, CompareType=inf_egal, SecondInteger=zero_i)],
        [tirage(centre, r_centre), *accepter],
        [b.e("MathInt", FirstInt=essais, MathOperator=moins, SecondInt=n1, ResultInt=essais), *act("essai")],
        conditionnel=True)
    b.trigger(T["garde_hasard"], "Colline : mémoriser la zone décalée", [est(cycle, n1)],
              [b.e("CopyLocation", LocationSource=cand, LocationCopy=hasard)], conditionnel=True)
    b.trigger(T["cycle_suiv"], "Colline : cycle suivant", [], [
        b.e("MathInt", FirstInt=cycle, MathOperator=plus, SecondInt=n1, ResultInt=cycle), *act("cycle_raz")])
    b.trigger(T["cycle_raz"], "Colline : fin du cycle", [b.c("CompareInteger", FirstInteger=cycle, CompareType=sup_egal,
                                                               SecondInteger=n3)],
              [b.e("CopyInt", IntSource=n0, IntCopy=cycle)], conditionnel=True)
    b.trigger(T["montrer"], "Colline : montrer la zone", [], [
        b.e("CreateObject", ProtoObject=fleche_type, Player=gaia, Location=zone, Object=fleche),
        b.e("CreateIconObject", IconType=icone_type, Player=gaia, Location=zone, IconColor=couleurs[4],
            VisibleToAll=vrai, IconObject=icone),
        b.e("IteratorPlayerList", PlayerList=tous, InitializedIterator=it_vue),
        b.e("ShowMessage", PlayerList=tous, Message=msg_annonce, duration=msg_duree),
        b.e("CopyString", StringSource=statuts["annonce"], StringCopy=statut),
        b.e("CopyInt", IntSource=n1, IntCopy=phase),
        b.e("MathInt", FirstInt=k, MathOperator=plus, SecondInt=n1, ResultInt=k),
        *act("vue")])
    b.trigger(T["vue"], "Colline : zone révélée", [b.c("NextPlayer", PlayerIterator=it_vue, NextPlayer=p_vue)], [
        b.e("Revealer", Owner=p_vue, Location=zone, LOS=vue, AddToObjectList=revelateurs, ClearExisting=faux_liste),
        b.e("FlareMinimapNormal", FlaringPlayer=p_vue, FlareLocation=zone),
        *act("vue")], conditionnel=True)
    # Activation à la fin du compte à rebours
    b.trigger(T["activer"], "Colline : activer la zone", [b.c("TimerIsDone", TimerID=chrono_pause)], [
        b.e("TimerDestroy", TimerID=chrono_pause),
        b.e("TimerCreate", CountUp=faux, StartTime=d_zone, StopTime=zero_t, Label=lib_zone, PlayerList=tous,
            TimerID=chrono_zone),
        *icone_couleur(0),
        b.e("CopyInt", IntSource=n0, IntCopy=dom1), b.e("CopyInt", IntSource=n0, IntCopy=dom2),
        b.e("CopyInt", IntSource=n0, IntCopy=etat),
        b.e("CopyString", StringSource=statuts["libre"], StringCopy=statut),
        b.e("ShowMessage", PlayerList=tous, Message=msg_active, duration=msg_duree),
        b.e("CopyInt", IntSource=n2, IntCopy=phase)], conditionnel=True)

    # --- Zone active : présence, état (0 libre, 1 équipe 1, 2 équipe 2, 3 contestée), points -------------------
    def present(joueurs):
        return b.c("CanGetSquads", FilterPlayerList=joueurs, FilterLocation=zone, FilterRadius=rayon,
                   FilterObjectType=militaire, IgnoreAirUnits=vrai)

    b.trigger(T["p1"], "Colline : équipe 1 présente ?", [present(j1)],
              [b.e("CopyInt", IntSource=n1, IntCopy=p1), *act("p2")],
              [b.e("CopyInt", IntSource=n0, IntCopy=p1), *act("p2")], conditionnel=True)
    b.trigger(T["p2"], "Colline : équipe 2 présente ?", [present(j2)],
              [b.e("CopyInt", IntSource=n1, IntCopy=p2), *act("etat")],
              [b.e("CopyInt", IntSource=n0, IntCopy=p2), *act("etat")], conditionnel=True)
    b.trigger(T["etat"], "Colline : état", [], [
        b.e("MathInt", FirstInt=p2, MathOperator=mult, SecondInt=n2, ResultInt=deux_p2),
        b.e("MathInt", FirstInt=p1, MathOperator=plus, SecondInt=deux_p2, ResultInt=nouvel),
        *act("change", "st0", "st3", "g1", "g2")])
    b.trigger(T["change"], "Colline : l'état change ?",
              [b.c("CompareInteger", FirstInteger=nouvel, CompareType=different, SecondInteger=etat)], [
        b.e("CopyInt", IntSource=nouvel, IntCopy=etat), *act("c0", "c1", "c2", "c3")], conditionnel=True)
    for c, n in enumerate((n0, n1, n2, n3)):
        b.trigger(T[f"c{c}"], f"Colline : couleur {c}", [est(etat, n)], icone_couleur(c), conditionnel=True)
    b.trigger(T["st0"], "Colline : libre", [est(nouvel, n0)],
              [b.e("CopyString", StringSource=statuts["libre"], StringCopy=statut)], conditionnel=True)
    b.trigger(T["st3"], "Colline : contestée", [est(nouvel, n3)],
              [b.e("CopyString", StringSource=statuts["contestee"], StringCopy=statut)], conditionnel=True)
    # Gain : 3 pts/s tant que l'équipe a pris moins de palier1 points dans cette zone, puis 2, puis 1
    for e, n, dom, score in ((1, n1, dom1, s1), (2, n2, dom2, s2)):
        def taux(r, suite):
            return [b.e("CopyInt", IntSource={3: n3, 2: n2, 1: n1}[r], IntCopy=gain),
                    b.e("CopyString", StringSource=statuts[f"e{e}r{r}"], StringCopy=statut), *act(suite)]
        b.trigger(T[f"g{e}"], f"Colline : équipe {e} seule ?", [est(nouvel, n)], act(f"g{e}b"), conditionnel=True)
        b.trigger(T[f"g{e}b"], f"Colline : équipe {e}, palier 1",
                  [b.c("CompareInteger", FirstInteger=dom, CompareType=inf, SecondInteger=palier1)],
                  taux(3, f"ajout{e}"), act(f"g{e}c"), conditionnel=True)
        b.trigger(T[f"g{e}c"], f"Colline : équipe {e}, palier 2",
                  [b.c("CompareInteger", FirstInteger=dom, CompareType=inf, SecondInteger=palier2)],
                  taux(2, f"ajout{e}"), taux(1, f"ajout{e}"), conditionnel=True)
        b.trigger(T[f"ajout{e}"], f"Colline : points équipe {e}", [], [
            b.e("MathInt", FirstInt=score, MathOperator=plus, SecondInt=gain, ResultInt=score),
            b.e("MathInt", FirstInt=dom, MathOperator=plus, SecondInt=gain, ResultInt=dom)])
    # Fermeture : flèche, icône et révélateurs retirés, pause jusqu'à la zone suivante
    b.trigger(T["fermer"], "Colline : fermer la zone ?", [b.c("TimerIsDone", TimerID=chrono_zone)], [
        b.e("TimerDestroy", TimerID=chrono_zone),
        b.e("Destroy", Object=fleche), b.e("Destroy", Object=icone), b.e("Destroy", ObjectList=revelateurs),
        b.e("TimerCreate", CountUp=faux, StartTime=d_pause, StopTime=zero_t, Label=lib_pause, PlayerList=tous,
            TimerID=chrono_pause),
        b.e("MathTime", FirstTime=d_pause, MathOperator=moins, SecondTime=d_annonce, ResultTime=delta),
        b.e("GetGameTime", DeltaTime=delta, ResultTime=t_annonce),
        b.e("CopyString", StringSource=statuts["attente"], StringCopy=statut),
        b.e("ShowMessage", PlayerList=tous, Message=msg_fermee, duration=msg_duree),
        b.e("CopyInt", IntSource=n0, IntCopy=choisi), b.e("CopyInt", IntSource=n0, IntCopy=phase)], conditionnel=True)

    # --- Affichage : barre de l'Épreuve de force (écart, comme ce mode) + scores et état en haut de l'écran ----
    b.trigger(T["ui"], "Colline : affichage", [], [
        b.e("MathInt", FirstInt=victoire, MathOperator=moins, SecondInt=s1, ResultInt=tmp),
        b.e("MathInt", FirstInt=tmp, MathOperator=plus, SecondInt=s2, ResultInt=aff1),
        b.e("MathInt", FirstInt=victoire, MathOperator=plus, SecondInt=s1, ResultInt=tmp),
        b.e("MathInt", FirstInt=tmp, MathOperator=moins, SecondInt=s2, ResultInt=aff2),
        b.e("TowSetScore", alphaScore=aff2, bravoScore=aff1, totalScore=victoire),
        b.e("AsString", Int=s1, String=txt1), b.e("AsString", Int=s2, String=txt2),
        message(2, txt1, "n1", y, gauche, bleu), message(4, txt2, "n2", y, gauche, rouge),
        message(7, statut, "st", y2, centre_j, jaune)])

    # --- Victoire ----------------------------------------------------------------------------------------------
    for f, score, gagnants, perdants, autre in (("fin1", s1, j1, j2, "fin2"), ("fin2", s2, j2, j1, "fin1")):
        b.trigger(T[f], f"Colline : victoire {f}",
                  [b.c("CompareInteger", FirstInteger=score, CompareType=sup_egal, SecondInteger=victoire)], [
            b.e("TriggerDeactivate", Trigger=tv["tick"]),
            b.e("TriggerDeactivate", Trigger=tv[autre]),
            b.e("IteratorPlayerList", PlayerList=perdants, InitializedIterator=it_perd),
            b.e("IteratorPlayerList", PlayerList=gagnants, InitializedIterator=it_gagne),
            *act("ui", "perd", "gagne")])
    b.trigger(T["perd"], "Colline : perdants", [b.c("NextPlayer", PlayerIterator=it_perd, NextPlayer=p_perd)], [
        b.e("SetPlayerState", Player=p_perd, PlayerState=battu), *act("perd")], conditionnel=True)
    b.trigger(T["gagne"], "Colline : gagnants", [b.c("NextPlayer", PlayerIterator=it_gagne, NextPlayer=p_gagne)], [
        b.e("SetPlayerState", Player=p_gagne, PlayerState=gagne), *act("gagne")], conditionnel=True)


# Défense : composition des vagues de chaque joueur (escouades Covenant du jeu) ; au-delà, la dernière doublée
VAGUES = (
    ("cov_inf_grunt_01", 2),
    ("cov_inf_grunt_01", 2, "cov_inf_jackal_01", 1),
    ("cov_inf_grunt_01", 2, "cov_inf_jackal_01", 1, "cov_veh_ghost_01", 1),
    ("cov_inf_grunt_01", 2, "cov_inf_jackal_01", 2, "cov_veh_ghost_01", 2),
    ("cov_inf_grunt_01", 3, "cov_inf_jackal_01", 1, "cov_inf_eliteCommando_01", 1, "cov_veh_ghost_01", 2),
    ("cov_inf_brute_01", 2, "cov_inf_jackal_01", 2, "cov_veh_bruteChopper_01", 2),
    ("cov_inf_grunt_01", 3, "cov_inf_eliteCommando_01", 2, "cov_veh_ghost_01", 2, "cov_veh_wraith_01", 1),
    ("cov_inf_brute_01", 2, "cov_inf_hunter_01", 1, "cov_veh_bruteChopper_01", 2, "cov_air_banshee_01", 2),
    ("cov_inf_eliteCommando_01", 2, "cov_inf_hunter_01", 2, "cov_veh_ghost_01", 2, "cov_veh_wraith_01", 2),
    ("cov_inf_brute_01", 3, "cov_inf_hunter_01", 2, "cov_veh_bruteChopper_01", 2, "cov_veh_wraith_01", 1,
     "cov_air_banshee_01", 2),
    ("cov_inf_eliteCommando_01", 3, "cov_inf_hunter_01", 2, "cov_veh_wraith_01", 2, "cov_air_banshee_01", 3,
     "cov_veh_locust_01", 1),
    ("cov_inf_brute_01", 3, "cov_inf_eliteCommando_01", 3, "cov_inf_hunter_01", 3, "cov_veh_wraith_01", 3,
     "cov_air_banshee_01", 3, "cov_veh_locust_01", 1),
)


def defense(b: Bloc) -> None:
    """Vagues Covenant du joueur PNJ de la carte (« Creeps », ennemi de tous) contre la base de chaque joueur.
    Première vague après {{defense_premiere}} s, puis toutes les {{defense_intervalle}} s ; elles apparaissent entre la
    base et le centre de la carte (aux 2/3 du chemin) et attaquent la base en route. Les escouades de vague restées
    oisives sont relancées toutes les 30 s sur une base au hasard. Après la dernière ({{defense_vagues}}), quand
    toutes les vagues sont détruites, les joueurs encore en jeu gagnent. Les règles de l'escarmouche restent."""
    faux, vrai = b.v("Bool", False), b.v("Bool", True)
    en_jeu, gagne = b.v("PlayerState", "Playing"), b.v("PlayerState", "Won")
    premier, au_hasard = b.v("ListPosition", "First"), b.v("ListPosition", "Random")
    nom_pnj, pnjs, assaillant = b.v("String", "Creeps"), b.v("PlayerList"), b.v("Player")
    tous, defenseurs = b.v("PlayerList"), b.v("PlayerList")
    type_base, bases, centre = b.v("ObjectType", "MainBaseBuilding"), b.v("UnitList"), b.v("Vector")
    it_init, p_init, it, p, it_fin, p_fin = (b.v("Iterator"), b.v("Player"), b.v("Iterator"), b.v("Player"),
                                             b.v("Iterator"), b.v("Player"))
    bases_p, lieu_b, origine, depart = b.v("UnitList"), b.v("Vector"), b.v("Vector"), b.v("Vector")
    f_lerp, r_tirage, wraith = b.v("Float", 0.66), b.v("Float", 20), b.v("ProtoSquad", "cov_veh_wraith_01")
    listes = [b.v("ProtoSquadList", ",".join(n for i in range(0, len(v), 2) for n in [v[i]] * v[i + 1])) for v in VAGUES]
    courante, reste, ps = b.v("ProtoSquadList"), b.v("ProtoSquadList"), b.v("ProtoSquad")
    vague_l, toutes, vivants, oisifs, filtre = (b.v("SquadList"), b.v("SquadList"), b.v("SquadList"),
                                                b.v("SquadList"), b.v("EntityFilterSet"))
    toutes_bases, cible_u, cible_l = b.v("UnitList"), b.v("Unit"), b.v("Vector")
    n, total = b.v("Integer", 0), b.v("Integer", "{{defense_vagues}}")
    n0, n1 = b.v("Integer", 0), b.v("Integer", 1)
    nmax = b.v("Integer", len(VAGUES))
    plus = b.v("MathOperator", "Add")
    egal, sup_egal, sup = b.v("Operator", "EqualTo"), b.v("Operator", "GreaterThanOrEqualTo"), b.v("Operator", "GreaterThan")
    d_premiere, d_inter, zero_t = b.v("Time", "{{defense_premiere}}000"), b.v("Time", "{{defense_intervalle}}000"), b.v("Time", 0)
    trois, seconde, trente = b.v("Time", 3000), b.v("Time", 1000), b.v("Time", 30000)
    prochain, relance = b.v("Time"), b.v("Time")
    chrono, fini = b.v("Integer"), b.v("Integer", 0)
    lib, msg_intro, msg_vague, msg_derniere, msg_victoire = (b.v("LocStringID", i) for i in (60215, 60214, 60216, 60217, 60218))
    duree = b.v("Time", 8000)
    etiq, txt_n, txt_t = b.v("String", "VAGUE"), b.v("String"), b.v("String", "/ {{defense_vagues}}")
    blanc, point = b.v("Color", "252,252,252"), b.v("MessagePoint", 12)
    droite, gauche = b.v("MessageJustify", 2), b.v("MessageJustify", 0)
    x1, x2, x3, y = b.v("Float", 615), b.v("Float", 625), b.v("Float", 650), b.v("Float", 27)
    i1, i2, i3 = b.v("MessageIndex", 1), b.v("MessageIndex", 2), b.v("MessageIndex", 3)

    T = {k: b.id_trigger() for k in ("init", "tri", "tri_j", "tick", "vague", "creer_chrono", "derniere", *(f"l{i}" for i in
         range(len(VAGUES))), "double", "joueur", "cible", "creer", "relance", "relance2", "fin", "fin2", "gagne", "gagne_j", "ui")}
    tv = {k: b.v("Trigger", i) for k, i in T.items()}
    act = lambda *ks: [b.e("TriggerActivate", Trigger=tv[k]) for k in ks]  # noqa: E731
    est = lambda v, x, op=egal: b.c("CompareInteger", FirstInteger=v, CompareType=op, SecondInteger=x)  # noqa: E731

    b.trigger(T["init"], "Défense : départ", [
        b.c("TriggerActiveTime", CompareType=sup_egal, CompareTime=trois)], [
        b.e("GetNPCPlayersByName", NPCPlayerName=nom_pnj, NPCPlayerList=pnjs),
        b.e("GetPlayers", IncludeGaia=faux, PlayerState=en_jeu, PlayerList=tous),
        b.e("GetUnits", FilterObjectType=type_base, FoundUnits=bases),
        b.e("GetMeanLocation", UnitList=bases, MeanLocation=centre),
        b.e("IteratorPlayerList", PlayerList=tous, InitializedIterator=it_init),
        *act("tri")], actif=True)
    # Défenseurs : les joueurs humains et les IA d'escarmouche (pas les PNJ de la carte)
    b.trigger(T["tri"], "Défense : défenseurs", [b.c("NextPlayer", PlayerIterator=it_init, NextPlayer=p_init)],
              act("tri_j", "tri"), act("creer_chrono"), conditionnel=True)
    b.trigger(T["tri_j"], "Défense : joueur ou IA ?", [
        b.c("PlayerIsHuman", Player=p_init), b.c("PlayerIsComputerAI", Player=p_init)],
        [b.e("PlayerListAdd", AddPlayer=p_init, OutputList=defenseurs, ClearExisting=faux)], conditionnel=True, ou=True)
    b.trigger(T["creer_chrono"], "Défense : premier compte à rebours", [
        b.c("CanGetOnePlayer", PlayerList=pnjs, ListPosition=premier, FoundPlayer=assaillant)], [
        b.e("TimerCreate", CountUp=faux, StartTime=d_premiere, StopTime=zero_t, Label=lib, PlayerList=defenseurs,
            TimerID=chrono),
        b.e("ShowMessage", PlayerList=defenseurs, Message=msg_intro, duration=duree),
        b.e("UserMessage", PlayerList=defenseurs, String=etiq, MessageIndex=i1, XPos=x1, YPos=y,
            MessageJustify=droite, MessagePoint=point, Color=blanc, Enabled=vrai),
        b.e("GetGameTime", ResultTime=prochain), b.e("GetGameTime", DeltaTime=trente, ResultTime=relance),
        *act("ui", "tick")], conditionnel=True)
    b.trigger(T["tick"], "Défense : chaque seconde", [b.c("GameTimeReached", TestTime=prochain)], [
        b.e("MathTime", FirstTime=prochain, MathOperator=plus, SecondTime=seconde, ResultTime=prochain),
        *act("vague", "relance", "fin", "tick")])
    b.trigger(T["ui"], "Défense : affichage", [], [
        b.e("AsString", Int=n, String=txt_n),
        b.e("UserMessage", PlayerList=defenseurs, String=txt_n, MessageIndex=i2, XPos=x2, YPos=y,
            MessageJustify=gauche, MessagePoint=point, Color=blanc, Enabled=vrai),
        b.e("UserMessage", PlayerList=defenseurs, String=txt_t, MessageIndex=i3, XPos=x3, YPos=y,
            MessageJustify=gauche, MessagePoint=point, Color=blanc, Enabled=vrai)])

    # --- Vague : compte à rebours fini → numéro, composition, prochain compte à rebours, joueurs un par un -------
    b.trigger(T["vague"], "Défense : vague ?", [est(fini, n0), b.c("TimerIsDone", TimerID=chrono)], [
        b.e("TimerDestroy", TimerID=chrono),
        b.e("MathInt", FirstInt=n, MathOperator=plus, SecondInt=n1, ResultInt=n),
        *act(*(f"l{i}" for i in range(len(VAGUES))), "double", "derniere", "ui"),
        b.e("IteratorPlayerList", PlayerList=defenseurs, InitializedIterator=it),
        *act("joueur")], conditionnel=True)
    for i, lst in enumerate(listes):
        b.trigger(T[f"l{i}"], f"Défense : composition {i + 1}", [est(n, b.v("Integer", i + 1))],
                  [b.e("CopyProtoSquadList", SourceList=lst, DestList=courante)], conditionnel=True)
    b.trigger(T["double"], "Défense : au-delà, dernière doublée", [est(n, nmax, sup)], [
        b.e("ProtoSquadListAdd", AddProtoSquadList=listes[-1], ClearExisting=vrai, DestList=courante),
        b.e("ProtoSquadListAdd", AddProtoSquadList=listes[-1], ClearExisting=faux, DestList=courante)], conditionnel=True)
    b.trigger(T["derniere"], "Défense : dernière vague ?", [est(n, total, sup_egal)], [
        b.e("CopyInt", IntSource=n1, IntCopy=fini),
        b.e("ShowMessage", PlayerList=defenseurs, Message=msg_derniere, duration=duree)],
        [b.e("TimerCreate", CountUp=faux, StartTime=d_inter, StopTime=zero_t, Label=lib, PlayerList=defenseurs,
             TimerID=chrono),
         b.e("ShowMessage", PlayerList=defenseurs, Message=msg_vague, duration=duree)], conditionnel=True)
    b.trigger(T["joueur"], "Défense : joueur suivant", [b.c("NextPlayer", PlayerIterator=it, NextPlayer=p)],
              act("cible"), conditionnel=True)
    b.trigger(T["cible"], "Défense : base du joueur", [
        b.c("PlayerInState", Player=p, PlayerState=en_jeu),
        b.c("CanGetUnits", FilterPlayer=p, FilterObjectType=type_base, FoundUnits=bases_p)], [
        b.e("GetMeanLocation", UnitList=bases_p, MeanLocation=lieu_b),
        b.e("LerpLocation", Location1=lieu_b, Location2=centre, LerpPercent=f_lerp, Result=origine),
        b.e("CopyLocation", LocationSource=origine, LocationCopy=depart),
        b.e("RandomLocation", OrigLocation=origine, OuterRadius=r_tirage, TestObstructions=vrai, TestPathing=vrai,
            TestProtoSquad=wraith, RandLocation=depart),
        b.e("CopyProtoSquadList", SourceList=courante, DestList=reste),
        b.e("FlareMinimapNormal", FlaringPlayer=p, FlareLocation=depart),
        *act("creer")], act("joueur"), conditionnel=True)
    b.trigger(T["creer"], "Défense : escouade de la vague", [
        b.c("CanRemoveOneProtoSquad", ProtoSquadList=reste, ListPosition=premier, RemovedProtoSquad=ps)], [
        b.e("CreateSquad", ProtoSquad=ps, CreateLocation=depart, SquadOwner=assaillant, AddToSquadList=vague_l,
            RallyPoint=lieu_b, AttackMoveRallyPoint=vrai),
        *act("creer")], [
        b.e("Move", SquadList=vague_l, TargetLocation=lieu_b, AttackMove=vrai),
        b.e("SquadListAdd", DestList=toutes, AddList=vague_l, ClearExisting=faux),
        b.e("SquadListRemove", SourceList=vague_l, RemoveAll=vrai),
        *act("joueur")], conditionnel=True)

    # --- Escouades de vague oisives (cible détruite) : relancées sur une base au hasard -----------------------
    b.trigger(T["relance"], "Défense : relance ?", [b.c("GameTimeReached", TestTime=relance)], [
        b.e("GetGameTime", DeltaTime=trente, ResultTime=relance),
        b.e("GetSquads", FilterPlayer=assaillant, FilterSquadList=toutes, FoundSquads=vivants),
        b.e("FilterClear", EntityFilterSet=filtre),
        b.e("FilterAddIsIdle", EntityFilterSet=filtre, InvertFilter=faux),
        b.e("SquadListFilter", SourceSquadList=vivants, EntityFilterSet=filtre, PassedSquadList=oisifs),
        *act("relance2")], conditionnel=True)
    b.trigger(T["relance2"], "Défense : relancer les oisives", [
        b.c("CanGetOneSquad", SquadList=oisifs, ListPosition=premier, FoundSquad=b.v("Squad")),
        b.c("CanGetUnits", FilterPlayerList=defenseurs, FilterObjectType=type_base, FoundUnits=toutes_bases),
        b.c("CanGetOneUnit", UnitList=toutes_bases, ListPosition=au_hasard, FoundUnit=cible_u)], [
        b.e("GetLocation", Unit=cible_u, OutputLocation=cible_l),
        b.e("Move", SquadList=oisifs, TargetLocation=cible_l, AttackMove=vrai)], conditionnel=True)

    # --- Victoire : dernière vague lancée et toutes les vagues détruites -----------------------------------
    b.trigger(T["fin"], "Défense : dernière vague lancée ?", [est(fini, n1)], act("fin2"), conditionnel=True)
    b.trigger(T["fin2"], "Défense : vagues repoussées ?", [
        b.c("CanGetSquads", True, FilterPlayer=assaillant, FilterSquadList=toutes)], [
        b.e("TriggerDeactivate", Trigger=tv["tick"]),
        b.e("ShowMessage", PlayerList=defenseurs, Message=msg_victoire, duration=duree),
        b.e("IteratorPlayerList", PlayerList=defenseurs, InitializedIterator=it_fin), *act("gagne")],
        conditionnel=True)
    b.trigger(T["gagne"], "Défense : survivants", [b.c("NextPlayer", PlayerIterator=it_fin, NextPlayer=p_fin)],
              act("gagne_j", "gagne"), conditionnel=True)
    b.trigger(T["gagne_j"], "Défense : victoire du survivant", [b.c("PlayerInState", Player=p_fin, PlayerState=en_jeu)],
              [b.e("SetPlayerState", Player=p_fin, PlayerState=gagne)], conditionnel=True)


def ia(b: Bloc, iv: dict[str, int]) -> None:
    """Ajouts au script de l'IA d'escarmouche (une instance par joueur IA)."""
    moi = iv["joueur"]
    IA_DECROISSANCE, IA_MISSION_SPECIALE, IA_LIEU_MISSION, IA_MISSIONS_DECIDEUR = (
        iv["decroissance"], iv["mission"], iv["lieu"], iv["missions"])
    IA_PAS_DE_MISSION, IA_MISSION_LIEU = b.v("String", "NotSet"), b.v("String", "CreateMissionAtLocation")
    sup_egal, inf_egal, egal = (b.v("Operator", "GreaterThanOrEqualTo"), b.v("Operator", "LessThanOrEqualTo"),
                                b.v("Operator", "EqualTo"))
    cinq, dix, minute = b.v("Time", 5000), b.v("Time", 10000), b.v("Time", 60000)
    vrai, faux = b.v("Bool", True), b.v("Bool", False)
    en_jeu = b.v("PlayerState", "Playing")
    ennemi, allie = b.v("Diplomacy", "Enemy"), b.v("Diplomacy", "Ally")
    fleche, mode_colline, mode_usure = (b.v("ProtoObject", FLECHE), b.v("ProtoObject", COLLINE_MARQUEUR),
                                        b.v("ProtoObject", MARQUEUR))
    objets, marqueurs, colline, ennemis, allies = (b.v("ObjectList"), b.v("ObjectList"), b.v("Vector"),
                                                   b.v("PlayerList"), b.v("PlayerList"))
    rayon = b.v("Float", "{{colline_rayon}}")
    militaire = b.v("ObjectType", "Military")
    garde, quatre, zero, deux = b.v("Integer", 0), b.v("Integer", 4), b.v("Integer", 0), b.v("Integer", 2)
    demi, mult = b.v("Float", 0.5), b.v("MathOperator", "Multiply")

    ids = {k: b.id_trigger() for k in ("attente", "cherche", "usure", "encore", "tick", "zone", "besoin", "garde",
                                       "mission")}
    tv = {k: b.v("Trigger", i) for k, i in ids.items()}

    # Recherche des marqueurs de mode toutes les 5 s pendant la première minute (partie ordinaire : rien ensuite)
    b.trigger(ids["attente"], "CORP : attente des marqueurs de mode",
              [b.c("TriggerActiveTime", CompareType=sup_egal, CompareTime=cinq)],
              [b.e("TriggerActivate", Trigger=tv["cherche"])], actif=True)
    b.trigger(ids["cherche"], "CORP : roi de la colline ?",
              [b.c("CanGetObjects", FilterProtoObject=mode_colline, FoundObjects=marqueurs)], [
        b.e("GetPlayers2", IncludeGaia=faux, IncludeSelf=faux, PlayerState=en_jeu, TestPlayer=moi, RelationType=ennemi,
            PlayerList=ennemis),
        b.e("GetPlayers2", IncludeGaia=faux, IncludeSelf=vrai, PlayerState=en_jeu, TestPlayer=moi, RelationType=allie,
            PlayerList=allies),
        b.e("TriggerActivate", Trigger=tv["tick"])],
        [b.e("TriggerActivate", Trigger=tv["usure"])], conditionnel=True)
    b.trigger(ids["usure"], "CORP : guerre d'usure ?",
              [b.c("CanGetObjects", FilterProtoObject=mode_usure, FilterPlayer=moi, FoundObjects=marqueurs)], [
        # Attaques lancées deux fois moins vite : l'IA attend un meilleur rapport de force (chaque perte compte)
        b.e("MathFloat", FirstFloat=IA_DECROISSANCE, MathOperator=mult, SecondFloat=demi, ResultFloat=IA_DECROISSANCE)],
        [b.e("TriggerActivate", Trigger=tv["encore"])], conditionnel=True)
    b.trigger(ids["encore"], "CORP : chercher encore ?", [b.c("GameTime", CompareType=inf_egal, CompareTime=minute)],
              [b.e("TriggerActivate", Trigger=tv["attente"])], conditionnel=True)

    # Colline : toutes les 10 s, s'il y a une zone (annoncée ou active : l'IA s'y place dès l'annonce)
    b.trigger(ids["tick"], "CORP : colline, toutes les 10 s",
              [b.c("TriggerActiveTime", CompareType=sup_egal, CompareTime=dix)], [
        b.e("TriggerActivate", Trigger=tv["tick"]),
        b.e("TriggerActivate", Trigger=tv["zone"])])
    b.trigger(ids["zone"], "CORP : zone en cours ?", [b.c("CanGetObjects", FilterProtoObject=fleche, FoundObjects=objets)], [
        b.e("GetMeanLocation", ObjectList=objets, MeanLocation=colline),
        b.e("TriggerActivate", Trigger=tv["besoin"])], conditionnel=True)

    def present(joueurs, invert=False):
        return b.c("CanGetSquads", invert=invert, FilterPlayerList=joueurs, FilterLocation=colline, FilterRadius=rayon,
                   FilterObjectType=militaire, IgnoreAirUnits=vrai)

    # Zone ennemie ou vide : y aller ; tenue par notre camp : y renvoyer des troupes toutes les 40 s
    b.trigger(ids["besoin"], "CORP : zone à prendre ?", [present(ennemis), present(allies, invert=True)], [
        b.e("CopyInt", IntSource=zero, IntCopy=garde),
        b.e("TriggerActivate", Trigger=tv["mission"])], [
        b.e("IntIncrement", OriginalInt=garde, IncrementedInt=garde),
        b.e("TriggerActivate", Trigger=tv["garde"])], conditionnel=True, ou=True)
    b.trigger(ids["garde"], "CORP : renforcer la zone ?",
              [b.c("CompareInteger", FirstInteger=garde, CompareType=sup_egal, SecondInteger=quatre)], [
        b.e("CopyInt", IntSource=zero, IntCopy=garde),
        b.e("TriggerActivate", Trigger=tv["mission"])], conditionnel=True)
    # Mission demandée au décideur comme le fait le jeu (déclencheurs 2833 / 2824 / 2746), s'il est libre
    b.trigger(ids["mission"], "CORP : mission sur la zone", [
        b.c("CompareString", FirstString=IA_PAS_DE_MISSION, CompareType=egal, SecondString=IA_MISSION_SPECIALE),
        b.c("CompareInteger", FirstInteger=IA_MISSIONS_DECIDEUR, CompareType=inf_egal, SecondInteger=deux)], [
        b.e("CopyString", StringSource=IA_MISSION_LIEU, StringCopy=IA_MISSION_SPECIALE),
        b.e("CopyLocation", LocationSource=colline, LocationCopy=IA_LIEU_MISSION)], conditionnel=True)


def objets() -> str:
    """Objets du module : flèche, icône et marqueur de la colline, marqueur de la guerre d'usure."""
    return f"""  <Patch target="data/objects.xml">
    <!-- Flèche au centre de la zone (celle des tutoriels), rattachée à Gaïa, aussi sur la minicarte -->
    <Copy path="Object[@name='fx_vertArrowPointer_01']" set-name="{FLECHE}" set-dbid="9980" si="roi_colline" />
    <Add parent="Object[@name='{FLECHE}']" si="roi_colline">
      <MinimapIcon size="10">Circle</MinimapIcon>
      <MinimapColor Red="1" Green="0.85" Blue="0.1" />
      <MinimapIconName>capture point :stat</MinimapIconName>
    </Add>
    <!-- Icône de minicarte « point de capture » animée, visible de tous (couleur donnée par le script) -->
    <Copy path="Object[@name='sys_icon_2_01']" set-name="{ICONE}" set-dbid="9981" si="roi_colline" />
    <!-- Balise discrète permanente (zone en cours ou prochaine zone) : petite icône fixe, visible de tous -->
    <Copy path="Object[@name='sys_icon_1_01']" set-name="{BALISE}" set-dbid="9984" si="roi_colline" />
    <Remove path="Object[@name='{BALISE}']/Flag[.='VisibleForOwnerOnly']" si="roi_colline" />
    <Set path="Object[@name='{BALISE}']/MinimapIcon" attribute="size" si="roi_colline">7</Set>
    <Remove path="Object[@name='{ICONE}']/Flag[.='VisibleForOwnerOnly']" si="roi_colline" />
    <Set path="Object[@name='{ICONE}']/MinimapIcon" attribute="size" si="roi_colline">14</Set>
    <!-- Drapeau du moteur (inutilisé par le jeu de base) : dessinées sur la minicarte même dans le brouillard -->
    <Add parent="Object[@name='{BALISE}']" si="roi_colline"><Flag>AlwaysVisibleOnMinimap</Flag></Add>
    <Add parent="Object[@name='{ICONE}']" si="roi_colline"><Flag>AlwaysVisibleOnMinimap</Flag></Add>
    <Add parent="Object[@name='{FLECHE}']" si="roi_colline"><Flag>AlwaysVisibleOnMinimap</Flag></Add>
    <!-- Marqueurs invisibles des modes (lus par le script de l'IA) -->
    <Copy path="Object[@name='fx_creepDisruptionPowerNullRing']" set-name="{MARQUEUR}" set-dbid="9982" si="aneantissement" />
    <Remove path="Object[@name='{MARQUEUR}']/Lifespan" si="aneantissement" />
    <Add parent="Object[@name='{MARQUEUR}']" si="aneantissement">
      <ObjectClass>Object</ObjectClass>
      <Flag>NonCollideable</Flag>
      <Flag>VisibleForOwnerOnly</Flag>
    </Add>
    <Copy path="Object[@name='fx_creepDisruptionPowerNullRing']" set-name="{COLLINE_MARQUEUR}" set-dbid="9983" si="roi_colline" />
    <Remove path="Object[@name='{COLLINE_MARQUEUR}']/Lifespan" si="roi_colline" />
    <Add parent="Object[@name='{COLLINE_MARQUEUR}']" si="roi_colline">
      <ObjectClass>Object</ObjectClass>
      <Flag>NonCollideable</Flag>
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
    b_defense = Bloc(monde, sigs)
    defense(b_defense)
    b_ia = Bloc(vanilla / TS / SCRIPT_IA, sigs, marge=200)
    ia(b_ia, variables_ia(vanilla / TS / SCRIPT_IA))

    out = HEADER + """<!--
Conditions de victoire (cahier des charges §4.2, PLAN G-10) : modes ajoutés à gamemodes.xml, proposés par le salon
avec les autres (il les énumère tous, 19 au plus). Scripts créés depuis ceux de l'escarmouche standard
(<Patch source=…>) + déclencheurs ajoutés ; l'IA d'escarmouche reconnaît les modes par leurs marqueurs.
Voir tools/gen_modes.py.
-->
<Patches>
  <Patch target="data/gamemodes.xml">
""" + mode("CorpAttrition", "CorpAttritionPlayer.triggerscript", "SkirmishWorld.triggerscript", 60200, 60201, "aneantissement") \
        + mode("CorpKingOfTheHill", "SkirmishPlayer.triggerscript", "CorpHillWorld.triggerscript", 60202, 60203, "roi_colline") \
        + mode("CorpDefense", "SkirmishPlayer.triggerscript", "CorpDefenseWorld.triggerscript", 60212, 60213, "defense") + """  </Patch>

""" + objets() + """
  <!-- ANÉANTISSEMENT : guerre d'usure -->
  <Patch target="data/triggerscripts/corpattritionplayer.triggerscript" source="data/triggerscripts/skirmishplayer.triggerscript" si="aneantissement">
    <Set path="." attribute="Name">CorpAttritionPlayer.triggerscript</Set>
""" + b_usure.operations() + """  </Patch>

  <!-- ROI DE LA COLLINE -->
  <Patch target="data/triggerscripts/corphillworld.triggerscript" source="data/triggerscripts/skirmishworld.triggerscript" si="roi_colline">
    <Set path="." attribute="Name">CorpHillWorld.triggerscript</Set>
""" + b_colline.operations() + """  </Patch>

  <!-- DÉFENSE : vagues Covenant -->
  <Patch target="data/triggerscripts/corpdefenseworld.triggerscript" source="data/triggerscripts/skirmishworld.triggerscript" si="defense">
    <Set path="." attribute="Name">CorpDefenseWorld.triggerscript</Set>
""" + b_defense.operations() + """  </Patch>

  <!-- IA : jouer l'objectif du mode (sans effet dans les autres modes : les marqueurs n'y existent pas) -->
  <Patch target="data/triggerscripts/skirmishai_raw_.triggerscript">
""" + b_ia.operations() + """  </Patch>
</Patches>
"""
    (MOD / "patches" / "10-modes.xml").write_text(out, "utf-8")
    print(f"modes écrits -> {MOD / 'patches' / '10-modes.xml'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
