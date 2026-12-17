"""Installation et désinstallation du mod chez le joueur (PLAN M-05, M-06, M-07).

Principe :
- aucun fichier du jeu n'est distribué : le mod est compilé sur place à partir des archives .era du
  joueur (hwtools.source.EraSource) et des modules livrés avec l'installeur ;
- le mod compilé va dans %LOCALAPPDATA%\\HaloWars-CORP\\mod. Le jeu le charge parce que
  %LOCALAPPDATA%\\Halo Wars\\ModManifest.txt contient le chemin de ce dossier ;
- le contenu précédent de ModManifest.txt (autre mod, ou absence de fichier) est conservé dans
  installation.json et rétabli à l'identique à la désinstallation ;
- version.dll et la banque Wwise sont deux options indépendantes gérées dans le dossier du jeu.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path

STEAM_APP_ID = "459220"
GAME_EXE = "xgameFinal.exe"
LOCAL = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
GAME_DATA = LOCAL / "Halo Wars"
MANIFEST = GAME_DATA / "ModManifest.txt"
HOME = LOCAL / "HaloWars-CORP"
MOD_DIR = HOME / "mod"
STATE = HOME / "installation.json"
AUDIO = HOME / "musique.json"


class InstallError(Exception):
    pass


# --- Recherche du jeu -------------------------------------------------------------------------
def _steam_roots() -> list[Path]:
    roots = []
    try:
        import winreg
        for hive, key, val in ((winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam", "SteamPath"),
                               (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Valve\Steam", "InstallPath")):
            try:
                with winreg.OpenKey(hive, key) as k:
                    roots.append(Path(winreg.QueryValueEx(k, val)[0]))
            except OSError:
                pass
    except ImportError:
        pass
    libs = []
    for r in roots:
        vdf = r / "steamapps" / "libraryfolders.vdf"
        libs.append(r)
        if vdf.is_file():
            libs += [Path(m.replace("\\\\", "\\")) for m in
                     re.findall(r'"path"\s+"([^"]+)"', vdf.read_text("utf-8", "replace"))]
    seen, out = set(), []
    for lib in libs:
        k = str(lib).lower()
        if k not in seen:
            seen.add(k)
            out.append(lib)
    return out


def is_game_dir(p: Path) -> bool:
    return (p / "root.era").is_file() and (p / GAME_EXE).is_file()


def find_game() -> Path | None:
    """Steam : bibliothèques déclarées dans libraryfolders.vdf, puis appmanifest de l'appli."""
    for lib in _steam_roots():
        acf = lib / "steamapps" / f"appmanifest_{STEAM_APP_ID}.acf"
        if acf.is_file():
            m = re.search(r'"installdir"\s+"([^"]+)"', acf.read_text("utf-8", "replace"))
            if m and is_game_dir(lib / "steamapps" / "common" / m.group(1)):
                return lib / "steamapps" / "common" / m.group(1)
    return None


def game_running() -> bool:
    try:
        out = subprocess.run(["tasklist", "/FI", f"IMAGENAME eq {GAME_EXE}", "/NH"], capture_output=True,
                             text=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout
        return GAME_EXE.lower() in out.lower()
    except OSError:
        return False


# --- État ---------------------------------------------------------------------------------------
@dataclass
class Status:
    installed: bool
    state: dict
    manifest: str | None      # contenu actuel de ModManifest.txt (None = absent)
    active: bool              # le jeu pointe bien vers notre mod


def _read_manifest() -> str | None:
    return MANIFEST.read_bytes().decode("utf-8", "replace") if MANIFEST.is_file() else None


def _points_to_us(text: str | None) -> bool:
    if not text:
        return False
    target = os.path.normcase(os.path.normpath(str(MOD_DIR)))
    return any(os.path.normcase(os.path.normpath(l.strip())) == target for l in text.splitlines() if l.strip())


def status() -> Status:
    st = json.loads(STATE.read_text("utf-8")) if STATE.is_file() else {}
    man = _read_manifest()
    return Status(bool(st), st, man, _points_to_us(man))


# --- Installation -------------------------------------------------------------------------------
# --- Partie native (PLAN N-01) : version.dll dans le dossier du jeu (couleurs choisies dans le salon) ---
NATIVE_NAME = "version.dll"


def native_dll(root: Path) -> Path | None:
    """DLL embarquée (installeur : <root>/natif) ou compilée (développement : build/natif)."""
    for p in (root / "natif" / NATIVE_NAME, root / "build" / "natif" / NATIVE_NAME):
        if p.is_file():
            return p
    return None


def _sha256(p: Path) -> str:
    import hashlib
    return hashlib.sha256(p.read_bytes()).hexdigest()


def install_native(game_dir: Path, root: Path, prev: dict | None, log=print) -> dict | None:
    """Copie version.dll à côté de xgameFinal.exe. Refuse d'écraser un version.dll étranger (autre mod)."""
    src = native_dll(root)
    if not src:
        log("Fonctions en jeu : DLL absente de ce paquet, étape ignorée")
        return None
    dst = game_dir / NATIVE_NAME
    if dst.is_file():
        cur = _sha256(dst)
        if cur not in ((prev or {}).get("sha256"), _sha256(src)):
            raise InstallError(f"{dst} existe déjà et ne vient pas de ce mod (autre mod ?) : "
                               "retire-le ou décoche « Fonctions en jeu »")
    shutil.copyfile(src, dst)
    log(f"Fonctions en jeu installées : {dst} (couleur dans le menu des emplacements du salon)")
    return {"chemin": str(dst), "sha256": _sha256(dst)}


def remove_native(info: dict | None, log=print) -> None:
    if not info:
        return
    p = Path(info["chemin"])
    if p.is_file() and p.name.lower() == NATIVE_NAME and _sha256(p) == info.get("sha256"):
        p.unlink()
        log(f"Fonctions en jeu retirées : {p}")
    elif p.is_file():
        log(f"{p} a été modifié depuis l'installation : laissé en place")


def install(selection: list[str], game_dir: Path, root: Path, version: str, overrides: dict | None = None,
            log=print, natif: bool = True, audio=None, mcc=None) -> dict:
    """Compile la sélection (édition ou modules) depuis les .era de game_dir et active le mod.
    Réinstaller (autre édition, mise à jour) conserve le ModManifest d'origine sauvegardé."""
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # dossier tools/
    import build as build_mod  # tools/build.py
    from .source import EraSource

    if not is_game_dir(game_dir):
        raise InstallError(f"Halo Wars: Definitive Edition introuvable dans {game_dir}")
    if game_running():
        raise InstallError("Le jeu est lancé : ferme-le avant d'installer.")

    from . import banque, musique, wwise
    if audio:
        mcc = mcc or musique.dossier()
        wwise.selection(mcc)
    prev = status()
    HOME.mkdir(parents=True, exist_ok=True)
    staging = HOME / "staging"
    if staging.exists():
        shutil.rmtree(staging)

    log(f"Lecture du jeu : {game_dir}")
    t = time.time()
    source = EraSource(game_dir)
    try:
        report = build_mod.build(selection, staging, source, overrides or {}, root=root, log=log, out_guard=HOME)
    except Exception:
        shutil.rmtree(staging, ignore_errors=True)
        raise
    finally:
        source.close()
    (staging.with_suffix(".build.json")).unlink(missing_ok=True)

    # Bascule : l'ancienne version n'est supprimée qu'une fois la nouvelle compilée
    if MOD_DIR.exists():
        shutil.rmtree(MOD_DIR)
    staging.rename(MOD_DIR)

    # ModManifest : on sauvegarde la valeur d'origine une seule fois (pas notre propre chemin)
    manifest_before = prev.state.get("manifest_avant") if prev.installed else _read_manifest()
    manifest_existed = prev.state.get("manifest_existait") if prev.installed else MANIFEST.is_file()
    if _points_to_us(manifest_before):
        manifest_before, manifest_existed = None, False
    GAME_DATA.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_bytes(str(MOD_DIR).encode("utf-8"))

    prev_native = prev.state.get("natif") if prev.installed else None
    if natif:
        native = install_native(Path(game_dir), root, prev_native, log) or prev_native
    else:
        remove_native(prev_native, log)
        native = None

    state = {
        "version": version,
        "selection": selection,
        "reglages": overrides or {},
        "modules": report["modules"],
        "fichiers": sorted(report["fichiers"]),
        "jeu": str(game_dir),
        "manifest_avant": manifest_before,
        "manifest_existait": manifest_existed,
        "natif": native,
        "date": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    STATE.write_text(json.dumps(state, indent=1, ensure_ascii=False), "utf-8")
    # La banque dispose de son propre journal, y compris si une mise à jour est interrompue.
    try:
        if audio:
            banque.installer(Path(game_dir), AUDIO, mcc, log)
        elif audio is False:
            banque.restaurer(AUDIO, log)
    except (OSError, ValueError, RuntimeError) as exc:
        raise InstallError(f"Modules installés, opération musicale incomplète. {exc}") from exc
    state["audio"] = AUDIO.exists()
    STATE.write_text(json.dumps(state, indent=1, ensure_ascii=False), "utf-8")
    log(f"Installé : {len(report['fichiers'])} fichiers en {time.time() - t:.1f} s → {MOD_DIR}")
    return state


EXPORT_MARK = "HaloWars-CORP.json"


def export(selection: list[str], game_dir: Path, root: Path, version: str, dest: Path,
           overrides: dict | None = None, log=print) -> Path:
    """Installation manuelle : compile le mod dans `dest` sans toucher à ModManifest.txt.
    Le joueur place le dossier où il veut et écrit son chemin dans ModManifest.txt.
    `dest` doit être absent, vide, ou un export précédent (fichier HaloWars-CORP.json)."""
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    import build as build_mod
    from .source import EraSource

    dest = Path(dest).resolve()
    if not is_game_dir(game_dir):
        raise InstallError(f"Halo Wars: Definitive Edition introuvable dans {game_dir}")
    if dest.exists() and any(dest.iterdir()) and not (dest / EXPORT_MARK).is_file():
        raise InstallError(f"{dest} n'est pas vide : choisis un dossier vide (ou un export précédent du mod)")
    if dest == MOD_DIR.resolve():
        raise InstallError("ce dossier est celui de l'installation automatique : choisis-en un autre")
    staging = dest.parent / (dest.name + ".tmp-corp")
    if staging.exists():
        shutil.rmtree(staging)
    source = EraSource(game_dir)
    try:
        report = build_mod.build(selection, staging, source, overrides or {}, root=root, log=log,
                                 out_guard=dest.parent)
    except Exception:
        shutil.rmtree(staging, ignore_errors=True)
        raise
    finally:
        source.close()
    staging.with_suffix(".build.json").unlink(missing_ok=True)  # récapitulatif écrit par build()
    info = {"version": version, "selection": selection, "reglages": overrides or {}, "modules": report["modules"],
            "fichiers": sorted(report["fichiers"]), "date": time.strftime("%Y-%m-%d %H:%M:%S")}
    (staging / EXPORT_MARK).write_text(json.dumps(info, indent=1, ensure_ascii=False), "utf-8")
    dll = native_dll(root)
    if dll:
        (staging / "natif").mkdir()
        shutil.copyfile(dll, staging / "natif" / NATIVE_NAME)
    (staging / "LISEZ-MOI.txt").write_text(manual_readme(version, selection), "utf-8")
    if dest.exists():
        shutil.rmtree(dest)
    staging.rename(dest)
    log(f"Mod exporté : {len(report['fichiers'])} fichiers → {dest}")
    log(f"Pour l'activer : écrire ce chemin dans {MANIFEST}")
    return dest


def manual_readme(version: str, selection: list[str]) -> str:
    return (f"HALO WARS — Community Overhaul & Restoration Project {version} ({', '.join(selection)})\n"
            "Installation manuelle\n\n"
            "1. Place ce dossier où tu veux (par exemple Documents\\HaloWars-CORP).\n"
            f"2. Ouvre {MANIFEST} avec le Bloc-notes\n"
            "   (crée le fichier s'il n'existe pas).\n"
            "3. Écris-y le chemin complet de ce dossier, seul sur la ligne, puis enregistre.\n"
            "   Exemple : C:\\Users\\Toi\\Documents\\HaloWars-CORP\n"
            "4. Lance le jeu.\n\n"
            "Fonctions en jeu (facultatif) : copie natif\\version.dll dans le dossier du jeu, à côté de\n"
            "   xgameFinal.exe. Couleur des armées : dans le salon d'escarmouche, clic sur un joueur\n"
            "   ou une IA, PARAMÈTRES JOUEUR, ligne « Couleur ».\n\n"
            "Désinstallation : vide ModManifest.txt (ou remets-y le chemin de ton ancien mod)\n"
            "   et supprime version.dll du dossier du jeu si tu l'y avais copié.\n"
            "Ce dossier contient des fichiers dérivés du jeu : ne le publie pas, partage plutôt l'installeur .exe.\n")


def uninstall(log=print) -> None:
    """Rétablit ModManifest.txt tel qu'il était avant la première installation et supprime le mod.
    Si le joueur a entre-temps pointé ModManifest vers un autre mod, on n'y touche pas."""
    if game_running():
        raise InstallError("Le jeu est lancé : ferme-le avant de désinstaller.")
    st = status()
    if not st.installed and not HOME.exists():
        log("Le mod n'est pas installé.")
        return
    from . import banque
    banque.restaurer(AUDIO, log)
    if st.active:
        before = st.state.get("manifest_avant")
        if st.state.get("manifest_existait") and before is not None:
            MANIFEST.write_bytes(before.encode("utf-8"))
            log(f"ModManifest.txt rétabli : {before.strip() or '(vide)'}")
        else:
            MANIFEST.unlink(missing_ok=True)
            log("ModManifest.txt retiré (il n'existait pas avant l'installation)")
    elif st.manifest is not None:
        log("ModManifest.txt pointe vers un autre mod : laissé tel quel")
    remove_native(st.state.get("natif"), log)
    # Sécurité : on ne supprime que notre propre dossier
    if HOME.name == "HaloWars-CORP" and HOME.parent == LOCAL and HOME.exists():
        shutil.rmtree(HOME)
        log(f"Dossier supprimé : {HOME}")
    log("Désinstallation terminée : le jeu est revenu à son état d'origine.")
