"""Régressions audio sans copie du jeu ni sortie sonore."""
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from hwtools import banque, musique, wwise, hd


class Musique(unittest.TestCase):
    def test_format_inconnu(self):
        with self.assertRaises(ValueError):
            wwise.analyser(io.BytesIO(bytes(512)))
        self.assertEqual(wwise.identifiant("music"), 3991942870)

    def test_duree_et_fondus(self):
        def son(piste, debut, frames):
            return np.full((min(wwise.RATE*5, frames),2), 19000, dtype=np.float32)
        with patch.object(wwise, "extrait", son):
            seg = wwise.Segment("standard", (1,2), (64,128), wwise.RATE*12)
            contenu, noms = wwise.composer(seg,[musique.Piste("ODST","Test",Path("."),1,"test")],0)
            samples = np.frombuffer(contenu, dtype="<i2")
            self.assertEqual(len(samples), seg.frames*2)
            self.assertGreater(len(noms), 1)
            self.assertEqual((samples[0],samples[-1]),(0,0))
            self.assertGreater(samples.max(),0)
            self.assertLessEqual(samples.max(), 15600)

    def test_decors(self):
        self.assertEqual(hd.categorie("art/environment/ruine_01/ruine_01_df.ddx"), "decors")
        self.assertEqual(hd.categorie("art/flood/tank/tank_df.ddx"), "anciens")
        self.assertIsNone(hd.categorie("art/environment/sky/dome_df.ddx"))
        self.assertIsNone(hd.categorie("art/environment/arcadia/glass_df.ddx"))


class Restauration(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.pack = self.root / wwise.PACK
        self.pack.parent.mkdir(parents=True)
        self.journal = self.root / "test.json"
        self.pack.write_bytes(b"jeu")
        self.backup = banque.sauvegarde(self.pack)

    def installer(self):
        with patch.object(wwise, "selection", return_value={}), patch.object(
                wwise, "construire", side_effect=lambda src,dst,*args: dst.write_bytes(b"mod")):
            banque.installer(self.root,self.journal,None,lambda msg: None)

    def test_cycle(self):
        self.installer()
        self.installer()
        self.assertEqual(self.pack.read_bytes(),b"mod")
        self.assertEqual(self.backup.read_bytes(),b"jeu")
        banque.restaurer(self.journal,lambda msg: None)
        self.assertEqual(self.pack.read_bytes(),b"jeu")
        self.assertFalse(self.backup.exists())
        self.assertFalse(self.journal.exists())

    def test_mod_tiers(self):
        self.installer()
        self.pack.write_bytes(b"nouvelle version")
        with self.assertRaises(ValueError):
            banque.restaurer(self.journal,lambda msg: None)
        self.assertEqual(self.pack.read_bytes(),b"nouvelle version")
        self.assertEqual(self.backup.read_bytes(),b"jeu")

    def test_sauvegarde_modifiee(self):
        self.installer()
        self.backup.write_bytes(b"corrompu")
        with self.assertRaises(ValueError):
            banque.restaurer(self.journal,lambda msg: None)
        self.assertEqual(self.pack.read_bytes(),b"mod")

    def test_echec_bascule(self):
        with patch.object(banque.os, "replace", side_effect=PermissionError()):
            with self.assertRaises(PermissionError):
                self.installer()
        self.assertFalse(self.backup.exists())
        self.assertFalse(self.journal.exists())
        self.assertEqual(self.pack.read_bytes(),b"jeu")
