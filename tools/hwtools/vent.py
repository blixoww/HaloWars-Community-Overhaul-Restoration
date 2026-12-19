"""Compilation HLSL locale. Conserver les passes pixel et les liaisons FXB de la version Steam."""
import ctypes as ct
import hashlib
import struct
from pathlib import Path
import sys

CHEMIN = "shaders-pc/terrain/terrainfoliage.bin"
VERSION = "7cbc4ae894f14b3540ababd946911d31d45f56f96500e21c3e78080a3d5c55e2"
PASSES = {0:32, 2:20039, 6:53780}
HLSL = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[2])) / "modules/remaster/feuillage.hlsl"


def contenu(blob):
    if not blob.value:
        return b""
    table = ct.cast(blob,ct.POINTER(ct.POINTER(ct.c_void_p)))[0]
    def methode(i, retour):
        return ct.WINFUNCTYPE(retour,ct.c_void_p)(table[i])(blob)
    try:
        return ct.string_at(methode(3,ct.c_void_p),methode(4,ct.c_size_t))
    finally:
        methode(2,ct.c_uint)


def compiler(passe, force):
    if not hasattr(ct,"WinDLL"):
        raise OSError("Compilateur HLSL Windows indisponible")
    source = f"#define PASS {passe}\n#define FORCE {float(force):.5f}\n".encode()+HLSL.read_bytes()
    code, erreurs = ct.c_void_p(),ct.c_void_p()
    compile_fx = ct.WinDLL("d3dcompiler_47.dll",winmode=0x800).D3DCompile
    compile_fx.argtypes = [ct.c_char_p,ct.c_size_t,ct.c_char_p,ct.c_void_p,ct.c_void_p,
                           ct.c_char_p,ct.c_char_p,ct.c_uint,ct.c_uint,
                           ct.POINTER(ct.c_void_p),ct.POINTER(ct.c_void_p)]
    hr = compile_fx(source,len(source),b"feuillage.hlsl",None,None,b"main",b"vs_5_0",
                    1<<11,0,ct.byref(code),ct.byref(erreurs))
    message = contenu(erreurs)
    shader = contenu(code)
    if hr < 0 or not shader.startswith(b"DXBC"):
        raise ValueError(f"Compilation du feuillage {passe} : "+message.decode("utf8","replace"))
    return shader


def signatures(code):
    n = struct.unpack_from("<I",code,28)[0]
    morceaux = {}
    for pos in struct.unpack_from(f"<{n}I",code,32):
        nom,taille = struct.unpack_from("<4sI",code,pos)
        if nom in (b"ISGN",b"OSGN"):
            morceaux[nom] = code[pos+8:pos+8+taille]
    return morceaux


def construire(original, force):
    if not force or hashlib.sha256(original).hexdigest()!=VERSION:
        return None
    resultat = bytearray(original)
    # En ordre inverse, les tailles variables laissent valides les offsets restants.
    for passe,pos in reversed(PASSES.items()):
        taille = struct.unpack_from("<I",original,pos-4)[0]
        avant = original[pos:pos+taille]
        apres = compiler(passe, force)
        if signatures(avant)!=signatures(apres):
            raise ValueError(f"Interface de feuillage incompatible, passe {passe}")
        resultat[pos-4:pos+taille] = struct.pack("<I",len(apres))+apres
    return bytes(resultat)


def appliquer(source, force, ecrire, log):
    if not source.exists(CHEMIN):
        log("Vent indisponible sur cette édition.")
        return
    try:
        rendu = construire(source.read(CHEMIN),force)
    except (ValueError,OSError) as exc:
        log(f"Vent désactivé, shaders du jeu conservés. {exc}")
        return
    if rendu:
        ecrire(CHEMIN,rendu)
        log("Feuillage PC • trois passes HLSL compilées")
    else:
        log("Version du feuillage inconnue, shaders d’origine conservés.")
