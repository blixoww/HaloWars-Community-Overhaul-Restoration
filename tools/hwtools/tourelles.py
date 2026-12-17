"""Tactiques, tracés balistiques et séquences synchronisées des défenses CORP."""
from copy import deepcopy
from typing import NamedTuple

from . import arsenal
from .patch import load_xml


class Tir(NamedTuple):
    source: str
    projectile: str
    vitesse: int
    periode: float
    salve: tuple
    son: str
    flash: str
    couleur: int
    largeur: float


TIRS = {
    "mitrailleuse": Tir("cpgn_scn11_mgunturret", "machineGun", 145, .32, (.08,.32,.56),
                        "play_weapon_unsc_turret_01", "unsc/warthog/muzzleblast", 0xffdb68, .15),
    "canon": Tir("cpgn_scn11_cannonturret", "heavyCannon", 105, 3, (.20,),
                 "play_unsc_scorpion_cannon", "unsc/scorpion/cannonmuzzleblast_01", 0xff832e, 1.18),
    "rebelle": Tir("creep_rebel_turret", "lightCannon", 90, .95, (.10,.66),
                   "play_unsc_warthog_gauss_cannon", "unsc/warthog/gaussmuzzle_01", 0xff3838, .57),
    "spectre": Tir("cov_bldg_shadeturret", "shadePlasma", 80, .72, (.04,.21,.38,.55),
                   "play_cov_shade_turret_fire", "cov/turret/shademuzzleblast_01", 0x58edff, .21),
}


def salves(vis, cle, tir, animation):
    for f in vis.findall(".//asset[@type='Model']/file"):
        if "turretgun_" in f.text.lower():
            f.text = rf"corp\tourelles\{cle}_gun"
    gun = vis.find("model[@name='Gun']")
    base = gun.find(f"anim[@type='{animation}']/asset")
    flash = ("effects/vehicle_fx/"+tir.flash).replace("/", "\\")
    for suffixe in ("","2","3"):
        anim = gun.find(f"anim[@type='{animation}{suffixe}']")
        asset = deepcopy(base)
        asset[:] = [x for x in asset if x.tag != "tag"]
        for temps in tir.salve:
            for type_tag,nom in (("Particle",flash),("Attack",None),("Sound",tir.son)):
                tag = deepcopy(base.find(f"tag[@type='{type_tag}']"))
                if nom:
                    tag.set("name",nom)
                tag.set("position",str(temps))
                asset.append(tag)
        anim[:] = [asset]


def appliquer(source, ecrire):
    arsenal.materiel(source,ecrire,"unsc",["mitrailleuse","canon","rebelle"])
    arsenal.materiel(source,ecrire,"covenant",["spectre"])
    for cle,tir in TIRS.items():
        cov = cle == "spectre"
        faction = "covenant" if cov else "unsc"
        animation = "ShadePlasmaAttack" if cov else "MachinegunAttack"
        vis = load_xml(source.read(f"art/{faction}/building/turret_01/turret_01.vis"))
        salves(vis,cle,tir,animation)
        ecrire(f"art/corp/tourelles/{cle}.vis",vis)

        tactique = load_xml(source.read(f"data/tactics/{tir.source}_01.tactics"))
        tactique.find("Action/Anim").text = animation
        tactique.find("Weapon/AttackRate").text = str(tir.periode)
        tactique.find("Weapon/Projectile").text = "corp_proj_"+cle
        ecrire(f"data/tactics/corp_bldg_{cle}_01.tactics",tactique)

        nom = tir.projectile.lower()+"_01"
        camp = "cov" if cov else "unsc"
        path = f"art/effects/projectiles/{camp}/{nom}/{nom}"
        trace = load_xml(source.read(path+".vis"))
        trace.find(".//asset/file").text = rf"effects\corp\tir_{cle}"
        ecrire(f"art/corp/tourelles/tir_{cle}.vis",trace)
        fx = load_xml(source.read(path+".pfx"))
        fx.getroot().set("Name",f"effects/corp/tir_{cle}.pfx")
        for i,emetteur in enumerate(fx.findall("ParticleEmitter")):
            couleur = tir.couleur if not i else 0xac65ff
            emetteur.find("ColorData/Type").text = "eSingleColor"
            emetteur.find("ColorData/Color").text = str(couleur-0x1000000)
            emetteur.find("ScaleData/UniformValue").text = str(tir.largeur if not i else .71)
        ecrire(f"art/effects/corp/tir_{cle}.pfx",fx)
