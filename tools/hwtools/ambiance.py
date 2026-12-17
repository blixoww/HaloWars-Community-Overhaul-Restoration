"""Musique MCC externe. Le niveau du jeu est une estimation de l'activité, pas un événement moteur."""
from collections import deque
from contextlib import ExitStack
from pathlib import Path
import ctypes
import sys
import time

from . import musique
from .install import game_running

CALME = ("originalrain_nl", "rain4_mart_nl", "unforgotten", "rain5_08mart_nl", "rain6_09mart_nl",
         "new_dreamy", "02mart_nl", "m05_prologue_music", "010ld_winter_music_fr3")
COMBAT = ("bia_nl", "5_full_nl", "variation1a_nl", "flowy_full_nl", "t&r_overture_nl",
          "bia_wwchoir_nl", "m60_tramride1_music", "m52_reflection_music_fr0", "credits_music")
RATE, BLOC = 48000, 4800


def sonde():
    racine = Path(sys._MEIPASS) if getattr(sys, "frozen", False) else Path(__file__).resolve().parents[2] / "build"
    lire = ctypes.CDLL(str(racine / "natif/niveau.dll")).niveau_jeu
    lire.restype = ctypes.c_float
    lire.argtypes = []
    return lire


class Intensite:
    """Démarrage sur plusieurs crêtes en trois secondes, retour après 18 secondes sans salve."""
    def __init__(self):
        self.cretes = deque()
        self.derniere = None
        self.combat = False

    def mesure(self, seconde, niveau, seuil):
        while self.cretes and self.cretes[0] < seconde - 3:
            self.cretes.popleft()
        if niveau >= seuil:
            self.cretes.append(seconde)
        if len(self.cretes) >= 8:
            self.derniere = seconde
            self.combat = True
        elif self.derniere is not None and seconde - self.derniere >= 18:
            self.combat = False
        return self.combat


def programme(pistes, ordre):
    choix = {p.identifiant: p for p in pistes}
    return deque(choix[k] for k in ordre if k in choix)


def mixage(pistes, stop, pause, volume, mode, seuil, informer, mesure, horloge=time.monotonic,
            ouvrir=musique.ouvrir, en_jeu=game_running):
    import numpy as np
    listes = [programme(pistes, ordre) for ordre in (CALME, COMBAT)]
    if not any(listes):
        raise ValueError("Aucune piste compatible avec le mode adaptatif.")
    intensite = Intensite()
    actif = precedent = None
    fin_fondu = 0
    phase = None
    debut = dernier_signal = horloge()
    detecte = False
    prochain_controle = debut + 12
    t = np.arange(BLOC, dtype=np.float32) / RATE
    with ExitStack() as ressources:
        while not stop.is_set():
            now = horloge()
            if now >= prochain_controle and now - dernier_signal > 4:
                prochain_controle = now + 5
                if en_jeu():
                    detecte = True
                elif detecte or now - debut > 120:
                    return
            if pause.is_set():
                stop.wait(.1)
                continue
            niveau = mesure()
            if niveau >= 0:
                detecte = True
                dernier_signal = now
            auto = intensite.mesure(now, niveau, seuil())
            demande = mode()
            combat = auto if demande == "Auto" else demande == "Combat"
            if phase != combat or actif is None or actif[2] >= actif[3] - 2:
                choix = listes[combat] or listes[not combat]
                if precedent:
                    precedent[0].close()
                precedent, phase = actif, combat
                piste = choix[0]
                choix.rotate(-1)
                gestion = ExitStack()
                ressources.callback(gestion.close)
                flux = gestion.enter_context(ouvrir(piste))
                if flux.sample_rate != RATE or flux.channels != 2 or flux.duration_seconds <= 3:
                    raise ValueError(f"Format non pris en charge en mode adaptatif • {piste.nom}")
                actif = [gestion, flux, 0., flux.duration_seconds, piste]
                fin_fondu = 2.
            sortie = np.zeros((BLOC, 2), dtype=np.float32)
            progression = np.clip((2. - fin_fondu + t) / 2., 0, 1)
            for canal, poids in ((actif, progression), (precedent, 1. - progression)):
                if canal is None:
                    continue
                pcm = np.frombuffer(canal[1].read_pcm16(BLOC), dtype="<i2").reshape(-1, 2)
                if not len(pcm):
                    canal[2] = canal[3]
                    continue
                boost = 1.8 if canal[4].identifiant in ("originalrain_nl", "rain4_mart_nl", "new_dreamy") else 1.
                sortie[:len(pcm)] += pcm * poids[:len(pcm), None] * boost
                canal[2] += len(pcm) / RATE
            fin_fondu -= BLOC / RATE
            if precedent and fin_fondu <= 0:
                precedent[0].close()
                precedent = None
            if int(actif[2]*10) % 5 == 1 or actif[2] <= .1:
                etat = "Combat" if combat else "Calme"
                signal = f"niveau {niveau:.0%}" if niveau >= 0 else "en attente du son du jeu"
                if now - dernier_signal > 25 and demande == "Auto":
                    signal = "son du jeu non détecté • choix manuel disponible"
                informer(f"{etat} • {actif[4].jeu} — {actif[4].nom} • {signal}")
            yield np.clip(sortie*volume(), -32768, 32767).astype("<i2").tobytes()


def jouer(*args):
    import sounddevice as sd
    from contextlib import closing
    with closing(mixage(*args, mesure=sonde())) as mix:
        with sd.RawOutputStream(samplerate=RATE, channels=2, dtype="int16", blocksize=BLOC, latency="high") as sink:
            for bloc in mix:
                sink.write(bloc)


def verifier(log):
    """Décoder et mélanger sans haut-parleurs ni lancement du jeu."""
    from threading import Event
    import numpy as np
    pistes, erreurs = musique.catalogue(musique.dossier())
    for message in erreurs:
        log(message)
    log(f"Niveau de session Windows {sonde()():.3f} (-1 si jeu absent)")
    etats = []
    def info(message):
        phase = message.split(" • ")[0]
        if not etats or etats[-1] != phase:
            etats.append(phase)
            log(message)
    mix = mixage(pistes, Event(), Event(), lambda: .55, lambda: "Auto", lambda: .18, info,
                 lambda: .6 if 40 <= i < 100 else .02, lambda: i/10, en_jeu=lambda: True)
    cretes = [0, 0, 0]
    i = 0
    try:
        for i in range(410):
            pcm = np.frombuffer(next(mix), dtype="<i2").astype(np.int32)
            k = 0 if i < 40 else 1 if 80 <= i < 280 else 2 if i > 340 else None
            if k is not None:
                cretes[k] = max(cretes[k], int(np.abs(pcm).max()))
    finally:
        mix.close()
    log(f"Crêtes sur trois plages simulées {cretes}")
    return 0 if min(cretes) > 0 and etats == ["Calme", "Combat", "Calme"] else 1
