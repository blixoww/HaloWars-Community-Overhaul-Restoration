"""Balancement léger du tronc via la piste de rotation GrannyRootBone."""
import hashlib
import math
import struct
import xml.etree.ElementTree as ET
import zlib

from .sous_bois import BASE, GROUPES, modele

SOURCE = "art/system/marker/highlight_01/highlight_01_spin.uax"
VERSION = "5f5506a870608f6831f065aa91a64b1c73a91373cc820516ab06bc1b9fc8c9db"
# Sélection explicite : pas de bois mort, ni de buisson en accessoire.
AMPLITUDE = {"arcadia/pinetree":.95, "arcadia/swamptree":.78,
             "shieldinterior/treepineswi":1.12, "tree/palm":1.65}


def courbe(original, amplitude, variante, force):
    """Le modèle source contient une seule piste, 10 contrôles quaternion en float32."""
    if not force or hashlib.sha256(original).hexdigest()!=VERSION:
        return None
    data = bytearray(original)
    bloc = memoryview(data)[64:]
    # Les pointeurs, le squelette, la courbe d'échelle identité et les tables restent fixes.
    duree = 4.6 + (variante%5)*.49
    struct.pack_into("<f",bloc,1616+8,duree)
    temps = struct.unpack_from("<10f",bloc,880)
    struct.pack_into("<10f",bloc,880,*(t*duree/temps[-1] for t in temps))
    # Annuler la translation D3I1K8uC8u (vecteurs échelle et origine nuls).
    struct.pack_into("<6f",bloc,10160+4,*([0.0]*6))
    axe = variante*2.39996323
    for i in range(10):
        # Deux contrôles identiques aux extrémités, pour raccorder la spline quadratique.
        phase = math.tau*((min(8,max(1,i))-1)%7)/7
        a = math.sin(phase+.73*variante)
        b = .31*math.sin(2*phase+.41*variante)
        angle = math.radians(amplitude)*force*.5
        x = angle*(a*math.cos(axe)-b*math.sin(axe))
        z = angle*(a*math.sin(axe)+b*math.cos(axe))
        struct.pack_into("<4f",bloc,928+i*16,x,0,z,math.sqrt(1-x*x-z*z))
    struct.pack_into(">I",data,48,zlib.adler32(bloc))
    return bytes(data)


def appliquer(source,force,lire,ecrire,log):
    original = source.read(SOURCE) if source.exists(SOURCE) else b""
    if hashlib.sha256(original).hexdigest()!=VERSION:
        log("Arbres • piste UAX inconnue, arbres statiques conservés")
        return
    total = 0
    for famille,simple,extra,_ in GROUPES:
        if famille not in AMPLITUDE:
            continue
        for i in simple+extra:
            stem = BASE+modele(f"{famille}_{i:02d}")
            if not source.exists(stem+".vis"):
                continue
            tree = lire(stem+".vis")
            racine = tree.getroot().get("defaultmodel")
            model = tree.find(f"model[@name='{racine}']")
            if model is None or model.find("anim") is not None:
                continue
            fichier = model.findtext("component/asset[@type='Model']/file","")
            mesh = "art/"+fichier.lower().replace("\\","/")+".ugx"
            if mesh!=stem+".ugx" or not source.exists(mesh) or b"GrannyRootBone" not in source.read(mesh):
                continue
            nom = f"corp/arbres/{famille.split('/')[-1]}_{i:02d}"
            anim = ET.SubElement(model,"anim",type="Idle",exitAction="Loop",tweenTime="0",tweenToAnimation="")
            asset = ET.SubElement(anim,"asset",type="Anim")
            ET.SubElement(asset,"file").text = nom.replace("/","\\")
            ET.SubElement(asset,"weight").text = "1"
            ecrire("art/"+nom+".uax",courbe(original,AMPLITUDE[famille],i,force))
            ecrire(stem+".vis",tree)
            total += 1
    log(f"Arbres • {total} variantes animées")
