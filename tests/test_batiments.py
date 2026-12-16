"""Intégration du module bâtiments sur une extraction locale du jeu."""
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from build import build

VANILLA = ROOT / "_vanilla"


@unittest.skipUnless((VANILLA / "data/objects.xml").exists(), "extraction du jeu requise")
class Batiments(unittest.TestCase):
    def verifier(self, soin, mega):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "mod"
            options = {"activer_soin": soin, "activer_megatourelle": mega, "cout_soin": 421}
            build(["batiments"], out, VANILLA, {"batiments": options}, log=lambda *a: None, out_guard=Path(tmp))
            objets = ET.parse(out / "data/objects.xml")
            origine = ET.parse(VANILLA / "data/objects.xml")
            techs = ET.parse(out / "data/techs.xml")
            for faction, cle, actif in [("unsc", "soin", soin), ("cov", "megatourelle", mega)]:
                nom = f"corp_bldg_{cle}_01"
                menu = f"Object[@name='{faction}_bldg_socket_01']/Command"
                avant = [(c.attrib, c.text) for c in origine.findall(menu)]
                apres = [(c.attrib, c.text) for c in objets.findall(menu)]
                self.assertEqual(avant, apres[:len(avant)])
                self.assertEqual(len(apres), len(avant) + int(actif))
                self.assertEqual([c.text for c in objets.findall(menu + "[@Position='0']")], [nom] if actif else [])
                obj = objets.find(f"Object[@name='{nom}']")
                self.assertEqual(obj is not None, actif)
                tac = out / f"data/tactics/{nom}.tactics"
                self.assertEqual(tac.exists(), actif)
                cible = f"Tech[@name='{faction}_basic']/Effects/Effect[@subtype='Enable']/Target[.='{nom}']"
                self.assertEqual(len(techs.findall(cible)), int(actif))
                if not actif:
                    continue
                self.assertEqual(obj.findtext("Socket"), "BuildingSocket")
                self.assertEqual(obj.findtext("Tactics"), tac.name)
                self.assertEqual([c.get("Type") for c in obj.findall("Command")], ["Kill"])
                self.assertEqual(len(objets.findall(f"Object[@dbid='{obj.get('dbid')}']")), 1)
                action = ET.parse(tac)
                if cle == "soin":
                    self.assertEqual(obj.findtext("Cost[@ResourceType='Supplies']"), "421")
                    self.assertEqual(action.findtext("Action/ActionType"), "AoeHeal")
                    self.assertFalse({"Invulnerable", "Neutral", "ForceToGaiaPlayer"} & {f.text for f in obj.findall("Flag")})
                else:
                    self.assertEqual(action.findtext("Tactic/TargetRule/Relation"), "Enemy")
                    self.assertIsNone(action.find("Weapon/AllowFriendlyFire"))
                    self.assertIsNotNone(objets.find(f"Object[@name='{action.findtext('Weapon/Projectile')}']"))

    def test_bases(self):
        self.verifier(True, True)

    def test_options_independantes(self):
        self.verifier(False, True)
        self.verifier(True, False)
        self.verifier(False, False)
