"""Lecteur indépendant. Seul le fil Tk manipule les widgets."""
from pathlib import Path
from queue import Empty, SimpleQueue
from threading import Event, Thread
import tkinter as tk
from tkinter import filedialog, ttk

from . import musique


class Lecteur(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Halo Wars • Musiques MCC")
        self.events = SimpleQueue()
        self.stop, self.pause = Event(), Event()
        self.volume = .35
        self.index = None
        self.bind("<Destroy>", lambda e: self.stop.set() if e.widget == self else None)
        cadre = ttk.Frame(self, padding=14)
        cadre.pack(fill="both", expand=True)
        ttk.Label(cadre, text="Garde ce lecteur ouvert pendant la partie. Baisse la musique dans Halo Wars.").pack()
        ttk.Button(cadre, text="Choisir le dossier de The Master Chief Collection…", command=self.choisir).pack(pady=6)
        self.liste = tk.Listbox(cadre, height=15, exportselection=False, activestyle="none")
        self.liste.pack(fill="both", expand=True)
        self.liste.bind("<Double-1>", self.lire)
        self.liste.bind("<Return>", self.lire)
        barre = ttk.Frame(cadre)
        barre.pack(fill="x", pady=8)
        for label, fn in [("Lire", self.lire), ("Pause / reprise", self.suspendre),
                          ("Suivant", self.suivant), ("Arrêter", self.arreter)]:
            ttk.Button(barre, text=label, command=fn).pack(side="left")
        ttk.Label(barre, text="Volume").pack(side="left", padx=6)
        ttk.Scale(barre, from_=0, to=1, value=self.volume, command=self.gain).pack(side="left", fill="x", expand=True)
        self.info = tk.StringVar()
        ttk.Label(cadre, textvariable=self.info, wraplength=500).pack(anchor="w")
        self.charger(musique.dossier())
        self.after(150, self.actualiser)

    def gain(self, valeur):
        self.volume = float(valeur)

    def choisir(self):
        path = filedialog.askdirectory(parent=self, mustexist=True)
        if path:
            self.charger(Path(path))

    def charger(self, path):
        self.arreter()
        self.pistes, erreurs = musique.catalogue(path)
        self.liste.delete(0, "end")
        for p in self.pistes:
            self.liste.insert("end", f"  {p.jeu}   •   {p.nom}")
        if self.pistes:
            self.liste.selection_set(0)
        self.info.set(" ".join(erreurs) or (f"{len(self.pistes)} pistes • lecture en boucle" if self.pistes
                                           else "Aucune piste compatible. Choisis la racine de MCC (Halo 3, ODST ou Reach)."))

    def arreter(self):
        self.stop.set()
        self.index = None
        self.info.set("Lecture arrêtée")

    def suspendre(self):
        if self.index is None:
            return
        if self.pause.is_set():
            self.pause.clear()
            self.info.set(self.pistes[self.index].nom)
        else:
            self.pause.set()
            self.info.set("En pause • " + self.pistes[self.index].nom)

    def suivant(self):
        if self.pistes:
            self.demarrer((self.index + 1) % len(self.pistes) if self.index is not None else 0)

    def lire(self, event=None):
        if self.liste.curselection():
            self.demarrer(self.liste.curselection()[0])

    def demarrer(self, index):
        self.arreter()
        self.stop = stop = Event()
        self.pause = pause = Event()
        self.index = index
        piste = self.pistes[index]
        self.liste.selection_clear(0, "end")
        self.liste.selection_set(index)
        self.liste.see(index)
        self.info.set(piste.nom)

        def position(t, fin):
            self.events.put((stop, "temps", f"{piste.nom}    {t//60}:{t%60:02} / {fin//60}:{fin%60:02}"))

        def lecture():
            try:
                musique.jouer(piste, lambda: self.volume, stop, pause, position)
                self.events.put((stop, "fin", ""))
            except Exception as exc:
                self.events.put((stop, "erreur", str(exc)))

        Thread(target=lecture, daemon=True).start()

    def actualiser(self):
        try:
            while True:
                stop, action, msg = self.events.get_nowait()
                if stop.is_set():
                    continue
                if action == "fin":
                    self.suivant()
                elif action == "erreur":
                    self.arreter()
                    self.info.set(msg)
                elif not self.pause.is_set():
                    self.info.set(msg)
        except Empty:
            self.after(150, self.actualiser)
