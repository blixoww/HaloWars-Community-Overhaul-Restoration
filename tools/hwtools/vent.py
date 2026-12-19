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


OMBRES = "shaders-pc/dirshadowing/dirshadowing.bin"
VERSION_OMBRES = "b803e574bb3de433747b99411e330315e95fa2d68e6ba71bd2ac0bb6a5992b1c"


def compiler(passe, force, fichier=HLSL, profil=b"vs_5_0", penombre=False):
    if not hasattr(ct,"WinDLL"):
        raise OSError("Compilateur HLSL Windows indisponible")
    source = f"#define PASS {passe}\n#define FORCE {float(force):.5f}\n".encode()+f"#define PENOMBRE {int(penombre)}\n".encode()+fichier.read_bytes()
    code, erreurs = ct.c_void_p(),ct.c_void_p()
    compile_fx = ct.WinDLL("d3dcompiler_47.dll",winmode=0x800).D3DCompile
    compile_fx.argtypes = [ct.c_char_p,ct.c_size_t,ct.c_char_p,ct.c_void_p,ct.c_void_p,
                           ct.c_char_p,ct.c_char_p,ct.c_uint,ct.c_uint,
                           ct.POINTER(ct.c_void_p),ct.POINTER(ct.c_void_p)]
    hr = compile_fx(source,len(source),fichier.name.encode(),None,None,b"main",profil,
                    1<<11,0,ct.byref(code),ct.byref(erreurs))
    message = contenu(erreurs)
    shader = contenu(code)
    if hr < 0 or not shader.startswith(b"DXBC"):
        raise ValueError(f"Compilation {fichier.name} {passe} : "+message.decode("utf8","replace"))
    return shader


def signatures(code):
    n = struct.unpack_from("<I",code,28)[0]
    morceaux = {}
    for pos in struct.unpack_from(f"<{n}I",code,32):
        nom,taille = struct.unpack_from("<4sI",code,pos)
        if nom in (b"ISGN",b"OSGN"):
            morceaux[nom] = code[pos+8:pos+8+taille]
    return morceaux


def construire(original, force, ombres=False, penombre=False):
    version = VERSION_OMBRES if ombres else VERSION
    passes = {1:799} if ombres else PASSES
    if not force or hashlib.sha256(original).hexdigest()!=version:
        return None
    resultat = bytearray(original)
    # En ordre inverse, les tailles variables laissent valides les offsets restants.
    for passe,pos in reversed(passes.items()):
        taille = struct.unpack_from("<I",original,pos-4)[0]
        avant = original[pos:pos+taille]
        apres = (compiler(passe,force,HLSL.with_name("ombres.hlsl"),b"ps_5_0")
                 if ombres else compiler(passe,force,penombre=penombre))
        if signatures(avant)!=signatures(apres):
            raise ValueError(f"Interface de shader incompatible, passe {passe}")
        resultat[pos-4:pos+taille] = struct.pack("<I",len(apres))+apres
    return bytes(resultat)


def appliquer(source, force, ecrire, log, ombres=False, penombre=False):
    chemin = OMBRES if ombres else CHEMIN
    nom = "Ombres VSM" if ombres else "Vent"
    if not source.exists(chemin):
        log(f"{nom} indisponible sur cette édition.")
        return
    try:
        rendu = construire(source.read(chemin),force,ombres,penombre)
    except (ValueError,OSError) as exc:
        log(f"{nom} • shaders du jeu conservés. {exc}")
        return
    if rendu:
        ecrire(chemin,rendu)
        log("Ombres VSM • filtre HLSL compilé" if ombres else "Feuillage PC • trois passes HLSL compilées")
    else:
        log(f"{nom} • version inconnue, shaders d’origine conservés.")
