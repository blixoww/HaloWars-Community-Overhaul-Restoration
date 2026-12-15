"""Dépendances graphiques d'un modèle (.vis) et leur disponibilité en escarmouche (PLAN R-03, R-06).

L'escarmouche ne charge que certaines archives (root.era, scenarioshared.era, *_update.era) : un modèle de la
campagne dont les fichiers ne sont que dans PHXscnNN.era est invisible. Ce module suit les références réelles :
.vis -> <file>/<damagefile> (.ugx, .uax), effets (.pfx), sous-modèles (.vis) ; .ugx -> textures (.ddx) qu'il cite.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ESCARMOUCHE = {"root.era", "scenarioshared.era"}


class Index:
    def __init__(self, vanilla: Path, module: Path | None = None):
        """module : dossier files/ d'un module ; ses fichiers comptent comme présents en escarmouche (le mod les
        installe) et leurs dépendances sont suivies (modèles repris d'un autre mod)."""
        self.root = Path(vanilla)
        self.module = {p.relative_to(module).as_posix().lower(): p for p in Path(module).rglob("*") if p.is_file()} \
            if module and Path(module).is_dir() else {}
        idx = json.loads((self.root / "_index.json").read_text("utf-8"))
        self.eras: dict[str, set[str]] = {}
        for k, v in idx["files"].items():
            self.eras.setdefault(k.lower(), set()).add(v)
        for k, v in idx["collisions"].items():
            self.eras.setdefault(k.lower(), set()).update(v)

    def connu(self, p: str) -> bool:
        return p.lower() in self.eras or p.lower() in self.module

    def en_escarmouche(self, p: str) -> bool:
        if p.lower() in self.module:
            return True
        e = {x.lower() for x in self.eras.get(p.lower(), set())}
        return bool(e & ESCARMOUCHE) or any(x.endswith("_update.era") for x in e)

    def lire(self, p: str) -> bytes | None:
        if p.lower() in self.module:
            return self.module[p.lower()].read_bytes()
        f = self.root / p
        return f.read_bytes() if f.is_file() else None

    def _art(self, nom: str, exts) -> list[str]:
        nom = nom.replace("\\", "/").strip().strip("/").lower()
        return [p for p in (f"art/{nom}{e}" for e in exts) if self.connu(p)]

    def dependances(self, vis: str) -> set[str]:
        """Tous les fichiers dont dépend le modèle `vis` (chemin art/... .vis)."""
        vus: set[str] = set()
        pile = [vis.replace("\\", "/").lower()]
        while pile:
            p = pile.pop()
            if p in vus or not self.connu(p):
                continue
            vus.add(p)
            data = self.lire(p)
            if data is None:
                continue
            if p.endswith(".vis"):
                txt = data.decode("utf-8", "replace")
                for m in re.findall(r"<(?:file|damagefile)>([^<]+)<", txt):
                    pile += self._art(m, (".ugx", ".uax", ".vis"))
                for m in re.findall(r'name="([^"]*\\[^"]*)"', txt):
                    pile += self._art(m, (".pfx", ".vis", ".ugx"))
                dmg = p[:-4] + ".dmg"
                if self.connu(dmg):
                    pile.append(dmg)
            elif p.endswith(".ugx"):
                for m in re.findall(rb"[\\/]([A-Za-z0-9_\\/]+)", data):  # textures en « \ » ou « / » (Falcon)
                    pile += self._art(m.decode(), (".ddx",))
        return vus

    def manquants(self, vis: str) -> list[str]:
        return sorted(p for p in self.dependances(vis) if not self.en_escarmouche(p))
