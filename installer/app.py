"""Installeur graphique du mod (PLAN M-05, M-06, M-07). Empaqueté en un seul .exe par tools/package.py.

Le joueur choisit une expérience (Classique+, Étendue, Remaniée), ajuste les modules s'il le veut,
et clique sur Installer. Désinstaller rend le jeu exactement comme avant.
"""
from __future__ import annotations

import json
import os
import queue
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

if getattr(sys, "frozen", False):
    ROOT = Path(sys._MEIPASS)  # contenu embarqué : modules/, editions/, VERSION
else:
    ROOT = Path(__file__).resolve().parent.parent
    sys.path.insert(0, str(ROOT / "tools"))

from hwtools import install as inst  # noqa: E402
from hwtools.modules import load_all  # noqa: E402

TITLE = "HALO WARS — Community Overhaul & Restoration Project"
EDITION_ORDER = ["classique-plus", "etendue", "remaniee"]


def version() -> str:
    f = ROOT / "VERSION"
    return f.read_text("utf-8").strip() if f.is_file() else "dev"


def load_editions() -> list[dict]:
    eds = {p.stem: json.loads(p.read_text("utf-8")) for p in (ROOT / "editions").glob("*.json")}
    return [eds[k] for k in EDITION_ORDER if k in eds] + [v for k, v in eds.items() if k not in EDITION_ORDER]


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"{TITLE} — v{version()}")
        self.minsize(640, 560)
        self.editions = load_editions()
        self.modules = load_all(ROOT / "modules")
        self.msgs: queue.Queue = queue.Queue()
        self.busy = False

        pad = {"padx": 10, "pady": 4}
        ttk.Label(self, text=TITLE, font=("Segoe UI", 13, "bold")).pack(anchor="w", **pad)
        self.status_lbl = ttk.Label(self, text="", font=("Segoe UI", 10))
        self.status_lbl.pack(anchor="w", **pad)

        # Dossier du jeu
        fr = ttk.LabelFrame(self, text="Halo Wars: Definitive Edition")
        fr.pack(fill="x", **pad)
        self.game = tk.StringVar(value=str(inst.find_game() or ""))
        ttk.Entry(fr, textvariable=self.game).pack(side="left", fill="x", expand=True, padx=6, pady=6)
        ttk.Button(fr, text="Parcourir…", command=self.browse).pack(side="right", padx=6)

        # Expérience
        fe = ttk.LabelFrame(self, text="Expérience")
        fe.pack(fill="x", **pad)
        self.edition = tk.StringVar(value=self.editions[1]["id"] if len(self.editions) > 1 else self.editions[0]["id"])
        for ed in self.editions:
            ttk.Radiobutton(fe, text=f"{ed['nom']} — {ed.get('description', '')}", value=ed["id"],
                            variable=self.edition, command=self.edition_changed).pack(anchor="w", padx=6, pady=1)

        # Modules
        fm = ttk.LabelFrame(self, text="Modules (cochés selon l'expérience, modifiables)")
        fm.pack(fill="x", **pad)
        self.mod_vars: dict[str, tk.BooleanVar] = {}
        for mid, m in sorted(self.modules.items()):
            v = tk.BooleanVar()
            self.mod_vars[mid] = v
            ttk.Checkbutton(fm, text=m.nom if hasattr(m, "nom") else mid, variable=v).pack(anchor="w", padx=6)
        if not self.modules:
            ttk.Label(fm, text="(aucun module pour l'instant)").pack(anchor="w", padx=6)

        # Actions
        fa = ttk.Frame(self)
        fa.pack(fill="x", **pad)
        self.btn_install = ttk.Button(fa, text="Installer / mettre à jour", command=self.do_install)
        self.btn_install.pack(side="left")
        self.btn_uninstall = ttk.Button(fa, text="Désinstaller", command=self.do_uninstall)
        self.btn_uninstall.pack(side="left", padx=8)
        self.btn_export = ttk.Button(fa, text="Exporter (installation manuelle)…", command=self.do_export)
        self.btn_export.pack(side="left")
        ttk.Button(fa, text="Quitter", command=self.destroy).pack(side="right")

        self.log = tk.Text(self, height=10, state="disabled", wrap="word", font=("Consolas", 9))
        self.log.pack(fill="both", expand=True, **pad)

        self.edition_changed()
        self.refresh()
        self.after(100, self.pump)

    # --- interface ---
    def edition_changed(self):
        ed = next(e for e in self.editions if e["id"] == self.edition.get())
        for mid, v in self.mod_vars.items():
            v.set(mid in ed.get("modules", []))

    def browse(self):
        d = filedialog.askdirectory(title="Dossier d'installation de Halo Wars: Definitive Edition")
        if d:
            self.game.set(d)

    def refresh(self):
        st = inst.status()
        if st.installed:
            s = st.state
            txt = f"Installé : {', '.join(s.get('selection', []))} — v{s.get('version')} ({s.get('date')})"
            if not st.active:
                txt += "  ⚠ ModManifest pointe ailleurs : le mod n'est pas actif"
        else:
            txt = "Non installé"
        self.status_lbl.config(text=txt)

    def write(self, msg: str):
        self.log.config(state="normal")
        self.log.insert("end", msg + "\n")
        self.log.see("end")
        self.log.config(state="disabled")

    def pump(self):
        while not self.msgs.empty():
            kind, payload = self.msgs.get()
            if kind == "log":
                self.write(payload)
            elif kind == "done":
                self.busy = False
                for b in (self.btn_install, self.btn_uninstall, self.btn_export):
                    b.state(["!disabled"])
                self.refresh()
                if payload:
                    messagebox.showerror("Erreur", payload)
        self.after(100, self.pump)

    def run(self, fn):
        if self.busy:
            return
        self.busy = True
        for b in (self.btn_install, self.btn_uninstall, self.btn_export):
            b.state(["disabled"])

        def work():
            err = None
            try:
                fn(lambda m: self.msgs.put(("log", str(m))))
            except Exception as e:  # affiché au joueur
                err = str(e)
                self.msgs.put(("log", f"ERREUR : {e}"))
            self.msgs.put(("done", err))
        threading.Thread(target=work, daemon=True).start()

    # --- actions ---
    def do_install(self):
        target = self.target()
        if target:
            game, selection = target
            self.run(lambda log: inst.install(selection, game, ROOT, version(), log=log))

    def target(self):
        """Dossier du jeu et sélection (édition, ou liste exacte des modules si les cases ont été modifiées)."""
        game = Path(self.game.get())
        if not inst.is_game_dir(game):
            messagebox.showerror("Jeu introuvable", "Choisis le dossier d'installation de Halo Wars: Definitive Edition "
                                 "(celui qui contient xgameFinal.exe).")
            return None
        ed = next(e for e in self.editions if e["id"] == self.edition.get())
        chosen = [m for m, v in self.mod_vars.items() if v.get()]
        return game, [ed["id"]] if sorted(chosen) == sorted(ed.get("modules", [])) else chosen

    def do_export(self):
        target = self.target()
        if not target:
            return
        d = filedialog.askdirectory(title="Dossier où créer le mod (vide, ou export précédent)")
        if not d:
            return
        game, selection = target
        dest = Path(d)
        if dest.exists() and any(dest.iterdir()) and not (dest / inst.EXPORT_MARK).is_file():
            dest = dest / "HaloWars-CORP"  # dossier non vide : on crée un sous-dossier dédié

        def work(log):
            out = inst.export(selection, game, ROOT, version(), dest, log=log)
            self.clipboard_clear()
            self.clipboard_append(str(out))
            log("Chemin copié dans le presse-papiers : colle-le dans ModManifest.txt (voir LISEZ-MOI.txt du dossier).")
        self.run(work)

    def do_uninstall(self):
        if messagebox.askyesno("Désinstaller", "Retirer le mod et remettre le jeu dans son état d'origine ?"):
            self.run(lambda log: inst.uninstall(log=log))


def cli(args: list[str]) -> int:
    """Mode sans fenêtre (tests automatiques, joueurs avancés) :
    <exe> --installer [édition|modules...] | --exporter <dossier> [édition|modules...]
          | --desinstaller | --etat   [--journal fichier.txt]"""
    out = sys.stdout
    try:
        if "--journal" in args:
            i = args.index("--journal")
            journal = Path(args[i + 1])
            args = args[:i] + args[i + 2:]
            journal.parent.mkdir(parents=True, exist_ok=True)
            out = open(journal, "w", encoding="utf-8")
    except (OSError, IndexError):
        out = None
    log = lambda m: out and print(m, file=out, flush=True)  # noqa: E731
    if not args:
        args = ["--etat"]
    try:
        if args[0] == "--installer":
            game = inst.find_game()
            if not game:
                raise inst.InstallError("jeu introuvable")
            inst.install(args[1:] or ["etendue"], game, ROOT, version(), log=log)
        elif args[0] == "--exporter":
            game = inst.find_game()
            if not game or len(args) < 2:
                raise inst.InstallError("usage : --exporter <dossier> [édition|modules...] (jeu Steam requis)")
            inst.export(args[2:] or ["etendue"], game, ROOT, version(), Path(args[1]), log=log)
        elif args[0] == "--desinstaller":
            inst.uninstall(log=log)
        else:
            st = inst.status()
            log(f"installé={st.installed} actif={st.active} manifest={st.manifest!r} version={version()}")
        return 0
    except Exception as e:
        log(f"ERREUR : {e}")
        return 1


def main():
    if len(sys.argv) > 1:
        raise SystemExit(cli(sys.argv[1:]))
    if os.name != "nt":
        print("Installeur prévu pour Windows.")
    App().mainloop()


if __name__ == "__main__":
    main()
