"""Scripts de déclencheurs du jeu (*.triggerscript) : signatures et construction (PLAN M-12, G-10).

Le jeu identifie une condition ou un effet par son DBID et sa version ; chaque entrée ou sortie par son SigID.
Les noms (Type="", Name="") sont facultatifs : les scripts compilés du jeu les laissent vides. Les signatures
sont relevées dans les scripts du jeu d'origine (`signatures()`), puis utilisées pour écrire de nouveaux
déclencheurs (`Bloc`).
"""
from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path
from xml.sax.saxutils import escape


@dataclass
class Signature:
    genre: str          # "Condition" ou "Effect"
    type: str
    dbid: int
    version: int
    entrees: dict[str, tuple[int, bool]] = field(default_factory=dict)   # nom -> (SigID, facultatif)
    sorties: dict[str, tuple[int, bool]] = field(default_factory=dict)
    types: dict[str, str] = field(default_factory=dict)                  # nom -> type de variable vu


def signatures(dossier: Path) -> dict[str, Signature]:
    """Relève les signatures (clé : Type) dans les scripts nommés du jeu ; la version la plus récente gagne."""
    sig: dict[str, Signature] = {}
    for f in sorted(dossier.rglob("*.triggerscript")):
        try:
            root = ET.parse(f).getroot()
        except ET.ParseError:
            continue
        tv = {v.get("ID"): v.get("Type") for v in root.iter("TriggerVar")}
        for genre in ("Condition", "Effect"):
            for el in root.iter(genre):
                t = el.get("Type")
                if not t:
                    continue
                v = int(el.get("Version", "1"))
                s = sig.get(t)
                if s and s.version > v:
                    continue
                if not s or s.version < v:
                    s = sig[t] = Signature(genre, t, int(el.get("DBID")), v)
                for io in el:
                    nom = io.get("Name")
                    if not nom:
                        continue
                    cible = s.entrees if io.tag == "Input" else s.sorties
                    cible[nom] = (int(io.get("SigID")), io.get("Optional") == "true")
                    if (io.text or "").strip() in tv:
                        s.types.setdefault(nom, tv[io.text.strip()])
    return sig


class Bloc:
    """Ajoute des variables et des déclencheurs à un script existant, numérotés après les siens."""

    def __init__(self, script: Path, sigs: dict[str, Signature], marge: int = 0):
        """marge : écart laissé après les identifiants du script, pour les ajouts d'un autre module au même
        script (forces-speciales ajoute ses variables et effets juste après ceux de skirmishai)."""
        root = ET.parse(script).getroot()
        self.sigs = sigs
        ids = [int(v.get("ID")) for v in root.find("TriggerVars")]
        self.var = max(ids) + 1 + marge
        self.trig = 1 + max(int(t.get("ID")) for t in root.find("Triggers")) + marge
        self.cond = 1 + max((int(c.get("ID")) for c in root.iter("Condition")), default=-1) + marge
        self.eff = 1 + max((int(e.get("ID")) for e in root.iter("Effect")), default=-1) + marge
        self.vars: list[str] = []
        self.triggers: list[str] = []
        self.noms: dict[str, int] = {}

    # --- variables ----------------------------------------------------------------------------------
    def v(self, type_: str, valeur=None, nom: str = "") -> int:
        """Nouvelle variable ; valeur None = vide (sortie, ou valeur fournie par le jeu)."""
        i = self.var
        self.var += 1
        if valeur is None:
            self.vars.append(f'<TriggerVar ID="{i}" Type="{type_}" Name="{escape(nom)}" IsNull="false" />')
        else:
            if isinstance(valeur, bool):
                valeur = "True" if valeur else "False"
            self.vars.append(f'<TriggerVar ID="{i}" Type="{type_}" Name="{escape(nom)}" IsNull="false">{escape(str(valeur))}</TriggerVar>')
        if nom:
            self.noms[nom] = i
        return i

    def nul(self, type_: str) -> int:
        i = self.var
        self.var += 1
        self.vars.append(f'<TriggerVar ID="{i}" Type="{type_}" Name="" IsNull="true" />')
        return i

    # --- conditions et effets ----------------------------------------------------------------------
    def _corps(self, s: Signature, args: dict[str, int]) -> str:
        lignes = []
        # Plusieurs noms peuvent désigner le même SigID (FirstInt / FirstCount) : un seul suffit.
        # Le jeu attend TOUS les paramètres de la signature : un paramètre facultatif non utilisé pointe vers
        # une variable vide (IsNull="true"), comme dans ses scripts ; absent, il plante (pointeur nul, v0.10.0).
        for balise, table in (("Input", s.entrees), ("Output", s.sorties)):
            vus = {table[n][0] for n in args if n in table}
            for nom, (sid, fac) in table.items():
                if nom in args:
                    lignes.append(f'<{balise} Name="{nom}" SigID="{sid}" Optional="{str(fac).lower()}">{args[nom]}</{balise}>')
                elif sid in vus:
                    continue  # autre nom du même SigID (FirstInt / FirstCount)
                elif not fac:
                    raise ValueError(f"{s.type} : {balise} obligatoire {nom} manquante")
                else:
                    if nom not in s.types:
                        raise ValueError(f"{s.type} : type inconnu pour le paramètre facultatif {nom}")
                    lignes.append(f'<{balise} Name="{nom}" SigID="{sid}" Optional="true">{self.nul(s.types[nom])}</{balise}>')
                    vus.add(sid)
        inconnus = set(args) - set(s.entrees) - set(s.sorties)
        if inconnus:
            raise ValueError(f"{s.type} : paramètres inconnus {sorted(inconnus)}")
        return "".join(lignes)

    def c(self, type_: str, invert: bool = False, **args) -> str:
        s = self.sigs[type_]
        assert s.genre == "Condition", type_
        i = self.cond
        self.cond += 1
        return (f'<Condition ID="{i}" Type="{type_}" DBID="{s.dbid}" Version="{s.version}" CommentOut="false" '
                f'Invert="{str(invert).lower()}" Async="false" AsyncParameterKey="0">{self._corps(s, args)}</Condition>')

    def e(self, type_: str, **args) -> str:
        s = self.sigs[type_]
        assert s.genre == "Effect", type_
        i = self.eff
        self.eff += 1
        return f'<Effect ID="{i}" Type="{type_}" DBID="{s.dbid}" Version="{s.version}" CommentOut="false">{self._corps(s, args)}</Effect>'

    # --- déclencheurs ------------------------------------------------------------------------------
    def id_trigger(self) -> int:
        i = self.trig
        self.trig += 1
        return i

    def trigger(self, ident: int, nom: str, conditions: list[str], vrai: list[str], faux: list[str] | None = None,
                actif: bool = False, conditionnel: bool = False, ou: bool = False, frequence: int = 0) -> None:
        cond = "".join(conditions)
        bloc = f"<{'Or' if ou else 'And'}>{cond}</{'Or' if ou else 'And'}>" if cond else "<And />"
        self.triggers.append(
            f'<Trigger ID="{ident}" Name="{escape(nom)}" Active="{str(actif).lower()}" EvaluateFrequency="{frequence}" '
            f'EvalLimit="0" CommentOut="false" ConditionalTrigger="{str(conditionnel).lower()}" X="0" Y="0" '
            f'GroupID="-1" TemplateID="-1"><TriggerConditions>{bloc}</TriggerConditions>'
            f'<TriggerEffectsOnTrue>{"".join(vrai)}</TriggerEffectsOnTrue>'
            f'<TriggerEffectsOnFalse>{"".join(faux or [])}</TriggerEffectsOnFalse></Trigger>')

    def operations(self) -> str:
        """Opérations de patch (<Add>) qui ajoutent les variables et déclencheurs au script."""
        v = "\n      ".join(self.vars)
        t = "\n      ".join(self.triggers)
        return (f'    <Add parent="TriggerVars">\n      {v}\n    </Add>\n'
                f'    <Add parent="Triggers">\n      {t}\n    </Add>\n')
