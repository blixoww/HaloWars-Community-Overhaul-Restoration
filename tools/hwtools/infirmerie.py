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
    "nm": (ANCIEN + "_nm", NOUVEAU + "_nm"),
    "xf": (ANCIEN + "_xf", NOUVEAU + "_xf"),
}


def chemins(canal, index=1):
    return "art" + MATERIAUX[canal][index].replace("\\", "/") + ".ddx"


def crc_entete(data):
    entete = data[:2] + b"\0" + data[3:28]
    return (binascii.crc_hqx(entete, 0xffff) ^ 0xffff) & 255


def modele(original, materiaux=MATERIAUX):
    """Ne toucher qu'aux noms de matériaux et aux contrôles BDT et ECF."""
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
    for paire in materiaux.values():
        source, cible = [(nom + "\0").encode("ascii") for nom in paire]
        if len(source) != len(cible) or data.count(source) != 1:
            raise ValueError("Texture de plateforme absente ou ambiguë")
        data = data.replace(source, cible)
    struct.pack_into("<I", data, 4, zlib.crc32(data[28:]))
    data[2] = crc_entete(data)
    out[offset:offset+taille] = data
    struct.pack_into(">I", out, mat[0] + 16, zlib.adler32(data))
    return bytes(out)


def texture(image, entete, dim=2048, niveaux=10):
    """DDS BC1, de la résolution initiale à 4 pixels comme les grands atlas du jeu."""
    from PIL import Image
    if entete[:4] != b"DDS " or entete[84:88] != b"DXT1":
        raise ValueError("Format DDS de la plateforme non reconnu")
    out = bytearray(entete[:128])
    struct.pack_into("<5I", out, 12, dim, dim, dim*dim//2, 1, niveaux)
    for niveau in range(niveaux):
        taille = dim >> niveau
        flux = io.BytesIO()
        image.resize((taille, taille), Image.Resampling.LANCZOS).save(flux, format="DDS", pixel_format="DXT1")
        bloc = flux.getvalue()[128:]
        if len(bloc) != taille * taille // 2:
            raise ValueError("Niveau de texture incomplet")
        out.extend(bloc)
    return bytes(out)


def appliquer(source, ecrire):
    from PIL import Image, ImageDraw
    from . import poste

    mesh = poste.geometrie()
    corps = modele(source.read(BASE + "supplypad_damaged_01.ugx"))
    ecrire(MODELE, poste.remplacer(corps, mesh))
    df, sp = poste.atlas()
    # Réserver les flancs du socle à la couleur du joueur.
    masque = Image.new("RGB", df.size, "white")
    ImageDraw.Draw(masque).rectangle((529, 17, 1007, 495), fill="black")
    for canal, image in (("df", df), ("sp", sp), ("xf", masque)):
        ecrire(chemins(canal), texture(image, source.read(chemins("df", 0))))
    # Normale neutre BC5, pour ne pas projeter les reliefs du générateur sur les façades.
    entete = source.read(chemins("nm", 0))[:128]
    if entete[84:88] != b"BC5U" or struct.unpack_from("<3I", entete, 12) != (1024, 1024, 1048576):
        raise ValueError("Format des normales non reconnu")
    bloc = bytes([128, 128, 0, 0, 0, 0, 0, 0])*2
    ecrire(chemins("nm"), entete + bloc*sum(65536 >> (2*i) for i in range(9)))
    ecrire(poste.ICONE, poste.icone(poste.projection(mesh, df)))
