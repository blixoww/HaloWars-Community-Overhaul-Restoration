"""Transitions de la bande-son sans lancer Windows Audio, Steam ou le jeu."""
import sys
import unittest
from pathlib import Path
from threading import Event
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from hwtools.ambiance import BLOC, Intensite, mixage
from hwtools.musique import Piste


class Ambiance(unittest.TestCase):
    def test_isole_et_retour(self):
        etat = Intensite()
        self.assertFalse(etat.mesure(0, .8, .2))
        for i in range(7):
            self.assertFalse(etat.mesure(4+i*.1, .6, .2))
        self.assertTrue(etat.mesure(4.7, .6, .2))
        self.assertTrue(etat.mesure(13, 0, .2))
        self.assertFalse(etat.mesure(32, 0, .2))

    def test_melange(self):
        fermes = []
        class Flux:
            sample_rate, channels, duration_seconds = 48000, 2, 60

            def __init__(self, p):
                self.cle = p.identifiant

            def __enter__(self):
                return self

            def __exit__(self, *exc):
                fermes.append(self.cle)

            def read_pcm16(self, taille):
                return np.full(taille*2, 16000 if self.cle == "bia_nl" else 4000, dtype="<i2").tobytes()

        pistes = [Piste("ODST", k, Path("."), 1, k) for k in ("originalrain_nl", "bia_nl")]
        stop = Event()
        lecteur = mixage(pistes, stop, Event(), lambda: 1., lambda: mode, lambda: .2,
                          lambda msg: None, lambda: -1., lambda: 0., Flux)
        mode = "Auto"
        for _ in range(22):
            pcm = next(lecteur)
        self.assertEqual(len(pcm), BLOC*4)
        self.assertEqual(np.frombuffer(pcm, "<i2")[0], 7200)
        mode = "Combat"
        debut = np.frombuffer(next(lecteur), "<i2")
        self.assertEqual(debut[0], 7200)
        self.assertGreater(debut[-1], 7200)
        for _ in range(21):
            pcm = next(lecteur)
        self.assertEqual(np.frombuffer(pcm, "<i2")[0], 16000)
        stop.set()
        self.assertFalse(list(lecteur))
        self.assertEqual(fermes, ["originalrain_nl", "bia_nl"])

    def test_absence(self):
        with self.assertRaises(ValueError):
            next(mixage([], Event(), Event(), None, None, None, None, None))
