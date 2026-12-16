"""Bases vivantes. Animations décoratives sur les seules structures terminées."""
import xml.etree.ElementTree as ET
from .patch import load_xml

# Source en jeu, émetteur, débit, durée de la salve, repos, taille, opacité, plafond.
EFFETS = {
    "vapeur": ("unsc/commandcenter/steam_01", "Emitter0", 5, 1.8, 7, 2.4, .32, 14),
    "soudure": ("unsc/commandcenter/weldingspark_01", "sparks", 36, .22, 4, .19, .8, 10),
    "veille": ("unsc/commandcenter/yellowblinkinglight_01", "glowR", 8, .26, 1.6, 1, .6, 3),
    "flux": ("cov/barracks/godrays_01", "beamNEW", 5, 1.7, 4, 2.8, .34, 12),
    "prisme": ("cov/heavyfactory/researchfx_01", "rays", 12, 1.2, 3, .85, .5, 16),
}
BATIMENTS = {
    "unsc": {
        "command": (3, ("vapeur", "veille")), "barracks": (1, ("veille", "vapeur")),
        "vehicledepot": (1, ("soudure", "vapeur")), "reactor": (2, ("vapeur", "veille")),
        "airpad": (1, ("vapeur", "soudure")), "fieldarmory": (1, ("soudure", "veille")),
    },
    "covenant": {
        "builder": (3, ("flux", "prisme")), "temple": (4, ("flux",)),
        "barracks": (1, ("prisme",)), "heavyfactory": (1, ("prisme", "flux")),
        "lightfactory": (1, ("prisme",)), "shieldgen": (1, ("flux",)),
        "supplydepot": (2, ("prisme",)),
    },
}


def effet(source, cle):
    nom, emitter, rate, duree, pause, taille, opacite, cap = EFFETS[cle]
    tree = load_xml(source.read(f"art/effects/building_fx/{nom}.pfx"))
    root = tree.getroot()
    part = root.find(f"ParticleEmitter[@Name='{emitter}']")
    if part is None:
        raise ValueError(f"{nom} : émetteur absent")
    root[:] = [part]
    root.set("Name", f"effects/corp/base_{cle}.pfx")
    for tag, value in {"EmissionRate": rate, "EmissionRateVar": 0, "MaxParticles": cap,
                       "MaxParticlesVar": 0, "Loop": "true", "EmissionTime": duree,
                       "LoopDelay": pause, "LoopDelayVar": pause * .32, "StartDelay": .7,
                       "StartDelayVar": .6, "KillImmediatelyOnRelease": "true"}.items():
        part.find("EmitterData/" + tag).text = str(value)
    part.find("ScaleData/UniformValue").text = str(taille)
    part.find("OpacityData/Value").text = str(opacite)
    part.find("OpacityData/ValueVariance").text = "0"
    if cle == "soudure":
        part.find("EmitterData/ParticleLifeVar").text = "0.12"
    return tree


def appliquer(source, options, lire, ecrire):
    actifs = set()
    for faction, liste in BATIMENTS.items():
        if not options[faction]:
            continue
        for famille, (niveaux, effets) in liste.items():
            for niveau in range(1, niveaux + 1):
                nom = f"{famille}_{niveau:02d}"
                path = f"art/{faction}/building/{nom}/{nom}.vis"
                if not source.exists(path):
                    continue
                tree = lire(path)
                modele = tree.getroot().get("defaultmodel")
                composant = tree.find(f"model[@name='{modele}']/component")
                if composant is None:
                    continue
                points = [p for p in composant.findall("point") if p.get("pointType") == "Impact" and p.get("bone")]
                if not points:
                    continue
                # Utiliser deux ancrages distincts du maillage, sans déplacer les points d'impact.
                index = list(composant).index(points[0])
                for i, (cle, point) in enumerate(zip(effets, points if options["dense"] else points[:1])):
                    attache = ET.Element("attach", type="ParticleFile", name="effects\\corp\\base_" + cle,
                                         tobone=point.get("bone"), syncanims="false", disregardorient="false")
                    composant.insert(index + i, attache)
                    actifs.add(cle)
                ecrire(path, tree)
    for cle in sorted(actifs):
        ecrire(f"art/effects/corp/base_{cle}.pfx", effet(source, cle))
