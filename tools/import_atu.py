"""Importe des troupes du mod « All The Units » (ATU) dans le module forces-speciales (PLAN R-20).

Usage : python tools/import_atu.py [archive.zip]

Pour chaque escouade listée dans modules/forces-speciales/atu/selection.json, l'outil reprend dans l'archive du
mod tout ce dont elle a besoin et que le jeu n'a pas déjà :
  - escouades et objets (unités, projectiles, effets…) absents du jeu, par fermeture sur les noms cités ;
  - fichiers .tactics, types d'armes (weapontypes.xml), fichiers de physique ;
  - fichiers graphiques (.vis, modèles, animations, effets, textures), suivis dans les .vis, .pfx, .dmg et dans
    les chaînes des modèles .ugx.
Un fichier du mod qui REMPLACE un fichier du jeu (même chemin, autre contenu) n'est jamais repris : celui du jeu
sert (les unités du jeu ne changent pas). Les XML du mod contiennent quelques balises mal fermées : corrigées
quand c'est possible, sinon l'objet est signalé.

Sorties : modules/forces-speciales/atu/{objets,escouades,armes}.xml (lus par gen_forces_speciales.py) et les
fichiers sous modules/forces-speciales/files/ ; atu/rapport.txt liste ce qui a été repris et les manques.
"""
from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VAN = ROOT / "_vanilla"
MOD = ROOT / "modules" / "forces-speciales"
ATU = MOD / "atu"
ZIP = Path.home() / "Documents" / "All The Units Solid adds and Campaign-1-4-1640922605.zip"
PRE = "All The Units/"
EXTS = (".vis", ".ugx", ".uax", ".pfx", ".dmg", ".ddx", ".lgt", ".tfx")
DONNEES_ART = (".vis", ".pfx", ".dmg", ".lgt", ".tfx")  # fichiers texte qui citent d'autres fichiers


def blocs(texte: str, balise: str) -> dict[str, str]:
    return {m.group(1): m.group(0) for m in re.finditer(rf'<{balise} name="([^"]+)".*?</{balise}>', texte, re.S)}


def reparer(bloc: str) -> ET.Element:
    """Balises fermantes fautives du mod (<AggroDistance>0</AggrocDistance>) : fermées sur l'ouvrante."""
    try:
        return ET.fromstring(bloc)
    except ET.ParseError:
        pass
    b = re.sub(r"<([A-Za-z]+)([^<>/]*)>([^<>]*)</[A-Za-z]+>", lambda m: f"<{m[1]}{m[2]}>{m[3]}</{m[1]}>", bloc)
    return ET.fromstring(b)


# Type d'arme non défini → type du jeu de l'arme équivalente (tactiques du Hornet, du Banshee, du Vulture…)
TYPES_ARMES = {
    "HornetTurret": "SmallArms", "HornetMissileLaunhcer": "Missile", "SpartanLaser": "Beam",
    "BansheePlasmaCannon": "AASmallArms", "BansheeFuelRodCannon": "BansheeFuelRod", "Crash": "Basic",
    "WraithMortar": "Explosive", "Needler": "AASmallArms", "needler": "AASmallArms", "SuperCombine": "Explosive",
    "GhostRam": "WarthogRam", "VultureMissles": "AntiAir", "VultureCannon": "Explosive", "VultureBarrage": "Basic",
    "RocketLauncher": "Grenade", "Shotgun": "SmallArms", "GrenadeLauncher": "Grenade", "PulseCannon": "AASmallArms",
    "MortarCannon": "Explosive", "HeavyPlasma": "Explosive", "Cannon": "Explosive", "Plasma": "AASmallArms",
    "plasma": "AASmallArms", "HeavyNeedler": "AASmallArms", "leaderPower": "LeaderPower",
}


def main() -> int:
    archive = Path(sys.argv[1]) if len(sys.argv) > 1 else ZIP
    sel = json.loads((ATU / "selection.json").read_text("utf-8"))
    z = zipfile.ZipFile(archive)
    zi = {i.filename[len(PRE):].lower(): i for i in z.infolist() if i.filename.startswith(PRE) and not i.is_dir()}
    lire = lambda rel: z.read(zi[rel.lower()])  # noqa: E731

    van_fichiers = {p.relative_to(VAN).as_posix().lower(): p for p in (VAN / "art").rglob("*") if p.is_file()}
    van_fichiers.update({p.relative_to(VAN).as_posix().lower(): p for p in (VAN / "data").rglob("*") if p.is_file()})
    van_fichiers.update({p.relative_to(VAN).as_posix().lower(): p for p in (VAN / "physics").rglob("*") if p.is_file()})

    def etat(rel: str) -> str:
        """« jeu » (seul le jeu l'a, ou identique), « mod » (nouveau), « remplace » (le mod le change), « absent »."""
        k = rel.lower()
        if k in zi and k in van_fichiers:
            return "jeu" if zi[k].file_size == van_fichiers[k].stat().st_size else "remplace"
        return "mod" if k in zi else ("jeu" if k in van_fichiers else "absent")

    a_txt = lambda n: lire(f"data/{n}").decode("utf-8", "ignore")  # noqa: E731
    a_obj, a_sq = blocs(a_txt("objects.xml"), "Object"), blocs(a_txt("squads.xml"), "Squad")
    v_obj = blocs((VAN / "data/objects.xml").read_text("utf-8", "ignore"), "Object")
    v_sq = blocs((VAN / "data/squads.xml").read_text("utf-8", "ignore"), "Squad")
    a_obj_l = {k.lower(): k for k in a_obj}
    a_sq_l = {k.lower(): k for k in a_sq}
    v_noms = {k.lower() for k in v_obj} | {k.lower() for k in v_sq}
    a_armes = {m.group(1): m.group(0) for m in re.finditer(r"<WeaponType>\s*<Name>([^<]+)</Name>.*?</WeaponType>",
                                                          a_txt("weapontypes.xml"), re.S)}
    v_armes = set(re.findall(r"<WeaponType>\s*<Name>([^<]+)</Name>", (VAN / "data/weapontypes.xml").read_text("utf-8")))

    v_caps = set(re.findall(r'<Ability Name="([^"]+)"', (VAN / "data/abilities.xml").read_text("utf-8")))
    objets, escouades, armes, fichiers, manques, ecartes = {}, {}, {}, {}, [], []
    a_faire = [("squad", n) for n in sel["escouades"]]

    def noms_cites(el: ET.Element):
        for x in el.iter():
            for t in [x.text or "", *x.attrib.values()]:
                t = t.strip()
                if t and " " not in t and len(t) < 120:
                    yield t

    def suivre_noms(el: ET.Element):
        for t in noms_cites(el):
            k = t.lower()
            if k in v_noms:
                continue
            if k in a_obj_l and a_obj_l[k] not in objets:
                a_faire.append(("object", a_obj_l[k]))
            elif k in a_sq_l and a_sq_l[k] not in escouades:
                a_faire.append(("squad", a_sq_l[k]))

    def fichier(rel: str, pourquoi: str) -> None:
        rel = rel.replace("\\", "/").strip("/")
        k = rel.lower()
        if k in fichiers:
            return
        e = etat(rel)
        if e == "jeu":
            return
        if e == "remplace":
            ecartes.append(f"{rel} (cité par {pourquoi}) : le mod remplace le fichier du jeu → celui du jeu")
            return
        if e == "absent":
            manques.append(f"{rel} (cité par {pourquoi})")
            return
        fichiers[k] = (zi[k].filename[len(PRE):], zi[k].filename[len(PRE):])
        brut = lire(rel)
        ext = Path(k).suffix
        if ext in DONNEES_ART:
            texte = brut.decode("utf-8", "ignore")
            for ref in set(re.findall(r'(?:>|")([A-Za-z0-9_\-. ]+(?:\\[A-Za-z0-9_\-. ]+)+)(?:<|")', texte)):
                art_ref(ref, rel)
        elif ext == ".ugx":
            # textures citées avec « \ » ou « / » (Falcon : /unsc/air/falcon_01/falcon_01_df, jamais reprises avant :
            # le jeu ne les trouvait qu'avec Anders, dont l'archive les contient)
            for ref in set(re.findall(rb"[A-Za-z0-9_\-]*(?:[\\/][A-Za-z0-9_\-.]+)+", brut)):
                art_ref(ref.decode("ascii", "ignore"), rel, discret=True)

    def renommer(rel: str, pourquoi: str) -> str:
        """Fichier du jeu que le mod corrige (modèle d'une unité coupée…) : repris à côté, préfixé atu_."""
        d, f = rel.rsplit("/", 1)
        nouveau = f"{d}/atu_{f}"
        k = nouveau.lower()
        if k not in fichiers:
            fichiers[k] = (zi[rel.lower()].filename[len(PRE):], nouveau)
            brut = lire(rel)
            if Path(k).suffix in DONNEES_ART:
                for ref in set(re.findall(r'(?:>|")([A-Za-z0-9_\-. ]+(?:\\[A-Za-z0-9_\-. ]+)+)(?:<|")',
                                          brut.decode("utf-8", "ignore"))):
                    art_ref(ref, nouveau)
        return nouveau

    def art_ref(ref: str, depuis: str, discret: bool = False) -> None:
        r = ref.replace("\\", "/").strip("/").lower()
        r = r[4:] if r.startswith("art/") else r
        base = re.sub(r"\.(tga|dds|ddx|ugx|uax|pfx|vis|dmg|lgt|tfx)$", "", r)
        # Tous les fichiers de ce nom (modèle .ugx ET .vis homonyme…) : s'arrêter au premier (.vis) laissait les
        # Commandos sans modèle (invisibles) et des Brutes sans pièces. Un .vis seul n'est suivi qu'à défaut d'autre.
        explicite = r[len(base):] if r[len(base):] in EXTS else ""  # extension écrite (.tga → .ddx : non)
        trouves = [ext for ext in EXTS if (not explicite or ext == explicite) and etat(f"art/{base}{ext}") != "absent"]
        if trouves:
            for ext in [e for e in trouves if e != ".vis"] or trouves:
                fichier(f"art/{base}{ext}", depuis)
            return
        if not discret:
            manques.append(f"art/{base}.* (cité par {depuis})")

    while a_faire:
        genre, nom = a_faire.pop()
        if genre == "squad":
            choisie = nom in sel["escouades"]
            if nom in escouades or (nom.lower() in v_noms and not choisie):
                continue
            try:
                el = reparer(a_sq[nom])
            except (KeyError, ET.ParseError) as e:
                manques.append(f"escouade {nom} : {e}")
                continue
            if nom.lower() in v_noms:  # nom du jeu : l'escouade du mod est reprise sous un autre nom
                el.set("name", f"atu_{nom}")
            escouades[nom] = el
            suivre_noms(el)
            continue
        if nom in objets or nom.lower() in v_noms:
            continue
        try:
            el = reparer(a_obj[nom])
        except ET.ParseError as e:
            manques.append(f"objet {nom} : XML illisible ({e})")
            continue
        objets[nom] = el
        suivre_noms(el)
        # capacité inconnue du jeu (et du mod) : retirée, sinon le jeu cherche une capacité absente
        cap = (el.findtext("AbilityCommand") or "").strip()
        if cap and cap not in v_caps:
            el.remove(el.find("AbilityCommand"))
            ecartes.append(f"capacité {cap} (objet {nom}) : inconnue du jeu → retirée")
        vis = (el.findtext("Visual") or "").strip()
        if vis:
            rel = "art/" + vis.replace("\\", "/")
            if etat(rel) == "remplace":
                el.find("Visual").text = renommer(rel, f"objet {nom}")[4:].replace("/", "\\")
            else:
                art_ref(vis, f"objet {nom}")
        for tag, dossier, ext in (("Tactics", "data/tactics/", ""), ("PhysicsInfo", "physics/", ".physics")):
            v = (el.findtext(tag) or "").strip()
            if not v:
                continue
            rel = f"{dossier}{v}{ext}"
            if etat(rel) == "remplace" and tag == "Tactics":
                rel = renommer(rel, f"objet {nom}")
                el.find(tag).text = rel.rsplit("/", 1)[1]
                fichiers[rel.lower()] = (fichiers[rel.lower()][0], rel)
            if rel.lower() in fichiers or etat(rel) == "mod":
                if etat(rel) == "mod":
                    fichier(rel, f"objet {nom}")
                fichier(rel, f"objet {nom}")
                if tag == "Tactics":
                    tac = reparer(z.read(PRE + fichiers[rel.lower()][0]).decode("utf-8", "ignore").split("?>", 1)[-1])
                    suivre_noms(tac)
                    for w in tac.iter("WeaponType"):
                        w = (w.text or "").strip()
                        if w and w not in v_armes and w in a_armes:
                            armes[w] = a_armes[w]
            elif etat(rel) == "remplace":
                ecartes.append(f"{rel} (objet {nom}) : le mod remplace le fichier du jeu → celui du jeu")
            elif etat(rel) == "absent":  # fichier cité que le mod ne fournit pas : retiré (sans effet en jeu)
                el.remove(el.find(tag))
                ecartes.append(f"{rel} (objet {nom}) : absent du mod → {tag} retiré")

    # Icônes (images personnalisées du mod) : hud_menu_unsc/cov.xml associent un nom (unité, escouade,
    # technologie) à une texture ; reprises pour les escouades choisies et leurs unités
    icones = {}
    for fac in ("unsc", "cov"):
        hud = lire(f"art/ui/flash/hud/hud_menu/hud_menu_{fac}.xml").decode("utf-8", "ignore")
        for m in re.finditer(r'<Icon ([^>]*)>([^<]*)<', hud):
            at = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1)))
            typ, tex, owner, val = at.get("type"), at.get("texture"), at.get("owner", ""), m.group(2)
            if typ not in ("uniticon", "unitselection") or (owner not in escouades and owner not in objets):
                continue
            ic = icones.setdefault(owner, {"faction": "cov" if owner.lower().startswith("cov") else "unsc"})
            if typ == "unitselection":
                ic["selection"] = val.strip()
            elif tex:
                rel = "art/" + tex.replace("\\", "/")[4:] + ".ddx" if tex.lower().startswith("art\\") else ""
                if rel and etat(rel) in ("mod", "jeu"):
                    if etat(rel) == "mod":
                        fichier(rel, f"icône {owner}")
                    ic["texture"] = tex
    (ATU / "icones.json").write_text(json.dumps(icones, indent=1, ensure_ascii=False) + "\n", "utf-8")

    # Sorties
    ATU.mkdir(exist_ok=True)
    ecrire = lambda f, racine, els: (ATU / f).write_text(  # noqa: E731
        f"<{racine}>\n" + "\n".join(ET.tostring(e, "unicode").strip() for e in els) + f"\n</{racine}>\n", "utf-8")
    ecrire("objets.xml", "Objects", objets.values())
    ecrire("escouades.xml", "Squads", escouades.values())
    (ATU / "armes.xml").write_text("<WeaponTypes>\n" + "\n".join(armes.values()) + "\n</WeaponTypes>\n", "utf-8")
    dest = MOD / "files"
    # Types d'armes qu'All The Units cite sans les définir (ni le jeu) : l'arme ne faisait aucun dégât (roquettes du
    # Pélican lance-roquettes…) → type du jeu de l'arme équivalente
    definis = v_armes | set(armes)
    corriges = set()

    def corrige(m: re.Match) -> str:
        t = m.group(1)
        if t in definis:
            return m.group(0)
        n = TYPES_ARMES.get(t, "Basic")
        corriges.add(f"{t} → {n}")
        return f"<WeaponType>{n}</WeaponType>"
    def textures_sans_separateur(brut: bytes, dest: Path, rel: str) -> bytes:
        """Texture citée sans « \\ » ni « / » initial (marines du Falcon : « unsc/infantry/... ») : le jeu ne la
        trouve pas (modèle blanc). Le .ugx ne peut pas changer de longueur : le nom devient « /chemin » en ôtant un
        « _ » du nom de fichier, et la texture est recopiée sous ce nom."""
        for m in set(re.findall(rb"(?<=\x00)([A-Za-z][A-Za-z0-9_]*(?:/[A-Za-z0-9_]+)+_(?:df|xf|nm|sp|em|op))(?=\x00)", brut)):
            ref = m.decode()
            d, f = ref.rsplit("/", 1)
            racine, suf = f[:-3], f[-3:]
            if "_" not in racine:
                continue
            i = racine.index("_")
            nouveau = f"/{d}/{racine[:i]}{racine[i + 1:]}{suf}"
            assert len(nouveau) == len(ref)
            src_tex = f"art/{ref}.ddx"
            if src_tex.lower() in zi and etat(src_tex) == "mod":
                donnees = lire(src_tex)
            elif (VAN / src_tex).is_file():
                donnees = (VAN / src_tex).read_bytes()
            else:
                manques.append(f"{src_tex} (texture de {rel})")
                continue
            sortie = dest / f"art{nouveau}.ddx"
            sortie.parent.mkdir(parents=True, exist_ok=True)
            sortie.write_bytes(donnees)
            brut = brut.replace(b"\x00" + m + b"\x00", b"\x00" + nouveau.encode() + b"\x00")
            corriges.add(f"texture {ref} → {nouveau} ({rel})")
        return brut

    for k, (src, rel) in fichiers.items():
        cible = dest / rel
        cible.parent.mkdir(parents=True, exist_ok=True)
        brut = z.read(PRE + src)
        if k.endswith(".tactics"):
            brut = re.sub(r"<WeaponType>\s*([^<\s]+)\s*</WeaponType>", corrige, brut.decode("utf-8", "ignore")).encode("utf-8")
        elif k.endswith(".ugx"):
            brut = textures_sans_separateur(brut, dest, rel)
        cible.write_bytes(brut)
    taille = sum(zi[src.lower()].file_size for src, _ in fichiers.values())
    rapport = [f"Escouades : {len(escouades)} — {', '.join(sorted(escouades))}",
               f"Objets : {len(objets)} — {', '.join(sorted(objets))}",
               f"Types d'armes : {len(armes)} — {', '.join(sorted(armes))}",
               f"Fichiers : {len(fichiers)} ({taille / 1e6:.1f} Mo)", "", "Types d'armes corrigés :", *sorted(corriges), "", "Écartés :", *sorted(set(ecartes)),
               "", "Manques :", *sorted(set(manques)), "", "Fichiers :", *sorted(r for _, r in fichiers.values())]
    (ATU / "rapport.txt").write_text("\n".join(rapport) + "\n", "utf-8")
    print("\n".join(rapport[:4]))
    print(f"écartés : {len(set(ecartes))}, manques : {len(set(manques))} → {ATU / 'rapport.txt'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
