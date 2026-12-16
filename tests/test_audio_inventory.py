"""Tests sur données synthétiques, sans installation de Halo Wars ou MCC."""
from io import BytesIO
from pathlib import Path
import struct
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from audio_inventory import fsb_names, wwise


class AudioInventory(unittest.TestCase):
    def package(self):
        header = struct.pack("<4s6I", b"AKPK", 72, 1, 0, 44, 4, 4)
        return header + struct.pack("<11I", 2, 1, 4, 4, 20, 1, 1, 4, 4, 21, 2) + bytes(8) + b"BKHD" * 2

    def test_localisations(self):
        data = self.package()
        report = wwise(BytesIO(data), len(data))
        self.assertEqual(report["banques"], {"entrees": 2, "ids_distincts": 1})
        self.assertEqual(report["medias"]["entrees"], 0)

    def test_package_tronque(self):
        data = self.package()[:-1]
        with self.assertRaises(ValueError):
            wwise(BytesIO(data), len(data))

    def test_noms(self):
        data = struct.pack("<4s5I", b"FSB5", 1, 2, 0, 12, 0) + bytes(36)
        data += struct.pack("<II", 8, 10) + b"a\0b\0"
        self.assertEqual(list(fsb_names(BytesIO(data), len(data))), ["a", "b"])
        with self.assertRaises(ValueError):
            list(fsb_names(BytesIO(data[:-1] + b"!"), len(data)))
