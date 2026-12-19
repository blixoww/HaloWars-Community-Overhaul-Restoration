"""Vagues périodiques et reflets. Laisser intacts les masques de rive et l'opacité."""
import math
import struct
import zlib

from .infirmerie import crc_entete

BASE = "art/environment/"
# Nombre entier de périodes spatiales et temporelles. Le moteur lit 30 trames en boucle.
VAGUES = {
    "arcadia/ocean_01/ocean_01_nm.xpr": ((2,1,1,15),(-3,4,2,8),(9,3,-3,4)),
    "shieldinterior/lake_01/lake_01_nm.xpr": ((1,2,-1,7),(4,-3,1,5),(7,6,2,3)),
    "shieldinterior/lake_03/wave1_nm.xpr": ((2,-1,1,8),(3,4,-2,4),(-5,7,3,2)),
    "shieldinterior/redriver_01/lake_01_nm.xpr": ((1,4,2,11),(-2,7,3,6),(6,2,1,4)),
}

# Puissance spéculaire, réflectivité, netteté, Fresnel et exposant angulaire.
REFLETS = {
    "arcadia/water_01": (360,.94,.66,.13,4.2),
    "shieldinterior/lake_01": (340,.79,.87,.17,2.4),
    "shieldinterior/mazelake_01": (16,.78,.85,.11,3.8),
    "shieldinterior/mazelake_02": (20,.25,.82,.16,4.8),
    "shieldinterior/redriver_01": (280,.74,.78,.12,2.1),
    "shieldexterior/scn10water_02": (310,.19,.78,.44,3.7),
}
CHAMPS = ("SpecPower","EnvReflectivity","EnvSharpness","EnvFresnel","EnvFresnelPower")


def pente(h,w,t,modes):
    import numpy as np
    y,x = np.ogrid[:h,:w]
    p = np.zeros((h,w,2))
    for k,l,f,a in modes:
        angle = math.tau*(k*(x+.5)/w+l*(y+.5)/h-f*(t%30)/30)
        p += np.cos(angle)[:,:,None] * (np.array([k,l])*a/math.hypot(k,l))
    return p


def animer(data,modes,force):
    """Modifier le centre de chaque paire BC4 sans changer les indices ni le mode."""
    import numpy as np
    if not force or len(data)<148 or data[:4]!=b"DDS " or data[84:88]!=b"DX10":
        return None
    h,w,size,d,n = struct.unpack_from("<5I",data,12)
    if (struct.unpack_from("<5I",data,128)!=(83,3,0,30,0) or w not in (64,128)
            or (h,size,d,n)!=(w,w*w,1,1) or len(data)!=148+size*30):
        return None
    out = bytearray(data)
    blocs = np.ndarray((30,h//4,w//4,2,8),dtype="u1",buffer=out,offset=148)
    for t,frame in enumerate(blocs):
        extremites = frame[:,:,:,:2]
        delta = np.rint(force*pente(h//4,w//4,t,modes)).astype("i2")
        delta = np.clip(delta,-extremites.min(3).astype("i2"),255-extremites.max(3))
        extremites[:] = extremites + delta[:,:,:,None]
    return bytes(out)


def reflets(data,cibles,force):
    """Table BDT de l'unique matériau de la surface. Ignorer les modèles composites."""
    if not force or len(data)<56 or data[:4]!=bytes.fromhex("daba7737"):
        return None
    if len(data)!=int.from_bytes(data[12:16],"big") or zlib.adler32(data[12:32])!=int.from_bytes(data[8:12],"big"):
        return None
    fin = 32+24*int.from_bytes(data[16:18],"big")
    if fin>len(data):
        return None
    tables = [i for i in range(32,fin,24) if struct.unpack_from(">Q",data,i)[0]==0x704]
    if len(tables)!=1:
        return None
    index = tables[0]
    pos,n,controle = struct.unpack_from(">III",data,index+8)
    b = bytearray(data[pos:pos+n])
    if (pos<fin or n<28 or len(b)!=n or b[:2]!=b"\x3e\x07" or b[3]!=0 or b[2]!=crc_entete(b)
            or zlib.adler32(b)!=controle or struct.unpack_from("<II",b,4)!=(zlib.crc32(b[28:]),n-28)):
        return None
    noeuds,attributs,noms,valeurs = struct.unpack_from("<4I",b,12)
    base = 28+noeuds
    debut = base+attributs
    if ((debut+noms+15)//16)*16+valeurs!=n or attributs%8:
        return None
    noms_bdt = b[debut:debut+noms]
    for champ,cible in zip(CHAMPS,cibles,strict=True):
        cle = noms_bdt.find(champ.encode()+b"\0")
        entrees = [i for i in range(base,debut,8) if struct.unpack_from("<HH",b,i+4)==(cle,0x094e)]
        if cle<0 or len(entrees)!=1:
            return None
        offset = entrees[0]
        avant = struct.unpack_from("<f",b,offset)[0]
        if not 0<=avant<=1000:
            return None
        struct.pack_into("<f",b,offset,avant+(cible-avant)*force)
    struct.pack_into("<I",b,4,zlib.crc32(b[28:]))
    b[2] = crc_entete(b)
    out = bytearray(data)
    out[pos:pos+n] = b
    struct.pack_into(">I",out,index+16,zlib.adler32(b))
    return bytes(out)


def surfaces():
    for nom,cibles in REFLETS.items():
        path = nom+"/"+nom.split("/")[-1]
        yield BASE+path+".ugx",cibles


def appliquer(source,options,force,ecrire,log):
    def traiter(path,calcul,profil):
        resultat = calcul(source.read(path),profil,force) if source.exists(path) else None
        if resultat:
            ecrire(path,resultat)
        else:
            log(f"Eau • ressource inconnue, original conservé pour {path}")
    if options["vagues"]:
        for nom,modes in VAGUES.items():
            traiter(BASE+nom,animer,modes)
    if options["reflets"]:
        for path,cibles in surfaces():
            traiter(path,reflets,cibles)
