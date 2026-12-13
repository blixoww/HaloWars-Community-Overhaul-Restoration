"""Moteur de patch XML des modules (PLAN M-02).

Un fichier `modules/<id>/patches/*.xml` contient une ou plusieurs opérations sur un fichier du jeu :

    <Patches>
      <Patch target="data/objects.xml">
        <Add parent="Object[@name='cov_bldg_barracks_01']">
          <Command Type="TrainSquad" Position="0">cpgn_inf_needlerElite_01</Command>
        </Add>
        <Set path="Object[@name='unsc_inf_marine_01']/Hitpoints">800</Set>
        <Set path="Object[@name='unsc_inf_marine_01']" attribute="dbid">148</Set>
        <Remove path="Object[@name='x']/Flag[.='Repairable']" />
        <Replace path="Object[@name='x']/Visual"><Visual>a\b.vis</Visual></Replace>
        <Copy path="Object[@name='x']" set-name="x_copie" set-dbid="60001" />
        <Scale path="Object[ObjectClass='Building']/BuildPoints" all="true" factor="{{vitesse|inverse}}" />
      </Patch>
    </Patches>

Chemins : sous-ensemble d'XPath relatif à l'élément racine du fichier cible.
  - étapes séparées par `/` ; `//` = n'importe quelle profondeur ; `*` = toute balise ; `.` = élément courant
  - prédicats : `[@a]`, `[@a='v']`, `[.='v']` (texte), `[enfant='v']`, `[n]` (1 = premier), `[last()]`
  - **toutes les comparaisons de valeurs ignorent la casse**, comme le moteur du jeu pour les noms.
Attributs communs aux opérations :
  - `all="true"` : plusieurs cibles permises (sinon exactement une) ;
  - `optional="true"` : aucune cible permise (l'opération ne fait rien) ;
  - `si="reglage"` / `si="!reglage"` : n'appliquer que si le réglage du module est vrai / faux.
`Scale decimal="true"` garde une valeur décimale même si l'origine est entière.
`Set` ne touche pas une valeur numériquement égale (« 0 » et « 0.0 »).
`<Patch target="nouveau" source="fichier du jeu">` crée un fichier à partir d'un fichier du jeu.
`Add` accepte `position="first"`, `position="last"` (défaut) ou un index entier.
"""
from __future__ import annotations

import copy
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass


class PatchError(Exception):
    pass


# --- Chemins --------------------------------------------------------------------------------
@dataclass
class _Step:
    descendant: bool
    tag: str
    preds: list


_PRED_ATTR = re.compile(r"""^@([\w:.-]+)\s*(?:=\s*(['"])(.*)\2)?$""", re.S)
_PRED_TEXT = re.compile(r"""^(\.|[\w:.-]+)\s*=\s*(['"])(.*)\2$""", re.S)


def _split_path(path: str) -> list[_Step]:
    """Découpe un chemin en étapes, sans couper à l'intérieur des crochets ni des guillemets."""
    path = path.strip()
    if path.startswith("./"):
        path = path[2:]
    steps, buf, depth, quote = [], "", 0, None
    descendant = False
    i = 0
    if path.startswith("//"):
        descendant, i = True, 2
    elif path.startswith("/"):
        i = 1
    while i < len(path):
        ch = path[i]
        if quote:
            buf += ch
            if ch == quote:
                quote = None
        elif ch in "'\"" and depth:
            quote = ch
            buf += ch
        elif ch == "[":
            depth += 1
            buf += ch
        elif ch == "]":
            depth -= 1
            buf += ch
        elif ch == "/" and depth == 0:
            steps.append(_parse_step(buf, descendant))
            buf = ""
            descendant = path[i + 1:i + 2] == "/"
            if descendant:
                i += 1
        else:
            buf += ch
        i += 1
    if buf or not steps:
        steps.append(_parse_step(buf or ".", descendant))
    return steps


def _parse_step(text: str, descendant: bool) -> _Step:
    m = re.match(r"^\s*(\*|\.|[\w:.-]+)", text)
    if not m:
        raise PatchError(f"étape de chemin invalide : {text!r}")
    tag, rest = m.group(1), text[m.end():].strip()
    preds = []
    while rest:
        if not rest.startswith("["):
            raise PatchError(f"prédicat invalide dans {text!r}")
        depth, quote, end = 0, None, None
        for j, ch in enumerate(rest):
            if quote:
                if ch == quote:
                    quote = None
            elif ch in "'\"":
                quote = ch
            elif ch == "[":
                depth += 1
            elif ch == "]":
                depth -= 1
                if depth == 0:
                    end = j
                    break
        if end is None:
            raise PatchError(f"crochet non fermé dans {text!r}")
        preds.append(rest[1:end].strip())
        rest = rest[end + 1:].strip()
    return _Step(descendant, tag, preds)


def _fold(s) -> str:
    return (s or "").strip().casefold()


def _match_pred(el: ET.Element, pred: str) -> bool:
    m = _PRED_ATTR.match(pred)
    if m:
        name, _, value = m.groups()
        # Attribut insensible à la casse (le jeu écrit Name/name selon les fichiers)
        actual = next((v for k, v in el.attrib.items() if k.casefold() == name.casefold()), None)
        if actual is None:
            return False
        return value is None or _fold(actual) == _fold(value)
    m = _PRED_TEXT.match(pred)
    if m:
        who, _, value = m.groups()
        if who == ".":
            return _fold(el.text) == _fold(value)
        return any(_fold(c.text) == _fold(value) for c in el if isinstance(c.tag, str) and c.tag == who)
    raise PatchError(f"prédicat non pris en charge : [{pred}]")


def _children(el):
    return [c for c in el if isinstance(c.tag, str)]  # ignore les commentaires


def _descendants(el):
    for c in _children(el):
        yield el, c
        yield from _descendants(c)


def select(root: ET.Element, path: str) -> list[tuple[ET.Element | None, ET.Element]]:
    """Renvoie les couples (parent, élément) désignés par `path` (relatif à `root`)."""
    current = [(None, root)]
    for step in _split_path(path):
        nxt = []
        for parent, ctx in current:
            if step.tag == "." and not step.descendant:
                cands = [(parent, ctx)]
            else:
                pool = list(_descendants(ctx)) if step.descendant else [(ctx, c) for c in _children(ctx)]
                cands = [(p, c) for p, c in pool if step.tag in ("*", ".") or c.tag == step.tag]
            for pred in step.preds:
                if pred.isdigit():
                    k = int(pred) - 1
                    cands = [cands[k]] if 0 <= k < len(cands) else []
                elif pred == "last()":
                    cands = cands[-1:]
                else:
                    cands = [(p, c) for p, c in cands if _match_pred(c, pred)]
            nxt.extend(cands)
        # dédoublonnage en gardant l'ordre (// peut atteindre deux fois le même nœud)
        seen, current = set(), []
        for pc in nxt:
            if id(pc[1]) not in seen:
                seen.add(id(pc[1]))
                current.append(pc)
    return current


# --- Opérations -----------------------------------------------------------------------------
def _truthy(v) -> bool:
    return str(v).strip().casefold() in ("1", "true", "vrai", "oui", "yes", "on")


def _targets(root, op, attr):
    path = op.get(attr)
    if not path:
        raise PatchError(f"<{op.tag}> sans attribut {attr}")
    found = select(root, path)
    if not found and not _truthy(op.get("optional", "false")):
        raise PatchError(f"<{op.tag} {attr}=\"{path}\"> : aucune cible trouvée")
    if len(found) > 1 and not _truthy(op.get("all", "false")):
        raise PatchError(f"<{op.tag} {attr}=\"{path}\"> : {len(found)} cibles (ajouter all=\"true\" si voulu)")
    return found


def _payload(op):
    items = [copy.deepcopy(c) for c in op if isinstance(c.tag, str)]
    for it in items:
        it.tail = None
    return items


def condition_ok(el: ET.Element, settings: dict) -> bool:
    cond = el.get("si")
    if not cond:
        return True
    neg = cond.startswith("!")
    key = cond.lstrip("!")
    if key not in settings:
        raise PatchError(f"si=\"{cond}\" : réglage inconnu")
    v = settings[key]
    # booléen : sa valeur ; nombre : différent de 0 ; texte (couleur…) : non vide et pas « faux »
    ok = v if isinstance(v, bool) else (v != 0 if isinstance(v, (int, float)) else
                                        bool(str(v).strip()) and str(v).strip().casefold() not in
                                        ("0", "false", "faux", "non", "no", "off"))
    return bool(ok) != neg


def _meme_valeur(old, new: str) -> bool:
    """Même texte, ou même nombre (« 0 » et « 0.0 ») : un Set neutre ne touche rien."""
    old = (old or "").strip()
    if old == new:
        return True
    try:
        return float(old) == float(new)
    except ValueError:
        return False


def apply_operation(root: ET.Element, op: ET.Element) -> int:
    """Applique une opération ; renvoie le nombre d'éléments touchés."""
    kind = op.tag
    if kind == "Add":
        items = _payload(op)
        if not items:
            raise PatchError("<Add> sans contenu")
        pos = op.get("position", "last")
        targets = _targets(root, op, "parent")
        for _, parent in targets:
            kids = list(parent)
            if pos == "first":
                index = 0
            elif pos == "last":
                index = len(kids)
            else:
                try:
                    index = int(pos)
                except ValueError as e:
                    raise PatchError(f"<Add position=\"{pos}\"> invalide") from e
            for k, it in enumerate(items):
                parent.insert(index + k, copy.deepcopy(it))
        return len(targets)
    if kind == "Set":
        targets = _targets(root, op, "path")
        value = (op.text or "").strip()
        attr = op.get("attribute")
        changed = 0  # seuls les éléments dont la valeur change réellement comptent
        for _, el in targets:
            if attr:
                # réutilise la casse existante de l'attribut s'il est déjà présent
                key = next((k for k in el.attrib if k.casefold() == attr.casefold()), attr)
                if not _meme_valeur(el.get(key), value):
                    changed += 1
                    el.set(key, value)
            else:
                if not _meme_valeur(el.text, value):
                    changed += 1
                    el.text = value
        return changed
    if kind == "Remove":
        targets = _targets(root, op, "path")
        for parent, el in targets:
            if parent is None:
                raise PatchError("impossible de supprimer l'élément racine")
            parent.remove(el)
        return len(targets)
    if kind == "Replace":
        items = _payload(op)
        if len(items) != 1:
            raise PatchError("<Replace> doit contenir exactement un élément")
        targets = _targets(root, op, "path")
        for parent, el in targets:
            if parent is None:
                raise PatchError("impossible de remplacer l'élément racine")
            i = list(parent).index(el)
            new = copy.deepcopy(items[0])
            new.tail = el.tail
            parent.remove(el)
            parent.insert(i, new)
        return len(targets)
    if kind == "Scale":
        # Multiplie une valeur numérique (texte, ou attribut avec attribute=) par factor ;
        # un entier reste entier (arrondi). factor = 1 : rien ne change (0 élément touché).
        try:
            factor = float(op.get("factor", ""))
        except ValueError as e:
            raise PatchError(f"<Scale factor=\"{op.get('factor')}\"> invalide") from e
        targets = _targets(root, op, "path")
        if factor == 1:
            return 0
        attr = op.get("attribute")
        for _, el in targets:
            key = next((k for k in el.attrib if k.casefold() == attr.casefold()), attr) if attr else None
            raw = (el.get(key) if key else el.text) or ""
            try:
                val = float(raw)
            except ValueError as e:
                raise PatchError(f"<Scale> : « {raw.strip()} » n'est pas un nombre") from e
            # decimal="true" : valeur décimale même si l'origine est entière (courbes, multiplicateurs)
            is_int = re.fullmatch(r"\s*-?\d+\s*", raw) is not None and not _truthy(op.get("decimal", "false"))
            new = val * factor
            txt = str(max(1, round(new)) if val >= 1 else round(new)) if is_int else repr(round(new, 6))
            if key:
                el.set(key, txt)
            else:
                el.text = txt
        return len(targets)
    if kind == "Copy":
        # Duplique l'élément ciblé juste après lui ; set-<attr>="v" modifie les attributs de la copie
        targets = _targets(root, op, "path")
        for parent, el in targets:
            if parent is None:
                raise PatchError("impossible de copier l'élément racine")
            new = copy.deepcopy(el)
            for k, v in op.attrib.items():
                if k.startswith("set-"):
                    attr = k[4:]
                    key = next((a for a in new.attrib if a.casefold() == attr.casefold()), attr)
                    new.set(key, v)
            parent.insert(list(parent).index(el) + 1, new)
        return len(targets)
    raise PatchError(f"opération inconnue <{kind}>")


def apply_filter(value, filt: str | None, key: str = "?") -> str:
    """Filtres de réglage : {{x|inverse}} = 1/x (vitesse -> durée), {{x|rgb}} = "#RRGGBB" -> "R G B",
    {{x|sombre}} = même couleur à moitié (cadavres)."""
    if not filt:
        return str(value)
    try:
        if filt == "inverse":
            return repr(round(1 / float(value), 6))
        if filt in ("rgb", "sombre"):
            v = str(value).strip().lstrip("#")
            if not v:  # couleur vide = « ne rien changer » : l'opération doit porter si="reglage"
                return ""
            rgb = [int(v[i:i + 2], 16) for i in (0, 2, 4)]
            return " ".join(str(c // 2 if filt == "sombre" else c) for c in rgb)
    except (ValueError, ZeroDivisionError, IndexError) as e:
        raise PatchError(f"{{{{{key}|{filt}}}}} : valeur « {value} » invalide") from e
    raise PatchError(f"{{{{{key}|{filt}}}}} : filtre inconnu (inverse, rgb, sombre)")


class Cible(str):
    """Fichier visé par un <Patch> ; `source` : fichier du jeu dont il part s'il n'existe pas encore."""
    source: str | None = None


def parse_patch_file(text: str, settings: dict | None = None) -> list[tuple[str, list[ET.Element]]]:
    """Lit un fichier de patch ; renvoie [(fichier cible, [opérations])], réglages appliqués.

    Les `{{reglage}}` du texte sont remplacés par la valeur du réglage avant la lecture.
    """
    settings = settings or {}

    def sub(m):
        key, filt = m.group(1), m.group(2)
        if key not in settings:
            raise PatchError(f"{{{{{key}}}}} : réglage inconnu")
        return apply_filter(settings[key], filt, key)

    text = re.sub(r"\{\{\s*([\w.-]+)\s*(?:\|\s*(\w+)\s*)?\}\}", sub, text)
    root = ET.fromstring(text)
    patches = [root] if root.tag == "Patch" else [p for p in root if p.tag == "Patch"]
    if root.tag not in ("Patch", "Patches"):
        raise PatchError(f"racine <{root.tag}> inattendue (attendu <Patches> ou <Patch>)")
    out = []
    for p in patches:
        target = p.get("target")
        if not target:
            raise PatchError("<Patch> sans attribut target")
        if not condition_ok(p, settings):
            continue
        ops = [op for op in p if isinstance(op.tag, str) and condition_ok(op, settings)]
        cible = Cible(target.replace("\\", "/"))
        cible.source = (p.get("source") or "").replace("\\", "/") or None
        out.append((cible, ops))
    return out


# --- Lecture / écriture des fichiers XML du jeu --------------------------------------------
def load_xml(data: bytes) -> ET.ElementTree:
    parser = ET.XMLParser(target=ET.TreeBuilder(insert_comments=True))
    return ET.ElementTree(ET.fromstring(data, parser=parser))


def dump_xml(tree: ET.ElementTree) -> bytes:
    root = tree.getroot()
    ET.indent(root, space="  ")
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)
