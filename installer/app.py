"""Installeur graphique du mod (PLAN M-05, M-06, M-07). Empaqueté en un seul .exe par tools/package.py.

Une seule expérience (la Remaniée) ; le joueur ajuste les modules s'il le veut,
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
from tkinter import colorchooser, filedialog, messagebox, ttk

if getattr(sys, "frozen", False):
    ROOT = Path(sys._MEIPASS)  # contenu embarqué : modules/, editions/, VERSION
else:
    ROOT = Path(__file__).resolve().parent.parent
    sys.path.insert(0, str(ROOT / "tools"))

from hwtools import install as inst  # noqa: E402
from hwtools import modules as mods  # noqa: E402
from hwtools.modules import ModuleError, load_all  # noqa: E402

TITLE = "HALO WARS — Community Overhaul & Restoration Project"
EDITION_ORDER = ["remaniee"]
# Configurations personnalisées (§4.1) : conservées même après désinstallation du mod
CONFIG_DIR = Path(os.environ.get("APPDATA", Path.home())) / "HaloWars-CORP" / "configurations"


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
        self.overrides: dict[str, dict[str, str]] = {}  # module -> {réglage: valeur} (différents du défaut)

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
        self.edition = tk.StringVar(value=self.editions[0]["id"])
        if len(self.editions) == 1:  # une seule édition : sa description, sans bouton de choix
            ttk.Label(fe, text=f"{self.editions[0]['nom']} — {self.editions[0].get('description', '')}",
                      wraplength=640).pack(anchor="w", padx=6, pady=1)
        for ed in self.editions if len(self.editions) > 1 else ():
            ttk.Radiobutton(fe, text=f"{ed['nom']} — {ed.get('description', '')}", value=ed["id"],
                            variable=self.edition, command=self.edition_changed).pack(anchor="w", padx=6, pady=1)

        # Modules
        fm = ttk.LabelFrame(self, text="Modules (cochés selon l'expérience, modifiables)")
        fm.pack(fill="x", **pad)
        self.mod_vars: dict[str, tk.BooleanVar] = {}
        for mid, m in sorted(self.modules.items(), key=lambda kv: (kv[1].ordre, kv[0])):
            v = tk.BooleanVar()
            self.mod_vars[mid] = v
            row = ttk.Frame(fm)
            row.pack(fill="x", padx=6)
            ttk.Checkbutton(row, text=m.nom, variable=v).pack(side="left")
            if m.reglages:
                ttk.Button(row, text="Réglages…", command=lambda m=m: SettingsDialog(self, m)).pack(side="right")
        if not self.modules:
            ttk.Label(fm, text="(aucun module pour l'instant)").pack(anchor="w", padx=6)

        self.natif = tk.BooleanVar(value=inst.native_dll(ROOT) is not None)
        cb = ttk.Checkbutton(fm, variable=self.natif,
                             text="Fonctions en jeu : couleur des armées dans le salon — ajoute version.dll au dossier du jeu")
        cb.pack(anchor="w", padx=6, pady=(6, 2))
        if inst.native_dll(ROOT) is None:
            cb.state(["disabled"])

        from hwtools import musique
        mcc = musique.dossier()
        compatible = mcc and any((mcc / jeu / "fmod/pc/sfx.fsb").is_file() for jeu in ("halo3odst", "haloreach"))
        self.audio = tk.BooleanVar(value=bool(compatible) or inst.AUDIO.is_file())
        ttk.Checkbutton(fm, variable=self.audio,
                        text="Musique MCC en jeu • remplace Sounds.pck avec sauvegarde (2,3 Go) • installation automatique").pack(
                            anchor="w", padx=6, pady=(0, 3))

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
        fc = ttk.Frame(self)
        fc.pack(fill="x", **pad)
        ttk.Label(fc, text="Configuration :").pack(side="left")
        ttk.Button(fc, text="Enregistrer…", command=self.save_config).pack(side="left", padx=4)
        ttk.Button(fc, text="Charger…", command=self.load_config).pack(side="left")

        self.lecteur = None
        ttk.Button(fc, text="Lecteur externe / dossier MCC…", command=self.musique).pack(side="right")
        self.log = tk.Text(self, height=6, state="disabled", wrap="word", font=("Consolas", 9))
        self.log.pack(fill="both", expand=True, **pad)

        self.edition_changed()
        self.restore_last()
        self.refresh()
        self.after(100, self.pump)

    # --- configurations (§4.1) ---
    def musique(self):
        from hwtools.jukebox import Lecteur
        if self.lecteur is None or not self.lecteur.winfo_exists():
            self.lecteur = Lecteur(self)
        self.lecteur.deiconify()
        self.lecteur.lift()

    def partie_mcc(self):
        if self.busy:
            messagebox.showinfo("Halo Wars", "Attends la fin de l’opération en cours.")
            return
        self.musique()
        self.lecteur.partie()

    def current_config(self) -> dict:
        chosen = [m for m, v in self.mod_vars.items() if v.get()]
        return {"edition": self.edition.get(), "modules": chosen,
                "reglages": {m: r for m, r in self.overrides.items() if r and m in chosen}}

    def apply_config(self, cfg: dict):
        if any(e["id"] == cfg.get("edition") for e in self.editions):
            self.edition.set(cfg["edition"])
        mods = cfg.get("modules")
        if mods is not None:
            for mid, v in self.mod_vars.items():
                v.set(mid in mods)
        self.overrides = {m: dict(r) for m, r in cfg.get("reglages", {}).items() if m in self.modules}

    def restore_last(self):
        """Reprend la sélection et les réglages de la dernière installation."""
        st = inst.status()
        if st.installed:
            if "natif" in st.state and inst.native_dll(ROOT) is not None:
                self.natif.set(bool(st.state["natif"]))
            if "audio" in st.state:
                self.audio.set(inst.AUDIO.is_file())
            sel = st.state.get("selection", [])
            sel = [mods.ANCIENNES.get(s, s) for s in sel]  # anciennes éditions (Classique+, Étendue)
            ed = next((e for e in self.editions if [e["id"]] == sel), None)
            self.apply_config({"edition": ed["id"] if ed else self.edition.get(),
                               "modules": ed.get("modules") if ed else sel,
                               "reglages": st.state.get("reglages", {})})

    def save_config(self):
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        f = filedialog.asksaveasfilename(initialdir=CONFIG_DIR, defaultextension=".json",
                                         filetypes=[("Configuration", "*.json")], title="Enregistrer la configuration")
        if f:
            Path(f).write_text(json.dumps(self.current_config(), indent=1, ensure_ascii=False), "utf-8")
            self.write(f"Configuration enregistrée : {f}")

    def load_config(self):
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        f = filedialog.askopenfilename(initialdir=CONFIG_DIR, filetypes=[("Configuration", "*.json")],
                                       title="Charger une configuration")
        if f:
            try:
                self.apply_config(json.loads(Path(f).read_text("utf-8")))
                self.write(f"Configuration chargée : {f}")
            except (OSError, ValueError) as e:
                messagebox.showerror("Configuration illisible", str(e))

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
            if inst.AUDIO.is_file():
                txt += " • MCC intégrée"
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
            game, selection, over = target
            natif = self.natif.get()
            audio = self.audio.get()
            mcc = self.lecteur.racine if self.lecteur is not None else None
            self.run(lambda log: inst.install(selection, game, ROOT, version(), over, log=log,
                                              natif=natif, audio=audio, mcc=mcc))

    def target(self):
        """Dossier du jeu et sélection (édition, ou liste exacte des modules si les cases ont été modifiées)."""
        game = Path(self.game.get())
        if not inst.is_game_dir(game):
            messagebox.showerror("Jeu introuvable", "Choisis le dossier d'installation de Halo Wars: Definitive Edition "
                                 "(celui qui contient xgameFinal.exe).")
            return None
        ed = next(e for e in self.editions if e["id"] == self.edition.get())
        chosen = [m for m, v in self.mod_vars.items() if v.get()]
        over = {m: r for m, r in self.overrides.items() if r and m in chosen}
        return game, [ed["id"]] if sorted(chosen) == sorted(ed.get("modules", [])) else chosen, over

    def do_export(self):
        target = self.target()
        if not target:
            return
        d = filedialog.askdirectory(title="Dossier où créer le mod (vide, ou export précédent)")
        if not d:
            return
        game, selection, over = target
        dest = Path(d)
        if dest.exists() and any(dest.iterdir()) and not (dest / inst.EXPORT_MARK).is_file():
            dest = dest / "HaloWars-CORP"  # dossier non vide : on crée un sous-dossier dédié

        def work(log):
            out = inst.export(selection, game, ROOT, version(), dest, over, log=log)
            self.clipboard_clear()
            self.clipboard_append(str(out))
            log("Chemin copié dans le presse-papiers : colle-le dans ModManifest.txt (voir LISEZ-MOI.txt du dossier).")
        self.run(work)

    def do_uninstall(self):
        if messagebox.askyesno("Désinstaller", "Retirer le mod et remettre le jeu dans son état d'origine ?"):
            self.run(lambda log: inst.uninstall(log=log))


class SettingsDialog(tk.Toplevel):
    """Réglages d'un module : cases, nombres (avec bornes), couleurs (sélecteur). Seules les valeurs
    différentes du défaut sont retenues ; elles sont vérifiées par le module avant d'être acceptées."""

    def __init__(self, app: App, mod):
        super().__init__(app)
        self.app, self.mod = app, mod
        self.title(f"Réglages — {mod.nom}")
        self.transient(app)
        self.vars: dict[str, tk.Variable] = {}
        cur = app.overrides.get(mod.id, {})
        body = ttk.Frame(self, padding=10)
        body.pack(fill="both", expand=True)
        ttk.Label(body, text=mod.description, wraplength=560, foreground="#444").grid(row=0, column=0, columnspan=3,
                                                                                     sticky="w", pady=(0, 8))
        for i, (k, spec) in enumerate(mod.reglages.items(), 1):
            t, d = spec.get("type", "str"), spec.get("defaut")
            ttk.Label(body, text=spec.get("description", k)).grid(row=i, column=0, sticky="w", pady=2)
            if t == "bool":
                v = tk.BooleanVar(value=str(cur.get(k, d)).casefold() in ("1", "true", "vrai", "oui", "yes", "on"))
                ttk.Checkbutton(body, variable=v).grid(row=i, column=1, sticky="w")
            else:
                v = tk.StringVar(value=str(cur.get(k, d if d is not None else "")))
                ttk.Entry(body, textvariable=v, width=12).grid(row=i, column=1, sticky="w")
                if t == "couleur":
                    ttk.Button(body, text="Choisir…", command=lambda v=v: self.pick(v)).grid(row=i, column=2, sticky="w")
                elif "min" in spec or "max" in spec:
                    ttk.Label(body, text=f"({spec.get('min', '…')} à {spec.get('max', '…')})",
                              foreground="#666").grid(row=i, column=2, sticky="w")
            self.vars[k] = v
        bar = ttk.Frame(self, padding=(10, 0, 10, 10))
        bar.pack(fill="x")
        ttk.Button(bar, text="OK", command=self.ok).pack(side="right")
        ttk.Button(bar, text="Annuler", command=self.destroy).pack(side="right", padx=6)
        ttk.Button(bar, text="Valeurs d'origine", command=self.defaults).pack(side="left")
        self.grab_set()

    def pick(self, v: tk.StringVar):
        rgb, hexa = colorchooser.askcolor(color=v.get() or None, parent=self)
        if hexa:
            v.set(hexa.upper())

    def defaults(self):
        for k, v in self.vars.items():
            d = self.mod.reglages[k].get("defaut")
            v.set(d if isinstance(v, tk.BooleanVar) else ("" if d is None else str(d)))

    def ok(self):
        raw = {}
        for k, v in self.vars.items():
            spec = self.mod.reglages[k]
            val = v.get()
            d = spec.get("defaut")
            if isinstance(v, tk.BooleanVar):
                if bool(val) != bool(d):
                    raw[k] = "oui" if val else "non"
            elif str(val).strip() != ("" if d is None else str(d)):
                raw[k] = str(val).strip()
        try:
            self.mod.settings(raw)
        except ModuleError as e:
            messagebox.showerror("Valeur invalide", str(e), parent=self)
            return
        self.app.overrides[self.mod.id] = raw
        self.app.write(f"Réglages de « {self.mod.nom} » : {raw or 'valeurs d’origine'}")
        self.destroy()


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
        if args[0] == "--diagnostic-wwise":
            from hwtools.banque import diagnostic
            jeu = inst.find_game()
            if not jeu:
                raise inst.InstallError("jeu introuvable")
            return diagnostic(jeu, log)
        if args[0] == "--diagnostic-ambiance":
            from hwtools.ambiance import verifier
            return verifier(log)
        if args[0] == "--diagnostic-mcc":
            from hwtools.musique import verifier
            return verifier(log)
        if args[0] == "--installer":
            game = inst.find_game()
            if not game:
                raise inst.InstallError("jeu introuvable")
            audio = True if "--musique-mcc" in args else False if "--sans-musique" in args else None
            sel = [a for a in args[1:] if a not in ("--sans-natif", "--musique-mcc", "--sans-musique")]
            inst.install(sel or ["remaniee"], game, ROOT, version(), log=log, natif="--sans-natif" not in args, audio=audio)
        elif args[0] == "--exporter":
            game = inst.find_game()
            if not game or len(args) < 2:
                raise inst.InstallError("usage : --exporter <dossier> [édition|modules...] (jeu Steam requis)")
            inst.export(args[2:] or ["remaniee"], game, ROOT, version(), Path(args[1]), log=log)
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
    if sys.argv[1:] == ["--jouer-mcc"]:
        app = App()
        app.after(100, app.partie_mcc)
        app.mainloop()
        return
    if len(sys.argv) > 1:
        raise SystemExit(cli(sys.argv[1:]))
    if os.name != "nt":
        print("Installeur prévu pour Windows.")
    App().mainloop()


if __name__ == "__main__":
    main()
