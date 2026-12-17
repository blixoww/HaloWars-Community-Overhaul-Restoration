"""Station médicale. Génération locale du revêtement et du modèle privé de la plateforme."""
import binascii
import io
import struct
import zlib

BASE = "art/unsc/building/supplypad_01/"
MODELE = "art/corp/soin/station.ugx"
ANCIEN = r"\unsc\building\supplypad_01\supplypad_03"
NOUVEAU = r"\corp\soin\plateforme_medicale_unsc_0010"


MATERIAUX = {
    "df": (ANCIEN + "_df", NOUVEAU + "_df"),
    "sp": (ANCIEN + "_sp", NOUVEAU + "_sp"),
    "sol": (r"\unsc\building\airpad_01\airpad_concrete_df", NOUVEAU + "_01"),
}


def chemins(canal, index=1):
    return "art" + MATERIAUX[canal][index].replace("\\", "/") + ".ddx"


def crc_entete(data):
    entete = data[:2] + b"\0" + data[3:28]
    return (binascii.crc_hqx(entete, 0xffff) ^ 0xffff) & 255


def modele(original):
    """Ne toucher qu'aux trois noms de matériaux et aux contrôles BDT et ECF."""
    out = bytearray(original)
    if (out[:4] != bytes.fromhex("daba7737") or len(out) != int.from_bytes(out[12:16], "big")
            or zlib.adler32(out[12:32]) != int.from_bytes(out[8:12], "big")):
        raise ValueError("En-tête de plateforme incorrect")
    chunks = [32 + 24 * i for i in range(int.from_bytes(out[16:18], "big"))]
    mat = [i for i in chunks if int.from_bytes(out[i:i+8], "big") == 0x704]
    if len(mat) != 1:
        raise ValueError("Section de matériaux introuvable")
    offset, taille, somme = struct.unpack_from(">III", out, mat[0] + 8)
    data = out[offset:offset+taille]
    if (len(data) != taille or zlib.adler32(data) != somme or data[:2] != b"\x3e\x07"
            or data[2] != crc_entete(data) or data[3] != 0
            or struct.unpack_from("<II", data, 4) != (zlib.crc32(data[28:]), taille - 28)):
        raise ValueError("Table de matériaux de la plateforme incompatible")
    for paire in MATERIAUX.values():
        source, cible = [(nom + "\0").encode("ascii") for nom in paire]
        if len(source) != len(cible) or data.count(source) != 1:
            raise ValueError("Texture de plateforme absente ou ambiguë")
        data = data.replace(source, cible)
    struct.pack_into("<I", data, 4, zlib.crc32(data[28:]))
    data[2] = crc_entete(data)
    out[offset:offset+taille] = data
    struct.pack_into(">I", out, mat[0] + 16, zlib.adler32(data))
    return bytes(out)


def peinture():
    """Atlas original. Coordonnées des îlots UV exprimées sur une grille de 640 unités."""
    import numpy as np
    from PIL import Image, ImageDraw

    dim = 2048
    rng = np.random.default_rng(1707)
    fond = Image.new("RGB", (dim, dim), "#434b40")
    draw = ImageDraw.Draw(fond)
    acier, ombre, bord = "#343e40", "#161f23", "#77817c"
    blanc, vert, clair, jaune = "#dadfcb", "#116762", "#57d9bf", "#d9a849"

    def pts(*coords):
        return tuple(round(x * dim / 640) for x in coords)

    def case(x, y, w, h, teinte, coupe=3):
        c = min(coupe, w/2, h/2)
        draw.polygon(pts(x+c,y, x+w-c,y, x+w,y+c, x+w,y+h-c, x+w-c,y+h,
                         x+c,y+h, x,y+h-c, x,y+c), fill=teinte)

    def plaque(x, y, w, h, couleur):
        case(x, y, w, h, ombre, 6)
        case(x+1, y+1, w-2, h-2, bord, 5)
        case(x+2, y+2, w-3, h-3, couleur, 4)
        for u in (x+5, x+w-5):
            for v in (y+5, y+h-5):
                draw.ellipse(pts(u-1,v-1,u+1,v+1), fill=ombre)

    def secours(x, y, r):
        case(x-r, y-r, 2*r, 2*r, vert, r*.24)
        for w, h in ((.26, .78), (.78, .26)):
            case(x-w*r, y-h*r, 2*w*r, 2*h*r, blanc, .45)

    def grille(x, y, w, n):
        case(x, y, w, 4*n+3, ombre)
        for i in range(n):
            case(x+2, y+2+4*i, w-4, 1.8, bord, .4)
            case(x+2, y+3+4*i, w-4, 1.2, acier, .4)

    # Caissons blindés, réserves, grilles et accès technique.
    for y in range(0, 640, 80):
        for x in range(0, 640, 80):
            plaque(x, y, 80, 80, ("#545e50", "#414d45", "#697061")[(x//80 + y//80) % 3])
    for x, y, w, h, col in [
        (201, 12, 267, 290, "#576153"), (482, 1, 62, 138, acier),
        (212, 89, 63, 241, acier), (281, 96, 116, 200, "#879180"),
        (404, 191, 55, 85, blanc), (472, 135, 155, 95, "#677260"),
        (15, 341, 91, 83, acier), (107, 320, 114, 110, "#27383f"),
        (237, 313, 170, 116, "#27383f"), (135, 437, 315, 60, acier),
        (23, 459, 109, 107, acier), (248, 537, 255, 75, "#596354"),
        (514, 413, 114, 214, "#49534a")]:
        plaque(x, y, w, h, col)
    for x, y, w, n in [(238,36,163,9), (220,185,40,31), (302,131,25,34),
                       (31,354,56,13), (254,497,177,6), (543,447,48,17)]:
        grille(x,y,w,n)
    for x in (45,68,91):
        plaque(x,475,21,65,vert)
        case(x+2,493,17,7,blanc,0)
    for x,y,r in ((371,241,24), (555,263,29), (186,553,22), (508,71,22), (580,573,24)):
        secours(x,y,r)
    for x, y in ((162,450), (205,450), (249,450), (292,450)):
        plaque(x,y,36,24,ombre)
        case(x+6,y+9,24,6,clair,1)

    # Plateau central avec bandes d'approche et croix blanche sur émail vert.
    plaque(0,0,193,325,acier)
    plaque(27,21,132,282,"#788174")
    case(33,28,120,268,"#252f2c",10)
    for y in (35,266):
        for x in range(38,134,16):
            draw.polygon(pts(x,y+21,x+13,y,x+21,y,x+8,y+21),fill=jaune)
    case(34,61,118,199,blanc,4)
    case(38,65,110,191,"#3d504c",3)
    for y in (76,89,222,235):
        draw.line(pts(52,y,93,y+8,134,y),fill=blanc,width=8)
    secours(93,162,50)
    for x in (6,162):
        for y in (31,106,181,256):
            plaque(x,y,23,45,vert)
            case(x+8,y+7,7,30,clair,1)
    # Patine stable et reflets adaptés à la peinture mate et au métal exposé.
    pixels = np.asarray(fond).astype(np.int16)
    grain = rng.normal(0, 6, (dim, dim)).astype(np.int16)
    for n in (16, 96, 384):
        bruit = Image.fromarray(rng.integers(0, 25, (n,n), dtype=np.uint8))
        grain += np.asarray(bruit.resize(fond.size, Image.Resampling.BICUBIC)).astype(np.int16) - 12
    pixels += grain[:, :, None]
    spec = np.clip(94 - pixels[:, :, 1]//4 + grain//2, 18, 110).astype(np.uint8)
    # Dalle répétée tous les 10,6 mètres. La marque tombe sur la zone libre
    # à droite du plateau, en tenant compte du décalage UV du modèle.
    sol = Image.new("RGB", fond.size, "#444b44")
    draw = ImageDraw.Draw(sol)
    for x in range(0, 640, 160):
        for y in range(0, 640, 160):
            plaque(x, y, 160, 160, "#555d54")
    for r, col, ep in [(208, ombre, 29), (201, blanc, 14), (178, jaune, 5)]:
        draw.ellipse(pts(245-r,367-r,245+r,367+r), outline=col, width=pts(ep)[0])
    for angle in range(0, 360, 45):
        draw.arc(pts(30,152,460,582), angle-5, angle+5, fill=vert, width=pts(43)[0])
    secours(245,367,130)
    for y in range(0, 640, 80):
        case(531, y, 12, 80, blanc, 0)
        case(553, y, 26, 80, vert, 0)
        draw.polygon(pts(553,y+21,579,y,579,y+17,553,y+38),fill=blanc)
    dalle = np.asarray(sol).astype(np.int16) + grain[:, :, None]
    return {"sol": Image.fromarray(np.clip(dalle, 0, 255).astype(np.uint8)),
            "df": Image.fromarray(np.clip(pixels, 0, 255).astype(np.uint8)),
            "sp": Image.fromarray(spec).convert("RGB")}


def texture(image, entete):
    """DDS BC1, de 2048 à 4 pixels comme les grands atlas du jeu."""
    from PIL import Image
    if entete[:4] != b"DDS " or entete[84:88] != b"DXT1":
        raise ValueError("Format DDS de la plateforme non reconnu")
    out = bytearray(entete[:128])
    struct.pack_into("<5I", out, 12, 2048, 2048, 2097152, 1, 10)
    for niveau in range(10):
        taille = 2048 >> niveau
        flux = io.BytesIO()
        image.resize((taille, taille), Image.Resampling.LANCZOS).save(flux, format="DDS", pixel_format="DXT1")
        bloc = flux.getvalue()[128:]
        if len(bloc) != taille * taille // 2:
            raise ValueError("Niveau de texture incomplet")
        out.extend(bloc)
    return bytes(out)


def appliquer(source, ecrire):
    ecrire(MODELE, modele(source.read(BASE + "supplypad_damaged_01.ugx")))
    for canal, image in peinture().items():
        ecrire(chemins(canal), texture(image, source.read(chemins(canal, 0))))
