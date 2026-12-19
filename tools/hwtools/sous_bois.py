"""Décors au pied des arbres. Un seul modèle sans simulation par variante sélectionnée."""
import xml.etree.ElementTree as ET

BASE = "art/environment/"
# La végétation basse est attachée à la racine du tronc, jamais aux unités.
# Les variantes supplémentaires s’activent en mode dense.
GROUPES = (
    ("arcadia/pinetree", (8,9), (10,11), ("herbe","buisson")),
    ("arcadia/swamptree", (1,3,5), (2,4,6), ("jungle","herbe","jungle")),
    ("shieldinterior/treepineswi", (1,3,6), (2,4,5,7), ("touffe","herbe","buisson")),
    ("tree/palm", (1,4,6), (2,3,5), ("buisson","touffe","herbe")),
    ("harvest/treedead01lrg", (1,), (2,), ("galet",)),
    ("harvest/treedead02lrg", (1,), (), ("galet",)),
    ("harvest/treedead02med", (), (2,3), ("galet",)),
    ("shieldexterior/deadtree", (1,3,5,7), (2,4,6,8), ("basalte",)),
)
# Ressources parfois absentes des archives déjà chargées en escarmouche.
MODELES = {
    "herbe": ("grass/grass_01", "grass/grass_01/grass01", ("df","op")),
    "buisson": ("tree/bush_05", "tree/bush_05/bush05", ("df","op")),
    "jungle": ("arcadia/plantjunglegrass_01", "arcadia/plantjunglegrass_01/junglegrass01", ("df",)),
    "touffe": ("shieldinterior/plantgrassclump_01", "shieldinterior/treechoinana_01/choiplants",
               ("df","nm","op","sp")),
    "galet": ("harvest/rock01sml_02", "harvest/rock01xlrg_01/rock01xlrg_01", ("df","nm","sp")),
    "basalte": ("shieldexterior/rock04darksm_01","shieldexterior/rock03dark_01/rock03dark",("df",)),
}


def modele(dossier):
    return dossier+"/"+dossier.split("/")[-1]


def ressources(nom):
    dossier,base,canaux = MODELES[nom]
    yield BASE+modele(dossier)+".ugx"
    for canal in canaux:
        yield BASE+base+"_"+canal+".ddx"
    if nom=="basalte":
        for canal in ("nm","sp"):
            yield BASE+"shieldinterior/rock01large_01/rock01large_01_"+canal+".ddx"


def appliquer(source, dense, lire, ecrire):
    copies = set()
    for tronc, simple, supplement, options in GROUPES:
        for i in simple + (supplement if dense else ()):
            path = BASE+modele(f"{tronc}_{i:02d}")+".vis"
            if not source.exists(path):
                continue
            tree = lire(path)
            racine = tree.getroot().get("defaultmodel")
            comp = tree.find(f"model[@name='{racine}']/component")
            if comp is None:
                continue
            parent = comp.findtext("asset[@type='Model']/file")
            if not parent:
                continue
            mesh = "art/"+parent.replace("\\","/").lower()+".ugx"
            if not source.exists(mesh) or b"GrannyRootBone" not in source.read(mesh):
                continue
            nom = options[(i-1)%len(options)]
            fichiers = list(ressources(nom))
            if not all(source.exists(f) for f in fichiers):
                continue
            copies.update(fichiers)
            ref = ("environment/"+modele(MODELES[nom][0])).replace("/","\\")
            assise = ET.Element("attach",type="ModelFile",name=ref,tobone="GrannyRootBone",
                                frombone="GrannyRootBone",syncanims="false",disregardorient="false")
            index = next((j for j,x in enumerate(comp) if x.tag=="point"),len(comp))
            comp.insert(index,assise)
            ecrire(path,tree)
    for f in sorted(copies):
        ecrire(f,source.read(f))
