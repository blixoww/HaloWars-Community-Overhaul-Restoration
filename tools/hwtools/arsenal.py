"""Têtes de défense. Géométrie locale par articulation, UV et revêtements."""
import math
import struct
import zlib
from functools import lru_cache

from . import poste, infirmerie


@lru_cache(None)
def atlas():
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (512, 512))
    for k, teinte in enumerate(("78825a", "323c47", "c6d0c3", "eab334",
                               "171d23", "506072", "d75a33", "63ecff",
                               "473579", "7856ab", "d2aeff", "1889a1",
                               "9aa675", "a04729", "39444c", "f9e390")):
        tile = Image.new("RGB", (128,128), "#" + teinte)
        d = ImageDraw.Draw(tile, "RGBA")
        if k in (7,10,15):
            for i in range(52):
                d.rectangle((i,i,127-i,127-i), outline=(255,255,255,i*4))
        elif k == 3:
            for i in range(-128,150,40):
                d.line((i,128,i+128,0), fill="#232832", width=14)
        elif k in (4,14):
            for i in range(12,120,12):
                d.rectangle((7,i,120,i+6), fill="#101620")
                d.line((8,i+7,120,i+7), fill="#76818b")
        else:
            d.polygon([(0,0),(128,0),(128,28),(0,92)], fill=(255,255,255,26))
            d.line((8,38,38,8,119,8), fill=(255,255,255,92), width=3)
            d.line((8,119,89,119,119,89), fill=(0,0,0,140), width=4)
            for x,y in ((17,105),(110,19)):
                d.ellipse((x-4,y-4,x+4,y+4), fill="#232431")
            if k in (0,6,9,13):
                d.rectangle((89,12,98,114), fill=(255,255,255,132))
        im.paste(tile, (128*(k%4),128*(k//4)))
    return im


class Piece:
    def __init__(self):
        self.vertices, self.tris = [], []

    def face(self, pts, tile, uv):
        import numpy as np
        p = np.array(pts, float)
        t = p[1]-p[0]
        n = np.cross(t,p[2]-p[0])
        n /= np.linalg.norm(n)
        t /= np.linalg.norm(t)
        start = len(self.vertices)
        for i,(pt,(u,v)) in enumerate(zip(pts,uv)):
            self.vertices.append((*pt,1,*n,*t,(tile%4+.05+.9*u)/4,(tile//4+.05+.9*v)/4))
            if i >= 2:
                self.tris.append((start,start+i-1,start+i))

    def coque(self, tile, sections, n=4, bout=4):
        # Anneaux (z, centre x, centre y, demi-largeur, demi-hauteur).
        angle = [math.tau*(i+.5)/n for i in range(n)]
        uv = [(.5+.5*math.cos(a),.5+.5*math.sin(a)) for a in angle]
        def anneau(z,x,y,w,h):
            return [(x+w*math.cos(a)/math.cos(angle[0]),y+h*math.sin(a)/math.cos(angle[0]),z)
                    for a in angle]
        rings = [anneau(*s) for s in sections]
        self.face(rings[0][::-1],tile,uv[::-1])
        for a,b in zip(rings,rings[1:]):
            for i in range(n):
                self.face([a[i-1],a[i],b[i],b[i-1]],tile,[(0,1),(1,1),(1,0),(0,0)])
        self.face(rings[-1],bout,uv)

    def bloc(self, tile, x,y,z0,z1,w,h, n=4, bout=4):
        self.coque(tile,[(z0,x,y,w,h),(z1,x,y,w,h)],n,bout)


@lru_cache(None)
def pieces(cle):
    corps, arme = Piece(), Piece()
    if cle == "spectre":
        corps.coque(8,[(-3.2,0,3,.32,.28),(-1.6,0,3,1.52,1.23),
                       (.1,0,3,1.28,.94),(1.6,0,2.7,.45,.45)],8,7)
        corps.coque(10,[(-2.95,0,3.3,.07,.07),(-1.55,0,4.14,.28,.18),(.4,0,3.78,.09,.08)])
        bras = {0:corps}
        for s,bone in ((-1,3),(1,5)):
            corps.coque(9,[(-2.8,s*1.94,3.6,.1,.13),(-1,s*1.44,3.24,.55,.72),
                           (.65,s*1.25,2.84,.39,.37)],6,10)
            bras[bone] = p = Piece()
            p.coque(9,[(-.52,s*1.24,2.6,.39,.45),(.65,s*1.59,2.4,.46,.51),
                       (1.8,s*1.23,2.55,.29,.34),(2.34,s*.84,2.88,.12,.19)],6,7)
            p.coque(7,[(.12,s*1.19,2.58,.12,.13),(1,s*1.08,2.56,.14,.18),
                       (2.24,s*.77,2.82,.07,.09)])
        return bras

    y = 12.43
    corps.bloc(1,0,y,-1.34,2.6,.92,.59,8)
    if cle == "mitrailleuse":
        for s in (-1,1):
            corps.coque(0,[(-1.55,s*.86,y,.49,.59),(.9,s*.95,y,.48,.73),
                           (2.85,s*.8,y,.23,.46)])
            corps.bloc(14,s*.94,y+.69,-.74,.65,.3,.04)
            corps.bloc(3,s*.92,y+.57,1.27,1.66,.35,.08)
        corps.bloc(5,0,y,1.5,3.6,.65,.62,8)
        corps.bloc(7,0,y+.61,1.8,2.65,.16,.07)
        for x,h in ((0,.24),(-.23,-.15),(.23,-.15)):
            arme.bloc(5,x,y+h,3.16,6.45,.16,.16,6)
        arme.bloc(3,0,y,5.6,5.97,.45,.45,6)
    elif cle == "canon":
        corps.coque(12,[(-1.5,0,y,.93,.49),(-.35,0,y,1.42,.74),
                        (1.8,0,y,1.34,.68),(3.48,0,y,.68,.59)],8)
        for s in (-1,1):
            corps.bloc(1,s*.99,y+.56,-.92,1.46,.32,.13)
            corps.bloc(14,s*.99,y+.69,-.76,1.22,.26,.025)
            corps.bloc(2,s*.64,y+.62,1.63,2.66,.09,.04)
        corps.coque(2,[(-1.32,0,y+.54,.53,.12),(-.58,0,y+.68,.48,.12),
                           (2.9,0,y+.47,.22,.11)],4,15)
        corps.bloc(1,0,y+.77,-.49,.47,.37,.09,4,15)
        for s in (-1,1):
            corps.bloc(3,s*1.21,y,-1.49,-1.05,.24,.43,6)
            corps.bloc(5,s*.66,y+.03,2.52,3.57,.14,.21,6)
        arme.coque(5,[(3.15,0,y,.52,.52),(4.38,0,y,.34,.34),(6.1,0,y,.34,.34)],8)
        arme.bloc(1,0,y,5.7,6.46,.52,.43,6)
        arme.bloc(3,0,y,5.8,5.97,.54,.45)
    else:
        corps.bloc(13,-.86,y,-1.58,2.16,.59,.65)
        corps.bloc(6,.94,y,-.4,2.72,.47,.5,6)
        corps.bloc(14,-.89,y+.64,-1.13,1.09,.39,.04)
        corps.bloc(11,.73,y+.47,-.15,1.52,.23,.13,4,7)
        for s in (-1,1):
            corps.bloc(5,.54*s,y,1.47,3.55,.46,.47,6)
            arme.bloc(1,.54*s,y,3.16,6.37,.25,.25,6)
            arme.bloc(6,.54*s,y,5.4,5.94,.34,.34,6)
            for z in (2,2.4,2.8):
                corps.bloc(13,.54*s,y,z,z+.18,.51,.51,6)
    return {0:corps,1:arme}


def rendu(cle):
    import numpy as np
    v, t = [], []
    for p in pieces(cle).values():
        t.extend(np.array(p.tris)+len(v))
        v.extend(p.vertices)
    v = np.array(v)
    xyz = v[:,:3]
    xyz -= (xyz.min(0)+xyz.max(0))/2
    xyz *= 25/np.ptp(xyz,axis=0).max()
    xyz[:,1] += 3.6
    return poste.projection((v,np.array(t)),atlas())


@lru_cache(None)
def icone(cle):
    return poste.icone(rendu(cle))


def remplacer(data, cle):
    """Garder le squelette et les quatre instances UGX. Neutraliser les triangles libres."""
    import numpy as np
    out = bytearray(data)
    chunks = {}
    for i in range(32,32+24*int.from_bytes(out[16:18],"big"),24):
        kind,start,size,check = struct.unpack_from(">QIII",out,i)
        if kind in (0x700,0x701,0x702) and zlib.adler32(out[start:start+size]) != check:
            raise ValueError("Maillage de défense corrompu")
        chunks[kind] = i,start,size
    m = chunks[0x700][1]
    count,offset = struct.unpack_from("<QQ",out,m+64)
    pas = struct.unpack_from("<H",out,m+50)[0]
    if (count,offset,pas) != ((6,160,512) if cle=="spectre" else (2,160,1024)):
        raise ValueError("Squelette de défense incompatible")
    for j in range(count):
        mat,_,_,bone,index,nt,base,size,stride,nv = struct.unpack_from("<10i",out,m+offset+j*152)
        p = pieces(cle)[bone] if mat == 0 else Piece()
        if stride != 36 or len(p.vertices)>nv or len(p.tris)>nt:
            raise ValueError(f"{cle}/{bone} dépasse la section UGX")
        for i,vertex in enumerate(p.vertices):
            struct.pack_into("<4e6f2e",out,chunks[0x702][1]+base+i*stride,*vertex)
        indices = np.zeros((nt,3),dtype="<u2")
        if p.tris:
            indices[:len(p.tris)] = p.tris
        for instance in range(4):
            pos = chunks[0x701][1]+2*index+6*nt*instance
            out[pos:pos+6*nt] = (indices+instance*pas).astype("<u2").tobytes()
    for kind in (0x701,0x702):
        i,start,size = chunks[kind]
        struct.pack_into(">I",out,i+16,zlib.adler32(out[start:start+size]))
    return bytes(out)


@lru_cache(None)
def relief():
    """BC5 à deux canaux. Biseaux aux joints et rainures gravées dans les grilles."""
    import numpy as np
    y,x = np.indices((512,512))
    u,v = x%128,y%128
    tile = (y//128)*4+x//128
    hauteur = np.clip(np.minimum.reduce([u,v,127-u,127-v])-6,0,6)*.42
    hauteur -= np.where(np.isin(tile,[4,14]) & (v%12<6),1.25,0)
    dy,dx = np.gradient(hauteur)
    norme = np.sqrt(1+dx*dx+dy*dy)
    blocs = np.zeros((128,128,2,8),dtype=np.uint8)
    for k,pente in enumerate((dx,dy)):
        canal = np.rint(128-127*pente/norme).astype(np.int32)
        valeurs = canal.reshape(128,4,128,4).transpose(0,2,1,3).reshape(128,128,16)
        haut,bas = valeurs.max(2),valeurs.min(2)
        blocs[:,:,k,0],blocs[:,:,k,1] = haut,bas
        pas = np.maximum(1,haut-bas)
        indice = np.rint(7*(haut[:,:,None]-valeurs)/pas[:,:,None]).astype(np.int32)
        codes = np.array([0,2,3,4,5,6,7,1],dtype=np.uint64)[indice]
        bits = (codes << (3*np.arange(16,dtype=np.uint64))).sum(2)
        for j in range(6):
            blocs[:,:,k,2+j] = (bits >> (8*j)) & 255
    return blocs.tobytes()


def materiel(source, ecrire, faction, cles):
    from PIL import ImageOps
    racine = f"art/{faction}/building/turret_01/"
    ugx = source.read(racine+"turretgun_01.ugx")
    ancien = (racine[3:]+("turretgun_01" if faction=="unsc" else "turret_01")).replace("/","\\")
    nouveau = ("\\corp\\tourelles\\blindage_"+faction).ljust(len(ancien),"_")
    liens = {}
    for canal in ("df","sp","nm"):
        a,b = liens[canal] = (ancien+"_"+canal,nouveau+"_"+canal)
        dds = source.read("art"+a.replace("\\","/")+".ddx")
        if canal == "nm":
            if dds[84:88] != b"BC5U":
                raise ValueError("Format des normales de tourelle inconnu")
            texture = dds[:128]+relief()+bytes([128,128,0,0,0,0,0,0])*((len(dds)-128-512**2)//8)
        else:
            im = atlas() if canal=="df" else ImageOps.grayscale(atlas()).point(lambda v:v*.52).convert("RGB")
            texture = infirmerie.texture(im,dds,512,8)
        ecrire("art"+b.replace("\\","/")+".ddx",texture)
    modele = infirmerie.modele(ugx,liens)
    for cle in cles:
        ecrire(f"art/corp/tourelles/{cle}_gun.ugx",remplacer(modele,cle))
        ecrire(f"art/ui/flash/shared/textures/corp/{cle}.ddx",icone(cle))
