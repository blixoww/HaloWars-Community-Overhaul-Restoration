"""Sources du jeu d'origine pour le compilateur.

- DirSource : arbre déjà extrait (_vanilla), pour le développement ;
- EraSource : lit directement les archives .era du jeu installé chez le joueur, sans rien extraire
  sur le disque. C'est ce qu'utilise l'installeur : aucun fichier Microsoft n'est distribué.

Les deux renvoient le même contenu : XMB convertis en XML, même règle de priorité que
tools/extract.py (root.era d'abord, les *_update.era en dernier, le reste par ordre alphabétique).
"""
from __future__ import annotations

from pathlib import Path

from .era import EraArchive
from .xmb import xmb_to_xml


def era_order(p: Path) -> tuple:
    n = p.stem.lower()
    return (0 if n == "root" else 2 if n.endswith("_update") else 1, n)


class DirSource:
    def __init__(self, root: Path):
        self.root = Path(root)
        self.name = self.root.name

    def diffuses(self):
        return sorted(p.relative_to(self.root).as_posix().lower() for faction in ("unsc", "covenant", "environment", "flood", "forerunner")
                      for p in (self.root / "art" / faction).rglob("*_df.ddx") if p.is_file())

    def terrains(self):
        return sorted(p.relative_to(self.root).as_posix().lower()
                      for p in (self.root / "art/terrain").rglob("*_df.ddx") if p.is_file())

    def particles(self):
        return sorted(p.relative_to(self.root).as_posix().lower()
                      for p in (self.root / "art/effects").rglob("*.pfx") if p.is_file())

    def exists(self, rel: str) -> bool:
        return (self.root / rel).is_file()

    def read(self, rel: str) -> bytes:
        return (self.root / rel).read_bytes()


class EraSource:
    def __init__(self, game_dir: Path):
        self.game_dir = Path(game_dir)
        self.name = self.game_dir.name
        eras = sorted(self.game_dir.glob("*.era"), key=era_order)
        if not eras:
            raise FileNotFoundError(f"aucune archive .era dans {self.game_dir}")
        self._archives = [EraArchive(p, lazy=True) for p in eras]
        # chemin normalisé (sans .xmb, minuscules) -> (archive, entrée, est_xmb) ; le dernier gagne
        self._index: dict[str, tuple] = {}
        for arc in self._archives:
            for e in arc.files:
                rel = e.name.replace("\\", "/")
                xmb = rel.lower().endswith(".xmb")
                if xmb:
                    rel = rel[:-4]
                self._index[rel.lower()] = (arc, e, xmb)

    def exists(self, rel: str) -> bool:
        return rel.replace("\\", "/").lower() in self._index

    def read(self, rel: str) -> bytes:
        arc, e, xmb = self._index[rel.replace("\\", "/").lower()]
        data = arc.read(e)
        return xmb_to_xml(data) if xmb else data

    def diffuses(self):
        return sorted(p for p in self._index if p.endswith("_df.ddx") and p.startswith(
            ("art/unsc/", "art/covenant/", "art/environment/", "art/flood/", "art/forerunner/")))

    def terrains(self):
        return sorted(p for p in self._index if p.startswith("art/terrain/") and p.endswith("_df.ddx"))

    def particles(self):
        return sorted(p for p in self._index if p.startswith("art/effects/") and p.endswith(".pfx"))

    def close(self) -> None:
        for a in self._archives:
            a.close()
