"""Installation en ligne de commande (développement). Le joueur utilise l'installeur graphique.

Usage :
  python tools/install.py install [édition | modules...] [--game <dossier>] [--set module.reglage=valeur]
  python tools/install.py export <dossier> [édition | modules...]   (installation manuelle)
  python tools/install.py uninstall
  python tools/install.py status
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from hwtools import install as inst  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    ap = argparse.ArgumentParser(description="Installe ou désinstalle le mod.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    pi = sub.add_parser("install")
    pi.add_argument("selection", nargs="*", default=["remaniee"])
    pi.add_argument("--game", type=Path)
    pi.add_argument("--set", dest="sets", action="append", default=[])
    pi.add_argument("--sans-natif", action="store_true", help="ne pas installer version.dll (couleurs choisies dans le salon)")
    pe = sub.add_parser("export", help="installation manuelle : compile le mod dans un dossier")
    pe.add_argument("dossier", type=Path)
    pe.add_argument("selection", nargs="*", default=["remaniee"])
    pe.add_argument("--game", type=Path)
    pe.add_argument("--set", dest="sets", action="append", default=[])
    sub.add_parser("uninstall")
    sub.add_parser("status")
    a = ap.parse_args()
    try:
        if a.cmd in ("install", "export"):
            from build import parse_overrides
            game = a.game or inst.find_game()
            if not game:
                print("Jeu introuvable : précise --game <dossier>", file=sys.stderr)
                return 1
            ver = (ROOT / "VERSION").read_text("utf-8").strip()
            if a.cmd == "install":
                inst.install(a.selection, game, ROOT, ver, parse_overrides(a.sets), natif=not a.sans_natif)
            else:
                inst.export(a.selection, game, ROOT, ver, a.dossier, parse_overrides(a.sets))
        elif a.cmd == "uninstall":
            inst.uninstall()
        else:
            st = inst.status()
            print("Installé" if st.installed else "Non installé", "| actif" if st.active else "| inactif")
            if st.installed:
                print(f"  {st.state['selection']} v{st.state['version']} ({st.state['date']}), jeu : {st.state['jeu']}")
            print(f"  ModManifest : {st.manifest!r}")
    except Exception as e:
        print(f"ERREUR : {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
