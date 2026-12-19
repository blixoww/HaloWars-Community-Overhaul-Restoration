"""Éclairage et particules reconstruits depuis les archives du joueur (V-01, V-02, V-04, V-09)."""
from copy import deepcopy
import re
import xml.etree.ElementTree as ET

from .patch import load_xml


# Soleil, voûte céleste, brume, inclinaison cible. Garder les directions des ombres
# et une part de la palette propre à chaque carte, notamment les tons verts du Flood.
PALETTES = {
    "ambre": ((255, 190, 132), (123, 165, 221), (202, 152, 108), 36),
    "givre": ((255, 233, 208), (111, 168, 243), (147, 195, 234), 42),
    "aurore": ((255, 216, 173), (98, 178, 210), (114, 173, 174), 41),
    "canopée": ((252, 218, 164), (105, 181, 178), (123, 160, 105), 48),
    "crépuscule": ((255, 174, 123), (122, 142, 223), (124, 129, 173), 30),
    "acier": ((223, 235, 255), (106, 151, 221), (121, 160, 201), 38),
}
CARTES = {
    "ambre": ("blood_gulch", "beasleys_plateau", "labyrinth"),
    "givre": ("frozen_valley", "glacial_ravine_3", "terminal_moraine", "tundra"),
    "aurore": ("fort_deen", "pirth_outskirts", "beaconhill_2"),
    "canopée": ("baron_1_swe", "crevice", "release", "exile"),
    "crépuscule": ("redriver_1", "the_docks"),
    "acier": ("repository", "chasms"),
}


def nombre(n):
    return f"{n:.7g}"


def multiplier(root, path, factor, limite=None):
    """Ne pas écrêter une valeur déjà supérieure au plafond dans l'original."""
    modifications = 0
    for node in root.findall(path):
        old = float(node.text)
        if old <= 0 or (limite and old >= limite):
            continue
        new = min(old * factor, limite) if limite else old * factor
        if new != old:
            node.text = nombre(new)
            modifications += 1
    return modifications


def eclairage(root, palette, force):
    soleil, ciel, brume, angle = PALETTES[palette]
    for tag, cible, ratio in (
        ("sunUnitColor", soleil, .42), ("setTerrainColor", soleil, .60),
        ("hemiTerrainTopColor", ciel, .66), ("hemiUnitTopColor", ciel, .48),
        ("hemiTerrainBottomColor", ciel, .25), ("hemiUnitBottomColor", ciel, .22),
        ("zFogColor", brume, .38), ("SunParticleColor", soleil, .28),
    ):
        node = root.find(tag)
        if node is not None:
            rgb = map(int, node.text.split(","))
            node.text = ",".join(str(round(a + (b - a) * force * ratio)) for a, b in zip(rgb, cible, strict=True))
    sun = root.find("sunInclination")
    old = float(sun.text)
    sun.text = nombre(old + max(-13, min(13, angle - old)) * force)
    for tag, gain, cap in (
        ("SHFillIntensity", -.12, None), ("terrainBumpStrength", .23, 1.85),
        ("sunUnitIntensity", .065, 7.8), ("sunTerrainIntensity", .04, 7.8),
        ("LGTIntensityScale", .34, 1.55), ("LGTParticleIntensityScale", .26, 1.45),
        ("Light/Intensity", .16, 5), ("Light/Radius", .08, 50),
        ("brightMaskThresh", .085, .95), ("bloomIntensity", .08, 5.4),
        ("dofMaxBlurriness", -.48, None), ("zFogIntensity", -.11, None),
    ):
        multiplier(root, tag, 1 + gain * force, cap)


def lumiere(root, palette, force):
    # Variation de la largeur du reflet et de la diffusion autour des hautes lumières.
    # Les ombres absentes restent désactivées. Les unités gardent leur éclairage.
    spec, ombre, diffusion, rebond = {
        "ambre": (.16, .21, -.13, .04),
        "givre": (-.15, .12, .08, .045),
        "aurore": (.22, .20, -.10, .08),
        "canopée": (.28, .27, -.16, .11),
        "crépuscule": (.12, .17, .13, .07),
        "acier": (.18, .16, -.09, .04),
    }[palette]
    for tag,gain,cap in (("terrainSpecularPower",spec,128), ("sunTerrainShadowDarkness",ombre,.18),
                         ("bloomSigma",diffusion,5), ("hemiTerrainIntensity",rebond,.65),
                         ("TerrainAODiffuseIntensity",.085,1.12)):
        multiplier(root, tag, 1 + gain * force, cap)


def balisage(root, scene, reference, force):
    """Paire de lumières fixes en bordure de chaque départ, sans ombre supplémentaire."""
    index = next((i for i, x in enumerate(root) if x.tag == "ObjectPropertyForFLSGen"), len(root))
    count = 0
    for pos in scene.findall("Positions/Position"):
        x, y, z = map(float, pos.get("Position").split(","))
        dx, _, dz = map(float, pos.get("Forward").split(","))
        if dx * dx + dz * dz < .5:
            continue
        for sign, color in ((-1, "255,155,72"), (1, "82,179,255")):
            light = deepcopy(reference)
            centre = (x + 23 * dx + sign * 17 * dz, y + 9, z + 23 * dz - sign * 17 * dx)
            fields = {"Name": f"CORP_Dock_{count}", "Color": color, "Radius": "22",
                      "Position": ",".join(map(nombre, centre)), "Shadows": "false",
                      "Intensity": nombre(2.8 * force), "FarAttnStart": "0.36"}
            for key, value in fields.items():
                light.find(key).text = value
            root.insert(index + count, light)
            count += 1
    return count


def famille(path):
    if not path.startswith("art/effects/") or not path.endswith(".pfx"):
        return None
    rel = path[len("art/effects/"):]
    if re.search(r"cinematic|tutorial|cursor|target|placement|scanbeam|reticle|marker|selection|hourglass|_ui_|preview", rel):
        return None
    if rel.startswith("environment/") and re.search(
            r"steamvent|cranesteam|driftingwisp|fog_|waterfall|mist|snowflakes|snow_largeradius|heavysnow|drift_|dust", rel):
        return "atmosphere"
    if rel.startswith(("building_fx/unsc/damage/", "building_fx/cov/damage/", "fire/", "smoke/")):
        return "incendies"
    if rel.startswith(("building_fx/unsc/", "building_fx/cov/", "building_fx/for/")):
        return "chantiers"
    if rel.startswith("vehicle_fx/") and re.search(r"dust|driving|tiresling|jet|idle|hover|swoosh|light|engine|exhaust|thruster|afterburn", rel):
        return "moteurs"
    if rel.startswith(("impacts/", "macblast/", "carpet_bombing/", "cryo_bomb/", "cleansing/",
                       "canister_shell_blast/", "aegis_bomb/", "gravity_ball/")):
        return "impacts"
    if rel.startswith(("projectiles/plasma/", "projectiles/beam/")) or (
            rel.startswith(("vehicle_fx/cov/", "unit_fx/cov/")) and re.search(r"shield|plasma|energy|beam", rel)):
        return "energie"
    return None


def atmosphere(root, chemin, force):
    """Séparer les plans par la vitesse et la taille sans ajouter de particules."""
    if any(nom in chemin for nom in ("snowflakes", "snow_large", "heavysnow")):
        taille, vitesse, dispersion, opacite = -.07, .13, .22, -.08
    elif "waterfall" in chemin:
        taille, vitesse, dispersion, opacite = .06, .12, .09, -.09
    elif "dust" in chemin or "sand" in chemin or "steam" in chemin:
        taille, vitesse, dispersion, opacite = .09, .04, .18, -.14
    else:
        taille, vitesse, dispersion, opacite = .11, -.09, .12, -.18
    total = 0
    for part in root.findall("ParticleEmitter"):
        data = part.find("EmitterData")
        if (data is None or data.findtext("Loop") != "true" or
                data.findtext("ParticleType") != "eBillBoard" or data.findtext("BlendMode") == "eDistortion" or
                "lightning" in part.get("Name", "").lower()):
            continue
        total += multiplier(part, "ScaleData/UniformValue", 1+force*taille)
        total += multiplier(part, "OpacityData/Value", 1+force*opacite)
        total += multiplier(part, "SpeedData/UniformValue", 1+force*vitesse)
        variance = part.find("SpeedData/UniformValueVariance")
        if variance is not None and float(variance.text) == 0:
            variance.text = nombre(force*dispersion*float(part.findtext("SpeedData/UniformValue", "0")))
            total += 1
    return total


def couche(root, groupe, force):
    """Un seul écho par impact ou halo par balise. Réutilise les courbes et textures locales."""
    if groupe not in ("impacts", "chantiers", "moteurs"):
        return 0
    onde = groupe == "impacts"
    if not onde and "blinkinglight" not in root.get("Name", "").lower():
        return 0
    for original in root.findall("ParticleEmitter"):
        data = original.find("EmitterData")
        nom = original.get("Name", "").lower()
        if data is None or data.findtext("BlendMode") != "eAdditive" or data.findtext("ParticleType") != "eBillBoard":
            continue
        if not 1 <= int(data.findtext("MaxParticles", "0")) <= 2:
            continue
        if onde and (nom != "shockwave" or data.findtext("Loop") != "false"):
            continue
        if not onde and nom != "glow":
            continue
        clone = deepcopy(original)
        clone.set("Name", "CORP_Echo" if onde else "CORP_Halo")
        if onde:
            delay = clone.find("EmitterData/StartDelay")
            delay.text = nombre(float(delay.text) + .16)
            multiplier(clone, "EmitterData/ParticleLife", 1.26)
        multiplier(clone, "ScaleData/UniformValue", 1.42 if onde else 2.15)
        multiplier(clone, "OpacityData/Value", (.32 if onde else .16) * force)
        multiplier(clone, "OpacityData/ValueVariance", .1 * force)
        buffer = clone.find("EmitterData/LightBuffer")
        if buffer is not None:
            buffer.text = "false"
        root.append(clone)
        return 1
    return 0


def particules(root, groupe, force, riche):
    """Respecter les limites d'émission et les courbes d'origine. Ne jamais rallonger un flash."""
    total = 0
    for emitter in root.findall("ParticleEmitter"):
        data = emitter.find("EmitterData")
        if data is None or data.findtext("BlendMode") == "eDistortion":
            continue
        nom = emitter.get("Name", "").lower()
        kind = data.findtext("ParticleType", "")
        if "Decal" in kind or "Parent" in kind or re.search("parent|distort|refraction|heat|dummy", nom):
            continue
        add = data.findtext("BlendMode") == "eAdditive"
        fumee = bool(re.search("smoke|dust|steam|vapor|mist|puff|snow|dirt", nom))
        etincelle = bool(re.search("spark|ember|shard|debris|chunk", nom))
        flash = bool(re.search("flash|flare|strobe", nom))
        onde = "shock" in nom or "wave" in nom
        # Taille, durée de vie et intensité. Les traînées et faisceaux gardent leur géométrie.
        taille, vie, lueur = {
            "chantiers": (.14, .04, .23), "energie": (.095, 0, .24),
            "incendies": (.12, .08, .14), "moteurs": (.13, .08, .17),
            "impacts": (.13, .08, .16),
        }[groupe]
        if fumee:
            taille, vie, lueur = .14, .18, 0
        if etincelle:
            taille, vie, lueur = .12, .24, .24
        if onde:
            taille, vie, lueur = .19, .12, .04
        if flash:
            taille, vie, lueur = 0, 0, 0
        if "billboard" not in kind.lower() and kind != "eUpfacing":
            taille = vie = 0
        if taille:
            total += multiplier(emitter, "ScaleData/UniformValue", 1 + taille * force)
        if vie and riche:
            total += multiplier(data, "ParticleLife", 1 + vie * force, 7)
        if etincelle and riche and data.findtext("Loop") == "false" and not flash:
            total += multiplier(data, "Velocity", 1 + .15 * force)
        if lueur and (add or etincelle or "fire" in nom):
            total += multiplier(emitter, "IntensityData/Value", 1 + lueur * force, 40)
            if data.findtext("LightBuffer") == "true":
                total += multiplier(data, "LightBufferIntensityScale", 1 + .16 * force, 1.6)
        if fumee and taille:
            total += multiplier(emitter, "OpacityData/Value", 1 - .12 * force)
    if riche:
        total += couche(root, groupe, force)
    return total


FUMEE = "effects/corp/alerte_moteur"
MODELE = "art/effects/building_fx/unsc/damage/loopingsmokefire_02.pfx"


def alerte(source, force):
    """Un filet de fumée avant l'incendie. Aucune flamme ni braise à ce stade."""
    tree = load_xml(source.read(MODELE))
    root = tree.getroot()
    root.set("Name", FUMEE + ".pfx")
    smoke = root.find("ParticleEmitter[@Name='smoke']")
    if smoke is None:
        raise ValueError("Émetteur de fumée introuvable")
    root[:] = [smoke]
    for tag, value in {"EmitterData/ParticleLife": "2.4", "EmitterData/EmissionRate": "2",
                       "EmitterData/MaxParticles": "10", "ScaleData/UniformValue": "2.2",
                       "OpacityData/Value": nombre(.24 * force), "OpacityData/ValueVariance": nombre(.05 * force)}.items():
        smoke.find(tag).text = value
    return tree


def appliquer(source, reglages, chemins, lire, ecrire, log=print):
    """Les cartes restent propres à l'escarmouche. Les effets communs suivent les modèles du jeu."""
    force = reglages["intensite"] / 100
    if not force:
        return
    from . import arbres, eau, nature, sous_bois, vent
    if reglages["vent"]:
        vent.appliquer(source, force, ecrire, log, penombre=reglages["ombres"])
    if reglages["ombres"]:
        vent.appliquer(source, force, ecrire, log, ombres=True)
    eau.appliquer(source, reglages, force, ecrire, log)
    if reglages["arbres"]:
        arbres.appliquer(source, force, lire, ecrire, log)
    if reglages["sous_bois"]:
        sous_bois.appliquer(source, reglages["dense"], lire, ecrire)
    nature.appliquer(source, reglages, force, ecrire)
    if reglages["ambiance"] or reglages["balisage"] or reglages["lumiere"]:
        ref = "scenario/skirmish/design/chasms/chasms.gls"
        light = load_xml(source.read(ref)).find("Light[Type='omni']") if reglages["balisage"] else None
        for palette, cartes in CARTES.items():
            for carte in cartes:
                stem = f"scenario/skirmish/design/{carte}/{carte}"
                path = stem + ".gls"
                tree = lire(path)
                if reglages["ambiance"]:
                    eclairage(tree.getroot(), palette, force)
                if reglages["lumiere"]:
                    lumiere(tree.getroot(), palette, force)
                if light is not None:
                    scene = load_xml(source.read(stem + ".scn"))
                    balisage(tree.getroot(), scene, light, force)
                ecrire(path, tree)
    for path in chemins:
        groupe = famille(path)
        if groupe and reglages[groupe]:
            tree = lire(path)
            if groupe == "atmosphere":
                modifie = atmosphere(tree.getroot(), path, force)
            else:
                modifie = particules(tree.getroot(), groupe, force, reglages["persistants"])
            if modifie:
                ecrire(path, tree)
    if reglages["degats"]:
        added = False
        for dossier, noms in (("unsc/vehicle", ("warthog", "gremlin", "rhino")),
                              ("covenant/vehicle", ("ghost", "wraith")), ("covenant/air", ("banshee", "vampire"))):
            for nom in noms:
                path = f"art/{dossier}/{nom}_01/{nom}_01.dmg"
                tree = lire(path)
                events = tree.findall("percentagebased/event")
                if len(events) < 4 or len(events[1]):
                    continue
                feu = events[2].find("action[@type='attachparticle']")
                if feu is None or not feu.text:
                    continue
                ET.SubElement(events[1], "action", type="attachparticle", effect=FUMEE.replace("/", "\\")).text = feu.text
                ecrire(path, tree)
                added = True
        if added:
            ecrire("art/" + FUMEE + ".pfx", alerte(source, force))
