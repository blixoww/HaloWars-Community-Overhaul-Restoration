"""Poste médical M-07. Géométrie, atlas et projection commune au portrait et à la roue."""
import math
import struct
import zlib

ICONE = "art/ui/flash/shared/textures/corp/poste_medical.ddx"


def atlas():
    import numpy as np
    from PIL import Image, ImageDraw

    fond = Image.new("RGB", (2048, 2048))
    gris, noir, ivoire = "#535e56", "#192326", "#dde2d4"
    jade, bleu, feu = "#097366", "#75e9ea", "#ffae37"
    for i, couleur in enumerate((gris, noir, ivoire, jade, bleu, feu, gris, jade,
                                 gris, noir, ivoire, gris, gris, noir, ivoire, gris)):
        a = Image.new("RGB", (512, 512), couleur)
        d = ImageDraw.Draw(a)
        rect = d.rectangle
        if i not in (4, 5):
            rect((7, 7, 505, 505), outline=noir, width=9)
            rect((18, 18, 494, 494), outline="#819185", width=4)
            for x in (38, 474):
                for y in (38, 474):
                    d.ellipse((x-7, y-7, x+7, y+7), fill=noir)
        if i in (0, 2, 6, 8, 10, 11, 12, 14):
            for x in (64, 448):
                rect((x, 0, x+6, 512), fill="#39433e")
            rect((70, 57, 442, 67), fill=noir)
            rect((70, 445, 442, 455), fill=noir)
        if i == 6:
            for y in range(90, 430, 42):
                d.line([(111,y), (255,y-50), (401,y)], fill=ivoire, width=10)
            for x in (22, 450):
                for y in range(0, 512, 64):
                    d.polygon([(x,y+30),(x+40,y),(x+40,y+30),(x,y+60)], fill=feu)
        if i in (7, 10):
            d.rounded_rectangle((76,76,436,436), radius=42, fill=jade)
            rect((201,100,311,412), fill=ivoire)
            rect((100,201,412,311), fill=ivoire)
        if i == 8:
            for y in range(86, 440, 32):
                rect((86,y,426,y+20), fill=noir)
                rect((86,y,426,y+3), fill="#a2aca2")
        if i == 9:
            for x in range(32,480,80):
                rect((x,100,x+63,390), fill="#245263")
                rect((x,100,x+63,200), fill=bleu)
                rect((x,208,x+63,251), fill="#46b2bd")
        if i == 11:
            rect((85,40,427,512), fill=noir)
            for x in (104,263):
                rect((x,90,x+145,500), fill=gris)
                rect((x+15,127,x+130,194), fill=bleu)
                rect((x+8,302,x+137,349), fill=jade)
            rect((108,46,403,71), fill=feu)
        if i == 12:
            for x in (110, 255, 400):
                rect((x-6,0,x+6,512), fill=noir)
            rect((0,285,512,372), fill=jade)
            rect((0,377,512,400), fill=ivoire)
        if i == 14:
            rect((0,180,512,328), fill=jade)
        fond.paste(a, (512*(i % 4), 512*(i // 4)))
    rng = np.random.default_rng(3507)
    grain = rng.normal(0, 6, (2048,2048)).astype(np.int16)
    for n in (48, 256):
        bruit = Image.fromarray(rng.integers(0, 20, (n,n), dtype=np.uint8))
        grain += np.asarray(bruit.resize(fond.size, Image.Resampling.BICUBIC)).astype(np.int16) - 10
    df = np.clip(np.asarray(fond).astype(np.int16)+grain[:,:,None], 0, 255).astype(np.uint8)
    sp = np.clip(90-df[:,:,1].astype(np.int16)//5+grain, 15, 140).astype(np.uint8)
    return Image.fromarray(df), Image.fromarray(sp).convert("RGB")


def geometrie():
    """Axes du jeu, Y vertical. Les faces sont indépendantes pour conserver les arêtes franches."""
    import numpy as np
    sommets, indices = [], []

    def face(points, tuile, uv=None):
        p = np.array(points, dtype=float)
        t = p[1]-p[0]
        n = np.cross(t, p[2]-p[0])
        n /= np.linalg.norm(n)
        t /= np.linalg.norm(t)
        k = len(sommets)
        for j, (point, (u,v)) in enumerate(zip(points, uv or [(0,1),(1,1),(1,0),(0,0)])):
            sommets.append((*point, 1, *n, *t, (tuile%4+.03+.94*u)/4, (tuile//4+.03+.94*v)/4))
            if j >= 2:
                indices.append((k, k+j-1, k+j))

    def bloc(x,z,w,l,y,h,flanc,toit=None,c=0,retrait=0,avant=None):
        a,b = w/2,l/2
        def profil(r):
            u,v = a-r,b-r
            if not c:
                return [(-u,-v),(-u,v),(u,v),(u,-v)]
            return [(-u,-v+c),(-u,v-c),(-u+c,v),(u-c,v),(u,v-c),(u,-v+c),(u-c,-v),(-u+c,-v)]
        bas = [(x+i,y,z+j) for i,j in profil(0)]
        haut = [(x+i,y+h,z+j) for i,j in profil(retrait)]
        for k in range(len(bas)):
            j = (k+1)%len(bas)
            piece = avant if avant is not None and k == (2 if c else 1) else flanc
            face([bas[k],bas[j],haut[j],haut[k]], piece)
        face(haut, flanc if toit is None else toit,
             [(.5+i/(w-2*retrait),.5+j/(l-2*retrait)) for i,j in profil(retrait)])

    # Radier, couloir d'évacuation et sas à double porte.
    bloc(0,0,25.6,16.8,-1,2,1,0,2)
    bloc(0,0,24.8,16,1,.42,0,8,2)
    bloc(0,4.7,6.6,7.2,1.42,.25,1,6)
    bloc(0,-2.8,9,10,1.42,4.5,12,8,1,.48,11)
    bloc(0,-2.8,8.4,9.3,5.92,.55,1,2)
    bloc(0,-2.8,7.6,8.6,6.47,.45,3,10)
    bloc(0,2.4,7,2.5,5,.45,1,0,.4)
    bloc(0,3.69,5.5,.15,5.08,.22,4)
    # Deux salles latérales à pans inclinés, vitrages en retrait et nervures de toit.
    for s in (-1,1):
        x = 7.72*s
        bloc(x,-.45,7.9,13.4,1.42,1.2,1,0,1)
        bloc(x,-.45,7.5,12.9,2.62,2.3,14,0,.95,.56,9)
        bloc(x,-.45,6.45,11.8,4.92,1.05,9,1,.78)
        bloc(x,-.45,6.9,12.2,5.97,1.1,0,2,.8,.68)
        bloc(x,-.45,5.42,5.5,7.07,.15,1,14)
        for z in (-4.65,3.75):
            bloc(x,z,4.95,2.22,7.07,.24,1,8)
        for z in (-5.25,.1,4.37):
            bloc(10.98*s,z,1.46,1.05,1.42,4.81,0,2,0,.21)
        bloc(3.21*s,5.42,.42,5.55,1.67,.38,1,4)
        bloc(11.45*s,5.95,1.22,1.1,1.42,1.8,0,5)
    # Signal de triage sur la travée arrière.
    bloc(0,-6,5.9,3.4,6.92,2.28,9,1,0,.23)
    bloc(0,-6,5.8,3.3,9.2,.36,4,0)
    for x in (-2.46, 2.46):
        bloc(x,-6,.43,.43,9.56,.84,1,5)
    return np.array(sommets), np.array(indices, dtype="<u2")


def remplacer(data, mesh):
    """Réutiliser le squelette et les deux états du socle, sans conserver la géométrie logistique."""
    out = bytearray(data)
    chunks = {}
    for i in range(32, 32+24*int.from_bytes(out[16:18], "big"), 24):
        kind, start, size, check = struct.unpack_from(">QIII", out, i)
        if zlib.adler32(out[start:start+size]) != check:
            raise ValueError("Section UGX invalide")
        chunks[kind] = i,start,size
    if not {0x700,0x701,0x702} <= chunks.keys():
        raise ValueError("Sections géométriques manquantes")
    _, meta, _ = chunks[0x700]
    if struct.unpack_from("<QQ",out,meta+64) != (169,160):
        raise ValueError("Table des sections du socle incompatible")
    vertices, triangles = mesh
    packed = b"".join(struct.pack("<4e6f2e", *p) for p in vertices)
    obtenus = set()
    for i in range(169):
        mat, part, _, bone, index, nt, offset, size, stride, nv = struct.unpack_from("<10i",out,meta+160+i*152)
        if (stride != 36 or size != nv*stride or offset+size > chunks[0x702][2]
                or 2*(index+3*nt) > chunks[0x701][2]):
            raise ValueError("Disposition des sommets non reconnue")
        start = chunks[0x701][1]+index*2
        out[start:start+6*nt] = bytes(6*nt)
        if mat == 0 and part in (78,94) and bone == 0:
            if len(vertices)>nv or len(triangles)>nt:
                raise ValueError(f"Capacité du socle dépassée ({len(vertices)} sommets, {len(triangles)} faces)")
            base = chunks[0x702][1]+offset
            out[base:base+len(packed)] = packed
            out[start:start+triangles.nbytes] = triangles.tobytes()
            obtenus.add(part)
    if obtenus != {78,94}:
        raise ValueError("États de la plateforme absents")
    for kind in (0x701,0x702):
        i,start,size = chunks[kind]
        struct.pack_into(">I",out,i+16,zlib.adler32(out[start:start+size]))
    return bytes(out)


def projection(mesh, image, taille=512):
    """Projection orthographique des mêmes triangles et coordonnées UV que le bâtiment."""
    import numpy as np
    from PIL import Image
    vertices, indices = mesh
    texture = np.asarray(image)
    surface = np.zeros((taille,taille,4),dtype=np.uint8)
    depth = np.full((taille,taille),-100.)
    right = np.array([.88,0,.475])
    eye = np.array([-.31,.76,.575])
    screen = np.array([right,-np.cross(eye,right),eye]).T
    pos = (vertices[:,:3]-[0,3.6,0])@screen
    pos[:,:2] = (pos[:,:2]/32+.5)*taille
    for tri in indices:
        normal = vertices[tri[0],4:7]
        if normal@eye <= 0:
            continue
        p = pos[tri]
        x0,y0 = np.maximum(p[:,:2].min(0).astype(int),0)
        x1,y1 = np.minimum(p[:,:2].max(0).astype(int)+1,taille)
        mat = np.column_stack([p[:,:2],np.ones(3)])
        if abs(np.linalg.det(mat)) < .001:
            continue
        xx,yy = np.meshgrid(np.arange(x0,x1),np.arange(y0,y1))
        inv = np.linalg.inv(mat)
        w = xx[:,:,None]*inv[0]+yy[:,:,None]*inv[1]+inv[2]
        z = w@p[:,2]
        visible = (w.min(2)>=-1e-6)&(depth[yy,xx]<z)
        x,y = xx[visible], yy[visible]
        depth[y,x] = z[visible]
        uv = (w[visible]@vertices[tri,-2:]*image.width).astype(int)
        lumiere = .54+.65*max(0,normal@[-.43,.68,.39])
        surface[y,x,:3] = np.clip(texture[uv[:,1],uv[:,0]]*lumiere,0,255)
        surface[y,x,3] = 255
    return Image.fromarray(surface)


def icone(rendu):
    import io
    from PIL import Image
    out = bytearray()
    for i in range(6):
        flux = io.BytesIO()
        dim = 128 >> i
        rendu.resize((dim,dim),Image.Resampling.LANCZOS).save(flux,format="DDS",pixel_format="DXT5")
        dds = flux.getvalue()
        if not i:
            out.extend(dds[:128])
            struct.pack_into("<I",out,8,0xa1007)
            struct.pack_into("<I",out,20,16384)
            struct.pack_into("<I",out,28,6)
            struct.pack_into("<I",out,108,0x401008)
        out.extend(dds[128:])
    return bytes(out)
