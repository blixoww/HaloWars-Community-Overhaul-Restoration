"""V-08. Niveau de détail 2× construit sur place à partir du BC1 d'origine."""
import io
import struct
from pathlib import PurePosixPath


def categorie(path):
    p = PurePosixPath(path)
    if p.parts[0:2] in (("art", "environment"), ("art", "flood"), ("art", "forerunner")):
        if p.name.endswith("_df.ddx") and not any(k in path for k in (
                "sky", "water", "glass", "cloud", "decal", "emissive", "cinematic", "alpha", "holo", "lake")):
            return "decors" if p.parts[1] == "environment" else "anciens"
        return None
    if len(p.parts) != 5 or p.parts[:2] not in (("art", "unsc"), ("art", "covenant")):
        return None
    if not p.name.endswith("_df.ddx") or any(k in p.name for k in ("decal", "glass", "emissive", "spc_")):
        return None
    return {"building": "batiments", "air": "vehicules", "vehicle": "vehicules",
            "infantry": "infanterie"}.get(p.parts[2])


def doubler(data, plafond=2048):
    """Conserver exactement tous les mipmaps originaux et exclure les masques de transparence."""
    if len(data) < 128 or data[:4] != b"DDS " or data[84:88] != b"DXT1":
        return None
    height, width, size, depth, levels = struct.unpack_from("<5I", data, 12)
    if (min(height, width) < 128 or max(height, width) * 2 > plafond or depth > 1 or
            width & (width - 1) or height & (height - 1) or data[112:116] != bytes(4)):
        return None
    if not 2 <= levels <= min(width, height).bit_length() - 2 or size != width * height // 2:
        return None
    if len(data) != 128 + sum(size >> (2 * i) for i in range(levels)):
        return None
    from PIL import Image, ImageFilter
    with Image.open(io.BytesIO(data)) as original:
        if original.mode != "RGBA" or original.getextrema()[3] != (255, 255):
            return None
        image = original.convert("RGB").resize((width * 2, height * 2), Image.Resampling.LANCZOS)
    image = image.filter(ImageFilter.UnsharpMask(radius=1.35, percent=55, threshold=5))
    encoded = io.BytesIO()
    image.save(encoded, format="DDS", pixel_format="DXT1")
    payload = encoded.getvalue()
    if len(payload) != 128 + 4 * size or payload[84:88] != b"DXT1":
        raise ValueError("taille ou format du niveau HD incorrect")
    header = bytearray(data[:128])
    struct.pack_into("<5I", header, 12, 2 * height, 2 * width, 4 * size, depth, levels + 1)
    return bytes(header) + payload[128:] + data[128:]


def appliquer(source, options, ecrire, log):
    from . import nature
    chemins = [p for p in source.diffuses() if options.get(categorie(p))
               or (options["feuilles"] and nature.plante(p))]
    count = extra = 0
    for i, path in enumerate(chemins):
        if i % 25 == 0:
            log(f"  Textures HD — analyse {i + 1}/{len(chemins)}")
        original = source.read(path)
        result = None
        if options.get(categorie(path)):
            result = doubler(original, 2048 if options["deux_k"] else 1024)
        if options["feuilles"] and nature.plante(path):
            result = nature.texture(result or original,"feuilles","df",path,1) or result
        if result is not None:
            ecrire(path, result)
            count += 1
            extra += len(result) - len(original)
    log(f"  {count} textures HD, {extra / 1048576:.1f} Mio de niveaux supplémentaires")
