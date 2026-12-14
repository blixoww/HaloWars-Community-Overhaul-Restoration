"""Modules et éditions du mod (PLAN M-01).

`modules/<id>/module.json` :
    {
      "id": "exemple",                       # = nom du dossier
      "nom": "Nom affiché",
      "description": "…",
      "version": "0.1.0",
      "dependances": ["autre-module"],       # doivent être présents dans le build
      "incompatibilites": ["module-x"],      # ne doivent pas l'être
      "editions": ["remaniee"],
      "ordre": 50,                           # facultatif : ordre d'application (petit = tôt)
      "reglages": {"cle": {"type": "bool|int|float|str|couleur", "defaut": …, "description": "…",
                           "min": …, "max": …}}          # min/max : facultatifs (int, float)
    Type couleur : "#RRGGBB", ou "" pour « ne rien changer ».
    }
Contenu : `patches/*.xml` (opérations, voir patch.py), appliqués par ordre alphabétique,
et `files/` (fichiers entiers, même arborescence que le jeu), copiés avant les patchs.

`editions/<id>.json` : {"id": …, "nom": …, "description": …, "modules": [ids…]}
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

EDITIONS = ("remaniee",)
# Éditions retirées le 14/12/2026 (une seule édition, la Remaniée) : anciens noms acceptés
ANCIENNES = {"classique-plus": "remaniee", "etendue": "remaniee"}
def _couleur(v) -> str:
    v = str(v).strip()
    if v and not (len(v) == 7 and v[0] == "#" and all(c in "0123456789abcdefABCDEF" for c in v[1:])):
        raise ValueError(v)
    return v.upper()


TYPES = {"bool": bool, "int": int, "float": float, "str": str, "couleur": _couleur}


class ModuleError(Exception):
    pass


@dataclass
class Module:
    id: str
    path: Path
    nom: str
    description: str = ""
    version: str = "0.0.0"
    ordre: int = 50  # ordre d'application (petit = tôt) ; les dépendances passent toujours avant
    dependances: list = field(default_factory=list)
    incompatibilites: list = field(default_factory=list)
    editions: list = field(default_factory=list)
    reglages: dict = field(default_factory=dict)

    @property
    def patches(self) -> list[Path]:
        d = self.path / "patches"
        return sorted(d.glob("*.xml")) if d.is_dir() else []

    @property
    def files_dir(self) -> Path:
        return self.path / "files"

    def settings(self, overrides: dict | None = None) -> dict:
        """Valeurs des réglages : défauts du module, remplacés par `overrides` (texte converti)."""
        out = {k: v.get("defaut") for k, v in self.reglages.items()}
        for k, raw in (overrides or {}).items():
            if k not in self.reglages:
                raise ModuleError(f"{self.id} : réglage inconnu « {k} »")
            t = self.reglages[k].get("type", "str")
            if t == "bool":
                out[k] = str(raw).strip().casefold() in ("1", "true", "vrai", "oui", "yes", "on")
            else:
                try:
                    out[k] = TYPES[t](raw)
                except (KeyError, ValueError) as e:
                    raise ModuleError(f"{self.id} : valeur « {raw} » invalide pour {k} ({t})") from e
                lo, hi = self.reglages[k].get("min"), self.reglages[k].get("max")
                if (lo is not None and out[k] < lo) or (hi is not None and out[k] > hi):
                    raise ModuleError(f"{self.id} : {k} = {out[k]} hors des bornes [{lo} ; {hi}]")
        return out


def load_module(path: Path) -> Module:
    meta_path = path / "module.json"
    if not meta_path.exists():
        raise ModuleError(f"{path} : module.json manquant")
    meta = json.loads(meta_path.read_text("utf-8"))
    for key in ("id", "nom"):
        if key not in meta:
            raise ModuleError(f"{meta_path} : champ « {key} » manquant")
    if meta["id"] != path.name:
        raise ModuleError(f"{meta_path} : id « {meta['id']} » différent du dossier « {path.name} »")
    unknown = set(meta.get("editions", [])) - set(EDITIONS) - set(ANCIENNES)
    if unknown:
        raise ModuleError(f"{meta['id']} : éditions inconnues {sorted(unknown)}")
    for k, spec in meta.get("reglages", {}).items():
        if spec.get("type", "str") not in TYPES:
            raise ModuleError(f"{meta['id']} : type de réglage invalide pour {k}")
    fields = {k: meta[k] for k in ("description", "version", "ordre", "dependances", "incompatibilites",
                                   "editions", "reglages") if k in meta}
    return Module(id=meta["id"], path=path, nom=meta["nom"], **fields)


def load_all(modules_dir: Path) -> dict[str, Module]:
    return {p.name: load_module(p) for p in sorted(modules_dir.iterdir()) if p.is_dir()}


def load_edition(editions_dir: Path, name: str) -> list[str]:
    p = editions_dir / f"{ANCIENNES.get(name, name)}.json"
    if not p.exists():
        raise ModuleError(f"édition inconnue « {name} »")
    return list(json.loads(p.read_text("utf-8")).get("modules", []))


def resolve_order(selected: list[str], available: dict[str, Module]) -> list[Module]:
    """Vérifie dépendances et incompatibilités, puis trie (dépendances d'abord, ordre stable)."""
    missing = [m for m in selected if m not in available]
    if missing:
        raise ModuleError(f"modules introuvables : {missing}")
    chosen = set(selected)
    for mid in selected:
        mod = available[mid]
        absent = [d for d in mod.dependances if d not in chosen]
        if absent:
            raise ModuleError(f"{mid} dépend de {absent}, absents de la sélection")
        clash = [i for i in mod.incompatibilites if i in chosen]
        if clash:
            raise ModuleError(f"{mid} est incompatible avec {clash}")
    order, state = [], {}
    selected = sorted(selected, key=lambda m: available[m].ordre)  # tri stable : à ordre égal, celui de la sélection

    def visit(mid, chain):
        if state.get(mid) == "fait":
            return
        if state.get(mid) == "en cours":
            raise ModuleError("dépendance circulaire : " + " -> ".join(chain + [mid]))
        state[mid] = "en cours"
        for d in available[mid].dependances:
            visit(d, chain + [mid])
        state[mid] = "fait"
        order.append(available[mid])

    for mid in selected:
        visit(mid, [])
    return order
