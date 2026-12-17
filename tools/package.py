"""Build automatique de la version distribuable (PLAN M-05) : un seul .exe d'installation.

Usage : python tools/package.py            (ou double-clic sur construire.bat)

Étapes, toutes bloquantes :
  1. tests unitaires ;
  2. compilation de chaque édition depuis le jeu d'origine, puis validation des références ;
  3. empaquetage de l'installeur graphique (installer/app.py) avec PyInstaller.
Résultat : dist/HaloWars-CORP-Installateur-<version>.exe. Il ne contient aucun fichier du jeu :
seulement l'outillage, les modules et les éditions ; le mod est compilé chez le joueur.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable


def step(title: str, cmd: list[str]) -> None:
    print(f"\n=== {title}", flush=True)
    r = subprocess.run(cmd, cwd=ROOT)
    if r.returncode:
        print(f"ÉCHEC : {title}", file=sys.stderr)
        raise SystemExit(r.returncode)


def main() -> int:
    t = time.time()
    version = (ROOT / "VERSION").read_text("utf-8").strip()
    step("Tests unitaires", [PY, "-m", "unittest", "discover", "-s", "tests"])
    step("Génération du module forces-speciales", [PY, "tools/gen_forces_speciales.py"])
    step("Génération du module batiments", [PY, "tools/gen_batiments.py"])

    vanilla = ROOT / "_vanilla"
    if not vanilla.is_dir():
        print("_vanilla absent : lance d'abord tools/extract.py (nécessaire à la validation)", file=sys.stderr)
        return 1
    for ed in sorted(p.stem for p in (ROOT / "editions").glob("*.json")):
        out = ROOT / "build" / ed
        step(f"Compilation de l'édition {ed}", [PY, "tools/build.py", ed, "--out", str(out)])
        step(f"Validation de l'édition {ed}", [PY, "tools/validate.py", str(out)])

    step("Compilation de la partie native (version.dll)", [PY, "tools/build_native.py"])

    name = f"HaloWars-CORP-Installateur-{version}"
    work = ROOT / "build" / "_pyinstaller"
    sep = ";" if sys.platform == "win32" else ":"
    step("Empaquetage de l'installeur", [
        PY, "-m", "PyInstaller", "--noconfirm", "--clean", "--onefile", "--windowed",
        "--name", name, "--distpath", str(ROOT / "dist"), "--workpath", str(work), "--specpath", str(work),
        "--paths", str(ROOT / "tools"), "--hidden-import", "build",
        "--hidden-import", "PIL.DdsImagePlugin", "--hidden-import", "_cffi_backend",
        "--collect-all", "pyvgmstream", "--collect-binaries", "_sounddevice_data",
        *[arg for dep in ("pyvgmstream", "sounddevice", "numpy", "Pillow", "cffi")
          for arg in ("--copy-metadata", dep)],
        "--add-data", f"{ROOT / 'modules'}{sep}modules",
        "--add-data", f"{ROOT / 'editions'}{sep}editions",
        "--add-data", f"{ROOT / 'VERSION'}{sep}.",
        "--add-data", f"{ROOT / 'build' / 'natif' / 'version.dll'}{sep}natif",
        "--add-binary", f"{ROOT / 'build' / 'natif' / 'niveau.dll'}{sep}natif",
        str(ROOT / "installer" / "app.py"),
    ])
    exe = ROOT / "dist" / f"{name}.exe"
    (ROOT / "dist" / "LISEZ-MOI.txt").write_text(
        f"HALO WARS — Community Overhaul & Restoration Project {version}\n\n"
        "Installation : lancer le .exe, choisir l'expérience, cliquer sur « Installer / mettre à jour ».\n"
        "Désinstallation : relancer le .exe, cliquer sur « Désinstaller ». Le jeu revient à son état d'origine.\n"
        "Installation manuelle : bouton « Exporter (installation manuelle)… » du .exe, ou dossiers prêts dans\n"
        "installation-manuelle\\ : placer le dossier où l'on veut et écrire son chemin dans ModManifest.txt.\n\n"
        "Le mod est compilé sur ton PC à partir de ton propre jeu (Steam) : aucun fichier du jeu n'est distribué.\n"
        "Options dans le dossier du jeu • version.dll et remplacement réversible de Sounds.pck. Mod : %LOCALAPPDATA%\\HaloWars-CORP\n",
        "utf-8")
    shutil.rmtree(work, ignore_errors=True)

    # Installation manuelle : un dossier prêt à l'emploi par édition (usage personnel : il contient
    # des fichiers dérivés du jeu, à ne pas publier — on distribue l'installeur).
    sys.path.insert(0, str(ROOT / "tools"))
    from hwtools.install import EXPORT_MARK, manual_readme
    manual = ROOT / "dist" / "installation-manuelle"
    if manual.exists():
        shutil.rmtree(manual)
    for ed in sorted(p.stem for p in (ROOT / "editions").glob("*.json")):
        dest = manual / f"HaloWars-CORP-{ed}"
        shutil.copytree(ROOT / "build" / ed, dest)
        (dest / "natif").mkdir()
        shutil.copyfile(ROOT / "build" / "natif" / "version.dll", dest / "natif" / "version.dll")
        rep = json.loads((ROOT / "build" / f"{ed}.build.json").read_text("utf-8"))
        (dest / EXPORT_MARK).write_text(json.dumps({"version": version, "selection": [ed], "modules": rep["modules"],
                                                    "fichiers": sorted(rep["fichiers"])}, indent=1,
                                                   ensure_ascii=False), "utf-8")
        (dest / "LISEZ-MOI.txt").write_text(manual_readme(version, [ed]), "utf-8")
    print(f"Dossiers d'installation manuelle : {manual}")
    print(f"\nOK en {time.time() - t:.0f} s : {exe} ({exe.stat().st_size / 1e6:.1f} Mo)")
    (ROOT / "dist" / "build.json").write_text(json.dumps({"version": version, "exe": exe.name,
                                                          "date": time.strftime("%Y-%m-%d %H:%M:%S")}), "utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
