"""Matières de terrain et silhouettes végétales, avec les formats du moteur."""
import math
import re
import struct
import zlib
from pathlib import PurePosixPath

from .patch import load_xml

FEUILLAGES = ("arc_bush01", "bg_grass_01", "bg_grass_02", "bg_grass_03", "grass_01",
              "scn06_jungleplant_01", "swetentaclegrass_01", "swi_bush01", "swxgrass01")


def profil(path):
    p = PurePosixPath(path)
    if not path.startswith("art/terrain/") or not path.endswith("_df.ddx"):
        return None
    nom = p.stem[:-3]
    for famille, debut in (
        ("herbe", ("grass", "citygrass", "wetgrass")),
        ("neige", ("snow",)),
        ("humide", ("swamp", "mud", "riverbed", "wet_")),
        ("spores", ("flood",)),
        ("pierre", ("rock", "cliffwall", "dirt", "rubble")),
    ):
        if nom.startswith(debut):
            return famille
    return None


def plante(path):
    nom = PurePosixPath(path).name
    return (path.startswith("art/environment/") and path.endswith("_df.ddx")
            and re.search("grass|bush|palm|banana|elephantear|pine|swamptree|leaf|jungleplant", nom)
            and not re.search("dead|decal|glass|emissive|spine", nom))


def ondulation(h, w, seed):
    """Champ continu périodique, rééchantillonné aux mêmes coordonnées à chaque mip."""
    import numpy as np
    y, x = np.ogrid[:h, :w]
    x = (x+.5) * (math.tau/w)
    y = (y+.5) * (math.tau/h)
    phase = (seed % 4096) * math.tau/4096
    retour = np.zeros((h,w), dtype=np.float32)
    for a,b,poids in ((2,3,.44), (5,-4,.32), (11,7,.16), (-19,21,.08)):
        if min(h,w) > 2 * max(abs(a),abs(b)):
            retour += poids*np.sin(a*x+b*y+phase+np.sin(x*2-y*3))
    return retour


def couleur(blocs, famille, motif, force, reflet):
    """Modifier les deux couleurs RGB565. Garder les sélecteurs et le mode alpha BC1."""
    import numpy as np
    mots = blocs.view("<u2")[:, :, :2]
    r = (mots >> 11).astype("f")/31
    g = ((mots >> 5) & 63).astype("f")/63
    b = (mots & 31).astype("f")/31
    y = .25*r+.62*g+.13*b
    m = motif[:,:,None]
    if reflet:
        delta = {"herbe": -.15, "feuilles": -.08, "pierre": -.14,
                 "humide": .24, "spores": .18, "neige": .06}[famille]
        gain = 1 + force*(delta + .18*m)
        rr, gg, bb = r*gain, g*gain, b*gain
    else:
        # Accentuer la séparation entre fibres et interstices, sans teinter les noirs.
        centre = y.mean(axis=2)
        voisin = sum(np.roll(centre,d,axis=a) for d in (-1,1) for a in (0,1))*.25
        contraste = np.clip(y-voisin[:,:,None],-.16,.16)*.24
        if famille in ("herbe","feuilles"):
            # Protéger les branches brunes et les zones gris clair.
            masque = np.clip((g-b)*5+.24,0,1)*np.clip(1.5+(g-r)*6,0,1)
            dr = -.085*masque + .15*m
            dg = .195*masque + .11*m
            db = .065*masque - .09*m
        elif famille == "neige":
            dr, dg, db = -.09*(1-y), -.025*(1-y), .13*(1-y)
        elif famille == "humide":
            dr, dg, db = -.14+.12*m, -.035+.16*m, .04+.07*m
        elif famille == "spores":
            dr, dg, db = .05+.14*m, -.075+.21*m, -.055-.11*m
        else:
            dr, dg, db = .025+.08*m, .01+.06*m, .11*(1-y)-.065*m
        rr, gg, bb = (c+force*(c*d+contraste) for c,d in ((r,dr),(g,dg),(b,db)))
    def quantifier(c, maximum):
        return np.rint(c.clip(0,1)*maximum).astype("<u2")
    cible = (quantifier(rr,31)<<11) | (quantifier(gg,63)<<5) | quantifier(bb,31)
    ok = (mots[:,:,0] > mots[:,:,1]) == (cible[:,:,0] > cible[:,:,1])
    mots[ok] = cible[ok]


def texture(data, famille, canal, chemin, force):
    """Conserver dimensions, nombre de niveaux, taille et format. Ignorer les variantes inconnues."""
    import numpy as np
    normal = canal == "nm"
    taille = 16 if normal else 8
    if not force or len(data)<128 or data[:4]!=b"DDS " or data[84:88] != (b"BC5U" if normal else b"DXT1"):
        return None
    h,w,size,depth,n = struct.unpack_from("<5I",data,12)
    if (not 4 <= min(h,w) <= max(h,w) <= 2048 or w & (w-1) or h & (h-1)
            or depth>1 or data[112:116]!=bytes(4) or size!=w*h*taille//16
            or not 1<=n<=min(w,h).bit_length()-2
            or len(data)!=128+sum(size>>(2*i) for i in range(n))):
        return None
    out = bytearray(data)
    seed = zlib.crc32(chemin.encode())
    offset = 128
    if normal:
        # Fonction monotone sur les extrémités de chaque bloc BC4 (X puis Y).
        # Renforce les pentes modérées, sans inverser le mode d'interpolation.
        a = np.arange(256,dtype=float)
        t = (a-127.5)/127.5
        gain = .09 if famille=="neige" else .16
        table = np.rint(a+force*gain*(a-127.5)*(1-t*t)).astype("u1")
    for niveau in range(n):
        lignes, colonnes = h>>(niveau+2), w>>(niveau+2)
        blocs = np.ndarray((lignes,colonnes,taille),dtype="u1",buffer=out,offset=offset)
        if normal:
            for canal_bc4 in (0,8):
                paire = blocs[:,:,canal_bc4:canal_bc4+2]
                cible = table[paire]
                ok = (paire[:,:,0]>paire[:,:,1]) == (cible[:,:,0]>cible[:,:,1])
                paire[ok] = cible[ok]
        else:
            couleur(blocs,famille,ondulation(lignes,colonnes,seed),force,canal=="sp")
        offset += blocs.size
    return bytes(out) if out != data else None


def feuille_bc7(data, force):
    """BC7 modes 1, 3 et 6. Seules les composantes RGB des extrémités changent."""
    import numpy as np
    if (not force or len(data)<148 or data[:4]!=b"DDS " or data[84:88]!=b"DX10"
            or struct.unpack_from("<5I",data,128)!=(98,3,0,1,0)):
        return None
    h,w,size,depth,n = struct.unpack_from("<5I",data,12)
    if (depth>1 or not 4<=min(w,h)<=max(w,h)<=512 or w & (w-1) or h & (h-1)
            or not 1<=n<=min(w,h).bit_length()-2 or size!=h*w
            or len(data)!=148+sum(size>>(2*i) for i in range(n))):
        return None
    bits = np.unpackbits(np.frombuffer(data,"u1",offset=148).reshape(-1,16),axis=1,bitorder="little")
    modes = bits[:,:8].argmax(axis=1)
    if not np.isin(modes,(1,3,6)).all():
        return None
    # Après le mode et la partition, R puis G puis B. Garder les p-bits,
    # les partitions, les poids d’interpolation et le canal alpha inchangés.
    for mode,debut,nombre,largeur in ((1,8,4,6),(3,10,4,7),(6,7,2,7)):
        selection = modes==mode
        fin = debut+3*nombre*largeur
        canaux = bits[selection,debut:fin].reshape(-1,3,nombre,largeur)
        poids = 1 << np.arange(largeur)
        maximum = (1<<largeur)-1
        r,g,b = ((canaux@poids)/maximum).transpose(1,0,2)
        vert = np.clip((g-b)*5,0,1)*np.clip(1.35+(g-r)*5,0,1)*force
        # Sous-bois froid, pousses plus lumineuses. Garder les ocres des tiges.
        nouveaux = np.stack((r*(1+vert*(.22*g-.18)),
                             g*(1+vert*(.08+.16*g)),
                             b+vert*g*.14*(1-g)),axis=1)
        niveaux = np.rint(nouveaux.clip(0,1)*maximum).astype(int)
        bits[selection,debut:fin] = ((niveaux[...,None] & poids)!=0).reshape(len(canaux),fin-debut)
    return data[:148]+np.packbits(bits,axis=1,bitorder="little").tobytes()


def bouquet(root, force):
    """Évaser la cime et incliner chaque variété en gardant ses racines et ses UV."""
    def lire(s):
        return tuple(map(float,s.split(",")))

    def chaine(v):
        return ",".join(f"{n:.8g}" for n in v)

    bas,haut = list(lire(root.get("min"))),list(lire(root.get("max")))
    for i,element in enumerate(root.findall("setElements/setElement")):
        verts = element.findall("elementVerts/vert")
        points = [lire(v.get("pos")) for v in verts]
        sol = min(y for x,y,z in points)
        hauteur = max(y for x,y,z in points)-sol
        if hauteur < .001:
            continue
        angle = i*2.4 + len(root.get("SetName",""))
        k = (.12+.035*math.cos(angle))*force
        sy = 1+force*(.065+.055*math.sin(angle))
        dx,dz = .075*force*math.cos(angle),.075*force*math.sin(angle)
        for vert,(x,y,z) in zip(verts,points):
            t = (y-sol)/hauteur
            sx = 1+k*t
            pos = (sx*x+dx*hauteur*t*t, sol+sy*(y-sol), sx*z+dz*hauteur*t*t)
            nx,ny,nz = lire(vert.get("norm"))
            # Inverse transposée de la déformation locale de la surface.
            nx,nz = nx/sx,nz/sx
            ny = (ny-nx*(k*x/hauteur+2*dx*t)-nz*(k*z/hauteur+2*dz*t))/sy
            norme = math.hypot(nx,ny,nz)
            if norme:
                vert.set("norm",chaine(a/norme for a in (nx,ny,nz)))
            vert.set("pos",chaine(pos))
            for j,a in enumerate(pos):
                bas[j],haut[j] = min(bas[j],a),max(haut[j],a)
    root.set("min",chaine(bas))
    root.set("max",chaine(haut))


def appliquer(source, options, force, ecrire):
    if options["vegetation"]:
        for nom in FEUILLAGES:
            path = f"art/foliage/{nom}.xml"
            if source.exists(path):
                arbre = load_xml(source.read(path))
                bouquet(arbre.getroot(),force)
                ecrire(path,arbre)
                diffuse = f"art/foliage/{nom}_df.ddx"
                if source.exists(diffuse):
                    couleur_feuille = feuille_bc7(source.read(diffuse),force)
                    if couleur_feuille:
                        ecrire(diffuse,couleur_feuille)
    if options["sols"]:
        for path in source.terrains():
            famille = profil(path)
            if famille:
                for canal in ("df","nm","sp"):
                    cible = path[:-6]+canal+".ddx"
                    if source.exists(cible):
                        data = texture(source.read(cible),famille,canal,path,force)
                        if data:
                            ecrire(cible,data)
