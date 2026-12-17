"""Régressions 0.33 sur données compilées et petits échantillons synthétiques."""
import struct
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from threading import Event

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from build import build
from hwtools.hd import doubler
from hwtools.musique import blocs

V = ROOT / "_vanilla"


class Media(unittest.TestCase):
    def test_dds(self):
        data = bytearray(128 + 8192 + 2048)
        struct.pack_into("<4s7I", data, 0, b"DDS ", 124, 0xA1007, 128, 128, 8192, 0, 2)
        struct.pack_into("<II4s", data, 76, 32, 4, b"DXT1")
        hd = doubler(bytes(data))
        self.assertEqual(struct.unpack_from("<5I", hd, 12), (256, 256, 32768, 0, 3))
        self.assertEqual(hd[128 + 32768:], data[128:])
        self.assertIsNone(doubler(data, 128))
        self.assertIsNone(doubler(data[:-1]))
        data[132:136] = b"\xff" * 4
        self.assertIsNone(doubler(data))

    def test_lecture(self):
        class Flux:
            channels, sample_rate, duration_seconds = 2, 8000, 4

            def read_pcm16(self, n):
                return struct.pack("<hh", 12000, -12000) * n

        stop = Event()
        lecteur = blocs(Flux(), lambda: .5, stop, Event(), lambda *args: None)
        premier = next(lecteur)
        self.assertEqual(premier[:4], bytes(4))
        self.assertEqual(struct.unpack_from("<hh", premier, 4000), (375, -375))
        stop.set()
        self.assertFalse(list(lecteur))


@unittest.skipUnless((V / "data/objects.xml").exists(), "extraction locale requise")
class Integration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.out = Path(tmp.name) / "test"
        build(["forces-speciales", "batiments", "bases-vivantes"], cls.out, V, {},
              log=lambda *a: None, out_guard=Path(tmp.name))
        cls.obj = {x.get("name").lower(): x for x in ET.parse(cls.out / "data/objects.xml").findall("Object")}

    def test_qg(self):
        squads = {x.get("name").lower(): x for x in ET.parse(self.out / "data/squads.xml").findall("Squad")}
        for base, camp in (("unsc_bldg_command", "unsc"), ("cov_bldg_builder", "covenant")):
            for n in range(1, 4):
                for page in ("", "_fs", "_fa"):
                    nom = f"{base}_0{n}{page}"
                    cmds = self.obj[nom].findall("Command[@Type='TrainSquad']")
                    if page != "_fa":
                        self.assertTrue(cmds)
                    for cmd in cmds:
                        units = squads[cmd.text.lower()].findall("Units/Unit")
                        self.assertTrue(units)
                        for unit in units:
                            vis = self.obj[unit.text.lower()].findtext("Visual")
                            self.assertEqual(vis.lower().split("\\")[0], camp, (nom, cmd.text, vis))

    def test_ia(self):
        ia = ET.parse(self.out / "data/triggerscripts/skirmishai_raw_.triggerscript")
        var = {v.get("ID"): v.text for v in ia.findall("TriggerVars/TriggerVar")}
        vus = set()
        for civ, camp, chefs in [("UNSC", "unsc", {"Cutter", "Forge", "Anders"}),
                                 ("Covenant", "cov", {"Arbiter", "Brute Chieftain", "Prophet of Mercy"})]:
            tri = ia.find(f"Triggers/Trigger[@Name='CORP IA : commandes {civ}']")
            self.assertEqual({var[i.text] for i in tri.findall("TriggerConditions/Or/Condition/Input[@Name='Leader']")}, chefs)
            self.assertEqual([var[i.text] for i in tri.findall(".//Effect/Input[@Name='Tech']")], ["corp_ia_" + camp])
        for tri in ia.findall("Triggers/Trigger"):
            if not tri.get("Name").startswith("CORP IA") or tri.find(".//Effect[@Type='BuildingCommand']") is None:
                continue
            bat = var[tri.findtext(".//Condition/Input[@Name='FilterObjectType']")]
            civ = var[tri.findtext(".//Condition/Input[@Name='SecondCiv']")]
            self.assertTrue(bat.startswith({"UNSC": "unsc_", "Covenant": "cov_"}[civ]), bat)
            vus.add(bat)
        for base in ("unsc_bldg_command", "cov_bldg_builder"):
            self.assertTrue({f"{base}_0{i}" for i in range(1, 4)} <= vus)

    def test_plateforme_medicale(self):
        import binascii
        import struct
        import zlib
        from hwtools import infirmerie as med

        for etat in ("01", "intensif", "etendu"):
            obj = self.obj["corp_bldg_soin_" + etat]
            self.assertEqual(obj.findtext("Visual"), r"corp\soin\station.vis")
            self.assertIsNone(obj.find("Rate"))
            self.assertIsNone(obj.find("AutoParkingLot"))
            self.assertIsNone(obj.find("Sound[@Type='Create']"))
            self.assertFalse(any("Supply" in t.text for t in obj.findall("ObjectType")))
        vis = ET.parse(self.out / "art/corp/soin/station.vis")
        self.assertIsNone(vis.find(".//attach[@name='Albatross']"))
        for phase in ("Default", "Con_Building", "Con_Building2"):
            self.assertEqual(vis.findtext(f"model[@name='{phase}']/component/asset/file"), r"corp\soin\station")
        data = (self.out / med.MODELE).read_bytes()
        original = (V / med.BASE / "supplypad_damaged_01.ugx").read_bytes()
        self.assertEqual(len(data), len(original))
        self.assertFalse((self.out / med.BASE / "supplypad_damaged_01.ugx").exists())
        for i in range(32, 32+24*int.from_bytes(data[16:18], "big"), 24):
            kind, offset, size, check = struct.unpack_from(">QIII", data, i)
            part = data[offset:offset+size]
            self.assertEqual(zlib.adler32(part), check)
            if kind in (0x701, 0x702):
                self.assertNotEqual(part, original[offset:offset+size])
            elif kind != 0x704:
                self.assertEqual(part, original[offset:offset+size])
            else:
                self.assertEqual(zlib.crc32(part[28:]), int.from_bytes(part[4:8], "little"))
                self.assertEqual(binascii.crc_hqx(part[:2]+b"\0"+part[3:28], 65535) & 255, part[2] ^ 255)
        for cle, (avant, apres) in med.MATERIAUX.items():
            self.assertNotIn(avant.encode(), data)
            self.assertIn(apres.encode(), data)
            dds = (self.out / med.chemins(cle)).read_bytes()
            if cle == "nm":
                self.assertEqual(dds[84:88], b"BC5U")
                self.assertEqual(len(dds), (V / med.chemins(cle, 0)).stat().st_size)
                continue
            self.assertEqual(dds[84:88], b"DXT1")
            self.assertEqual(struct.unpack_from("<5I", dds, 12), (2048,2048,2097152,1,10))
            self.assertEqual(len(dds), 128 + sum(2097152 >> (2*i) for i in range(10)))
            self.assertFalse((self.out / med.chemins(cle, 0)).exists())

    def test_roue_et_maillage(self):
        from hwtools import poste
        from PIL import Image
        import numpy as np
        sommets, triangles = poste.geometrie()
        self.assertLess(triangles.max(), len(sommets))
        self.assertTrue(np.all((sommets[:, -2:] >= 0) & (sommets[:, -2:] <= 1)))
        tri = sommets[triangles, :3]
        normales = np.cross(tri[:,1]-tri[:,0], tri[:,2]-tri[:,0])
        self.assertTrue(np.all(np.sum(normales * sommets[triangles[:,0],4:7], axis=1) > 0))
        hud = ET.parse(self.out / "art/ui/flash/hud/hud_menu/hud_menu_unsc.xml")
        icone = hud.find("Icon[@owner='corp_bldg_soin_01']")
        self.assertEqual(icone.get("texture").replace("\\", "/") + ".ddx", poste.ICONE)
        self.assertEqual(icone.get("texture"), "art\\" + self.obj["corp_bldg_soin_01"].findtext("PortraitIcon"))
        with Image.open(self.out / poste.ICONE) as im:
            self.assertEqual(im.size, (128,128))
            self.assertEqual(im.getextrema()[3], (0,255))

    def test_tirs_et_modeles(self):
        import zlib
        from hwtools.arsenal import pieces
        vus = [set() for _ in range(6)]
        for cle,n in (("mitrailleuse",3),("canon",1),("rebelle",2),("spectre",4)):
            nom = f"corp_bldg_{cle}_01"
            o = self.obj[nom]
            vis = ET.parse(self.out / "art" / o.findtext("Visual"))
            tac = ET.parse(self.out / "data/tactics" / o.findtext("Tactics"))
            projectile = tac.findtext("Weapon/Projectile")
            self.assertEqual(projectile, "corp_proj_"+cle)
            trace = ET.parse(self.out / "art" / self.obj[projectile].findtext("Visual"))
            pfx = ET.parse(self.out / "art" / (trace.findtext(".//asset/file")+".pfx"))
            self.assertTrue(all(x.text=="eSingleColor" for x in pfx.findall("ParticleEmitter/ColorData/Type")))
            gun = vis.find("model[@name='Gun']")
            for niveau in ("","2","3"):
                anim = gun.find("anim[@type='"+tac.findtext("Action/Anim")+niveau+"']")
                tirs = anim.findall(".//tag[@type='Attack']")
                self.assertEqual(len(tirs),n)
                for type_tag in ("Sound","Particle"):
                    self.assertEqual([x.get("position") for x in tirs],
                                     [x.get("position") for x in anim.findall(f".//tag[@type='{type_tag}']")])
            flash = anim.find(".//tag[@type='Particle']").get("name")
            self.assertTrue((V / "art" / (flash+".pfx")).is_file())
            fichier = f"corp\\tourelles\\{cle}_gun"
            self.assertEqual({x.text for x in gun.findall(".//asset[@type='Model']/file")},{fichier})
            mesh = (self.out / "art" / (fichier+".ugx")).read_bytes()
            for i in range(32,32+24*int.from_bytes(mesh[16:18],"big"),24):
                kind,start,size,check = struct.unpack_from(">QIII",mesh,i)
                if kind in (0x701,0x702,0x704):
                    self.assertEqual(zlib.adler32(mesh[start:start+size]),check)
            self.assertIn(b"\\corp\\tourelles\\blindage_",mesh)
            self.assertTrue(all(p.tris for p in pieces(cle).values()))
            camp = "cov" if cle=="spectre" else "unsc"
            menu = ET.parse(self.out / f"art/ui/flash/hud/hud_menu/hud_menu_{camp}.xml")
            texture = menu.find(f"Icon[@owner='{nom}'][@type='buildingicon']").get("texture")
            self.assertEqual(texture,"art\\"+o.findtext("PortraitIcon"))
            for valeurs,valeur in zip(vus,(tac.findtext("Weapon/AttackRate"),flash,
                    anim.find(".//tag[@type='Sound']").get("name"),pfx.findtext("ParticleEmitter/ColorData/Color"),
                    zlib.crc32(mesh),(self.out / (texture+".ddx")).read_bytes())):
                self.assertNotIn(valeur,valeurs)
                valeurs.add(valeur)

    def test_equipes(self):
        from art_deps import Index
        ix = Index(V)
        drone = "art/covenant/air/drone_01/drone_01.ugx"
        for chemin in ix.manquants(drone):
            self.assertTrue((self.out / chemin).is_file(),chemin)
        for camp,base in (("unsc","command"),("covenant","builder")):
            for i in (1,2,3):
                path = f"art/{camp}/building/{base}_0{i}/{base}_0{i}.vis"
                vis = ET.parse(self.out / path)
                modele = vis.find("model[@name='"+vis.getroot().get("defaultmodel")+"']")
                for j in (0,1):
                    nom = "CORP_Garde"+str(j)
                    self.assertIsNotNone(modele.find(f"component/attach[@name='{nom}']"))
                    garde = vis.find(f"model[@name='{nom}']")
                    self.assertFalse(garde.findall(".//tag"))
                    self.assertTrue((V/"art"/(garde.findtext("anim/asset/file")+".uax")).is_file())
                self.assertTrue(any("corp" in a.get("name","") for a in modele.findall("anim/attach")))

    def test_construction(self):
        for nom in ("mitrailleuse", "canon", "rebelle", "spectre", "soin"):
            obj = self.obj[f"corp_bldg_{nom}_01"]
            path = "art/" + obj.findtext("Visual").replace("\\", "/")
            vis = ET.parse(self.out / path)
            etapes = vis.findall("logic[@type='BuildingCompletion']/logicdata")
            self.assertTrue({"p0", "p100"} <= {e.get("value") for e in etapes})
            fichiers = vis.findall(".//asset[@type='Model']/file")
            self.assertTrue(fichiers)
            for fichier in fichiers:
                self.assertTrue(any((r / "art" / (fichier.text + ".ugx")).exists()
                                    for r in (V, self.out)), fichier.text)
        self.assertEqual(obj.findtext("BuildRotation"), "180")
        self.assertEqual(obj.findtext("BuildOffset"), "-10,0,0")
        fx = ET.parse(self.out / "art/effects/corp/soin.pfx")
        self.assertEqual([x.get("Name") for x in fx.findall("ParticleEmitter")], ["plus"])
        self.assertEqual(len(list((self.out / "art/effects/corp").glob("base_*.pfx"))), 5)
