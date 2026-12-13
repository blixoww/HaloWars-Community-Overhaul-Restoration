"""Troupes ajoutables à l'escarmouche + coûts équilibrés proposés (PLAN R-02 / G-06).

Usage : python tools/roster.py <_vanilla> <sortie.md>

Modèle d'équilibrage (calibré sur les escouades d'escarmouche d'origine) :
  valeur V = sqrt(PV effectifs x DPS) de l'escouade (loi de Lanchester : la force d'une armée
  croît comme PV x dégâts) ; coût = k x V^b, ajusté par régression log-log par faction.
  Population et temps de production : repris de l'unité d'origine la plus proche en valeur.
Les DPS viennent des .tactics (meilleure arme hors « InCover »), sans les multiplicateurs par type
d'armure : les coûts proposés sont un point de départ, à valider en jeu.
"""
from __future__ import annotations

import math
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

EXCLUDE = re.compile(r"(^sys_|^env_|^game_|^rsrc_|^fx_|^cpgn_scn|turret|bldg|proj|trigger|dummy|marker|_base_|shield_|"
                     r"bubbleshield|egg_|tentacle|sporecloud|spawn|reactor|_crate)", re.I)
FACTION = [("unsc_", "UNSC"), ("cov_", "Covenant"), ("cpgn_", "Campagne"), ("creep_", "Neutres"),
           ("for_", "Forerunners"), ("fld_", "Flood")]


def faction(n: str) -> str:
    return next((f for p, f in FACTION if n.startswith(p)), "?")


def main() -> int:
    root, out = Path(sys.argv[1]), Path(sys.argv[2])
    data = root / "data"
    strings = {s.get("_locID"): (s.text or "").strip() for s in ET.parse(data / "stringtable-fr.xml").getroot().iter("String")}
    O = {o.get("name").lower(): o for o in ET.parse(data / "objects.xml").getroot().iter("Object") if o.get("name")}
    S = {s.get("name").lower(): s for s in ET.parse(data / "squads.xml").getroot().iter("Squad")}

    # Inventaire existant : escouades accessibles (même calcul que inventory.py)
    import inventory  # noqa: E402
    reach = inventory.reachable(root)

    def num(el, tag, default=0.0):
        try:
            return float(el.findtext(tag) or default)
        except ValueError:
            return default

    dps_cache = {}

    def unit_dps(obj_name: str) -> float:
        if obj_name in dps_cache:
            return dps_cache[obj_name]
        o = O.get(obj_name)
        total = 0.0
        if o is not None and o.findtext("Tactics"):
            p = data / "tactics" / o.findtext("Tactics")
            if p.exists():
                t = ET.parse(p).getroot()
                weapons = {w.findtext("Name"): num(w, "DamagePerSecond") for w in t.iter("Weapon")}
                actions = {a.findtext("Name"): a for a in t.iter("Action")}
                tactic = t.find("Tactic")
                main, generic, secondary = [], [], set()
                if tactic is not None:
                    # Attaque normale : règle contre l'ennemi, sans capacité déclenchée ni mode d'escouade
                    for r in tactic.iter("TargetRule"):
                        if (r.findtext("Relation") != "Enemy" or r.find("Ability") is not None
                                or (r.findtext("SquadMode") or "Normal") != "Normal"):
                            continue
                        for an in r.iter("Action"):
                            a = actions.get(an.text)
                            if a is None or a.findtext("Weapon") not in weapons:
                                continue
                            dps = weapons[a.findtext("Weapon")]
                            if a.findtext("ActionType") == "SecondaryTurretAttack":
                                secondary.add(an.text)
                            else:
                                (generic if r.find("TargetType") is None else main).append(dps)
                    for pa in tactic.iter("PersistentAction"):
                        a = actions.get(pa.text)
                        if a is not None and a.findtext("ActionType") == "SecondaryTurretAttack":
                            secondary.add(pa.text)
                # Arme principale : celle des règles génériques si elles existent (pas les cas particuliers)
                total = max(generic or main or [0.0])
                total += sum(weapons[actions[s].findtext("Weapon")] for s in secondary)
        dps_cache[obj_name] = total
        return total

    def squad_stats(units):
        """units : liste (objet, nombre)."""
        hp = dps = pop = 0.0
        for n, c in units:
            o = O.get(n)
            if o is None:
                continue
            hp += c * (num(o, "Hitpoints") + num(o, "Shieldpoints"))
            dps += c * unit_dps(n)
            pe = o.find("Pop")
            pop += c * (float(pe.text) if pe is not None and pe.text else 0)
        return hp, dps, pop, math.sqrt(hp * dps) if hp and dps else 0.0

    def squad_units(s):
        return [((u.text or "").strip().lower(), int(u.get("count", "1"))) for u in s.iter("Unit")]

    def cost(s, res="Supplies"):
        return sum(float(c.text) for c in s.iter("Cost") if c.get("resourcetype") == res)

    def kind(units):
        o = O.get(units[0][0]) if units else None
        mv = (o.findtext("MovementType") if o is not None else "") or ""
        types = {(t.text or "").lower() for t in o.iter("ObjectType")} if o is not None else set()
        if mv == "Air" or "flying" in types:
            return "air"
        return "inf" if "infantry" in types or "_infantry" in types else "veh"

    # Qui produit quoi en escarmouche (bâtiment + emplacement)
    producer = {}
    for bn, b in O.items():
        if bn in reach:
            for c in b.iter("Command"):
                if c.get("Type") == "TrainSquad" and c.text:
                    producer.setdefault(c.text.strip().lower(), (bn, c.get("Position")))

    # Référence : escouades d'escarmouche payantes
    ref = []
    for n, s in S.items():
        if n in reach and n in producer and cost(s) > 0:
            u = squad_units(s)
            hp, dps, pop, v = squad_stats(u)
            if v > 0:
                ref.append(dict(name=n, fac=faction(n), kind=kind(u), hp=hp, dps=dps, pop=pop, v=v,
                                sup=cost(s), bp=num(s, "BuildPoints"), bld=producer[n][0], label=strings.get(s.findtext("DisplayNameID") or "", "")))

    # Régression log-log par faction (repli : toutes factions)
    def fit(rows):
        xs = [math.log(r["v"]) for r in rows]
        ys = [math.log(r["sup"]) for r in rows]
        n = len(xs)
        mx, my = sum(xs) / n, sum(ys) / n
        sxx = sum((x - mx) ** 2 for x in xs)
        b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx if sxx else 1.0
        a = my - b * mx
        ss_tot = sum((y - my) ** 2 for y in ys)
        ss_res = sum((y - (a + b * x)) ** 2 for x, y in zip(xs, ys))
        return a, b, 1 - ss_res / ss_tot if ss_tot else 0.0

    fits = {"*": fit(ref)}
    for f in ("UNSC", "Covenant"):
        rows = [r for r in ref if r["fac"] == f]
        if len(rows) >= 4:
            fits[f] = fit(rows)

    def propose(v, fac):
        a, b, _ = fits.get(fac, fits["*"])
        return max(25, round(math.exp(a + b * math.log(v)) / 25) * 25)

    def nearest(v, k, fac):
        pool = [r for r in ref if r["kind"] == k and (fac not in ("UNSC", "Covenant") or r["fac"] == fac)] or ref
        return min(pool, key=lambda r: abs(math.log(r["v"]) - math.log(v)))

    # Candidats : escouades hors escarmouche + unités sans escouade
    cands = []
    in_squads = set()
    for s in S.values():
        in_squads |= {u for u, _ in squad_units(s)}
    for n, s in S.items():
        if n in reach or EXCLUDE.search(n):
            continue
        u = squad_units(s)
        if not u or any(EXCLUDE.search(x) for x, _ in u):
            continue
        cands.append((n, u, strings.get(s.findtext("DisplayNameID") or "", ""), "escouade existante"))
    for n, o in O.items():
        if (o.findtext("ObjectClass") in ("Unit", "Squad") and n not in in_squads and n not in reach
                and not EXCLUDE.search(n) and o.findtext("Visual") and num(o, "Hitpoints") > 0
                and faction(n) in ("UNSC", "Covenant", "Campagne")):
            cands.append((n, [(n, 1)], strings.get(o.findtext("DisplayNameID") or "", ""), "escouade à créer"))

    rows = []
    for n, u, label, origin in cands:
        hp, dps, pop, v = squad_stats(u)
        if v <= 0:
            continue
        fac = faction(n)
        k = kind(u)
        near = nearest(v, k, fac)
        vis = O.get(u[0][0])
        has_model = vis is not None and vis.findtext("Visual") and (root / "art" / vis.findtext("Visual")).exists()
        rows.append(dict(name=n, label=label, origin=origin, fac=fac, kind=k, hp=hp, dps=dps, v=v,
                         cost=propose(v, fac if fac in fits else "*"), pop=pop or near["pop"], bp=near["bp"],
                         near=near, model=has_model,
                         units=", ".join(f"{c}× {x}" for x, c in u)))

    rows.sort(key=lambda r: (r["fac"], r["kind"], r["v"]))
    L = ["# Troupes ajoutables à l'escarmouche (généré par `tools/roster.py`)", "",
         "Modèle : valeur V = √(PV effectifs × DPS) ; coût = k·V^b, ajusté sur les escouades d'escarmouche d'origine.",
         "Les coûts sont arrondis à 25. La population et le temps de production viennent de l'unité d'origine la plus proche.",
         "**Ce sont des valeurs de départ, à valider en jeu.** Les multiplicateurs par type d'armure ne sont pas encore pris en compte.", ""]
    for f, (a, b, r2) in fits.items():
        L.append(f"- Ajustement {'toutes factions' if f == '*' else f} : coût ≈ {math.exp(a):.2f} × V^{b:.2f} (R² = {r2:.2f}, {len([r for r in ref if f == '*' or r['fac'] == f])} escouades)")
    L += ["", "## Référence : escouades d'escarmouche d'origine", "",
          "| Escouade | Nom | Type | PV | DPS | V | Coût réel | Coût du modèle | Bâtiment |", "|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(ref, key=lambda r: (r["fac"], r["kind"], r["v"])):
        L.append(f"| `{r['name']}` | {r['label']} | {r['kind']} | {r['hp']:.0f} | {r['dps']:.0f} | {r['v']:.0f} | {r['sup']:.0f} | {propose(r['v'], r['fac'])} | `{r['bld']}` |")
    cur = None
    for r in rows:
        if r["fac"] != cur:
            cur = r["fac"]
            L += ["", f"## Candidats — {cur}", "",
                  "| Escouade | Nom | Type | Composition | PV | DPS | V | **Coût proposé** | Pop | Temps | Comparable | Modèle 3D | Origine |",
                  "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        L.append(f"| `{r['name']}` | {r['label']} | {r['kind']} | {r['units']} | {r['hp']:.0f} | {r['dps']:.0f} | {r['v']:.0f} | **{r['cost']}** | "
                 f"{r['pop']:g} | {r['bp']:g} | {r['near']['label'] or r['near']['name']} ({r['near']['sup']:.0f}) | {'oui' if r['model'] else '**non**'} | {r['origin']} |")
    out.write_text("\n".join(L) + "\n", "utf-8")
    print(f"{len(ref)} escouades de référence, {len(rows)} candidats -> {out}")
    for f, (a, b, r2) in fits.items():
        print(f"  ajustement {f}: k={math.exp(a):.2f} b={b:.2f} R2={r2:.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
