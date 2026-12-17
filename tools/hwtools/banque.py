"""Gestion réversible de Sounds.pck pour l'installation automatique."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile

from . import wwise


def empreinte(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def sauvegarde(pack):
    return pack.with_name("Sounds.pck.corp-original")


def etat(journal, jeu=None):
    info = json.loads(journal.read_text("utf8"))
    racine = Path(info["jeu"])
    wwise.verifier(jeu is None or racine.resolve() == jeu.resolve(),
                   "restaurer la précédente installation avant de changer de dossier")
    pack = racine / wwise.PACK
    backup = sauvegarde(pack)
    wwise.verifier(pack.is_file() and not pack.is_symlink(), "Sounds.pck absent ou redirigé")
    courant = empreinte(pack)
    wwise.verifier(courant in (info["original"], info["mod"]),
                   "Sounds.pck a changé depuis l’installation. Sauvegarde conservée, aucun remplacement.")
    if courant != info["original"] or backup.exists():
        wwise.verifier(backup.is_file() and not backup.is_symlink() and empreinte(backup) == info["original"],
                       "copie originale manquante ou altérée")
    return pack, backup, info, courant


def restaurer(journal, log):
    if not journal.exists():
        return
    pack, backup, info, courant = etat(journal)
    if courant != info["original"]:
        os.replace(backup, pack)
    elif backup.exists():
        backup.unlink()
    journal.unlink()
    log("Musique d’origine rétablie.")


def installer(jeu, journal, mcc, log):
    pack = jeu.resolve() / wwise.PACK
    backup = sauvegarde(pack)
    wwise.verifier(pack.is_file() and not pack.is_symlink(), "Sounds.pck absent ou redirigé")
    if journal.exists():
        _, _, info, courant = etat(journal, jeu)
        if courant == info["mod"] and info["revision"] == wwise.HIRC and info["mcc"] == str(mcc):
            log("Musique intégrée déjà active, banque vérifiée.")
            return
        restaurer(journal, log)
    wwise.verifier(not backup.exists(), f"sauvegarde existante à conserver • {backup}")
    playlists = wwise.selection(mcc)
    taille = pack.stat().st_size
    wwise.verifier(shutil.disk_usage(pack.parent).free > taille + 128*1024**2,
                   "espace insuffisant sur le disque du jeu")
    log("Préparation d’une copie locale de Sounds.pck. Le jeu doit rester fermé.")
    avant = empreinte(pack)
    with tempfile.TemporaryDirectory(prefix="corp-musique-", dir=pack.parent) as tmp:
        nouveau = Path(tmp) / pack.name
        wwise.construire(pack, nouveau, playlists, log)
        wwise.verifier(nouveau.stat().st_size == taille, "taille de la banque modifiée")
        apres = empreinte(nouveau)
        wwise.verifier(avant != apres and empreinte(pack) == avant, "archive modifiée en cours de compilation")
        info = dict(jeu=str(jeu.resolve()), original=avant, mod=apres, revision=wwise.HIRC, mcc=str(mcc))
        journal.parent.mkdir(parents=True, exist_ok=True)
        with journal.open("x", encoding="utf8") as f:
            json.dump(info, f)
            f.flush()
            os.fsync(f.fileno())
        # Sur NTFS le second lien préserve le fichier d'origine lors du remplacement atomique.
        try:
            os.link(pack, backup)
        except OSError:
            journal.unlink()
            raise
        try:
            os.replace(nouveau, pack)
        except OSError:
            backup.unlink()
            journal.unlink()
            raise
    log("Musique intégrée • 34 séquences installées. Lancer normalement depuis Steam.")


def diagnostic(jeu, log):
    """Tester la compilation, la réinstallation et la restauration dans un répertoire jetable."""
    from .musique import dossier
    with tempfile.TemporaryDirectory(prefix="corp-test-") as tmp:
        racine = Path(tmp)
        cible = racine / wwise.PACK
        cible.parent.mkdir(parents=True)
        journal = racine / "musique.json"
        source = jeu / wwise.PACK
        original = sauvegarde(source) if sauvegarde(source).is_file() else source
        shutil.copyfile(original, cible)
        installer(racine, journal, dossier(), log)
        installer(racine, journal, dossier(), log)
        with cible.open("rb") as f, original.open("rb") as ref:
            segments = wwise.analyser(f, False)
            pos = 0
            for offset,taille in sorted((offset, s.frames*4) for s in segments for offset in s.positions):
                while pos < offset:
                    n = min(offset-pos, 4*1024**2)
                    wwise.verifier(wwise.lire(f,pos,n) == wwise.lire(ref,pos,n), "modification hors musique")
                    pos += n
                wwise.verifier(offset == pos and any(wwise.lire(f,offset,taille)), "plage vide ou superposée")
                pos += taille
            f.seek(pos)
            ref.seek(pos)
            while bloc := ref.read(4194304):
                wwise.verifier(f.read(len(bloc)) == bloc, "fin de banque modifiée")
            wwise.verifier(not f.read(1), "taille de banque modifiée")
        restaurer(journal, log)
        wwise.verifier(empreinte(cible) == empreinte(original) and not journal.exists(), "restauration incomplète")
        log("68 plages vérifiées, autres octets identiques, SHA-256 restauré.")
    return 0
