"""Intégration du module bâtiments sur une extraction locale du jeu."""
from itertools import product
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
    def verifier(self, soin, mega, bouclier, specialisations=True):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "mod"
            options = {"activer_soin": soin, "activer_megatourelle": mega, "cout_soin": 421,
                       "activer_bouclier": bouclier, "cout_bouclier": 456, "specialisations": specialisations}
            build(["batiments"], out, VANILLA, {"batiments": options}, log=lambda *a: None, out_guard=Path(tmp))
            self.assertEqual((out / "art/corp/soin/station.ugx").exists(), soin)
            objets = ET.parse(out / "data/objects.xml")
            origine = ET.parse(VANILLA / "data/objects.xml")
            techs = ET.parse(out / "data/techs.xml")
            for faction, cle, actif, pos in [("unsc", "soin", soin, 0), ("cov", "megatourelle", mega, 0),
                                             ("cov", "bouclier", bouclier, 4)]:
                nom = f"corp_bldg_{cle}_01"
                menu = f"Object[@name='{faction}_bldg_socket_01']/Command"
                avant = [(c.attrib, c.text) for c in origine.findall(menu)]
                apres = [(c.attrib, c.text) for c in objets.findall(menu)]
                self.assertEqual(avant, apres[:len(avant)])
                total = int(soin) if faction == "unsc" else int(mega) + int(bouclier)
                self.assertEqual(len(apres), len(avant) + total)
                self.assertEqual([c.text for c in objets.findall(menu + f"[@Position='{pos}']")], [nom] if actif else [])
                obj = objets.find(f"Object[@name='{nom}']")
                self.assertEqual(obj is not None, actif)
                tac = out / f"data/tactics/{nom}.tactics"
                self.assertEqual(tac.exists(), actif)
                cible = f"Tech[@name='{faction}_basic']/Effects/Effect[@subtype='Enable']/Target[.='{nom}']"
                self.assertEqual(len(techs.findall(cible)), int(actif))
                hud = ET.parse(out / f"art/ui/flash/hud/hud_menu/hud_menu_{faction}.xml")
                self.assertEqual(len(hud.findall(f"Icon[@owner='{nom}'][@type='buildingicon']")), int(actif))
                if not actif:
                    self.assertFalse(any(t.get("name", "").startswith(f"corp_spec_{cle}_") for t in techs.findall("Tech")))
                    continue
                self.assertEqual(obj.findtext("Socket"), "BuildingSocket")
                self.assertEqual(obj.findtext("Tactics"), tac.name)
                commandes = [(c.get("Type"), c.get("Position")) for c in obj.findall("Command")]
                attendu = [("Kill", "4")]
                if specialisations:
                    attendu += [("Research", "1"), ("Research", "2")]
                self.assertEqual(commandes, attendu)
                for cmd in obj.findall("Command[@Type='Research']"):
                    tech = techs.find(f"Tech[@name='{cmd.text}']")
                    self.assertEqual(tech.findtext("Flag"), "UniqueProtoUnitInstance")
                    self.assertEqual(len(techs.findall(f"Tech[DBID='{tech.findtext('DBID')}']")), 1)
                    self.assertIsNotNone(hud.find(f"Icon[@owner='{cmd.text}'][@type='techicon']"))
                    cible = tech.findtext("Effects/Effect[@type='TransformUnit']")
                    self.assertTrue(cible.startswith(f"corp_bldg_{cle}_"))
                    variante = objets.find(f"Object[@name='{cible}']")
                    self.assertEqual(len(objets.findall(f"Object[@dbid='{variante.get('dbid')}']")), 1)
                    self.assertEqual([(c.get("Type"), c.get("Position")) for c in variante.findall("Command")],
                                     [("Kill", "4")])
                    self.assertEqual(variante.findtext("Socket"), "BuildingSocket")
                    self.assertEqual(variante.findtext("Cost"), obj.findtext("Cost"))
                    effet = ET.parse(out / "data/tactics" / variante.findtext("Tactics"))
                    branche = cible.split("_")[-1]
                    if cle == "soin":
                        self.assertEqual((effet.findtext("Action/WorkRate"), effet.findtext("Action/WorkRange")),
                                         {"intensif": ("150", "30"), "etendu": ("100", "45")}[branche])
                        self.assertIsNone(effet.find("Action/AllowReinforce"))
                    elif cle == "megatourelle":
                        self.assertEqual((effet.findtext("Weapon/MaxRange"), effet.findtext("Weapon/AOERadius")),
                                         {"portee": ("120", "8"), "zone": ("95", "12")}[branche])
                        self.assertEqual(variante.findtext("LOS"), effet.findtext("Weapon/MaxRange"))
                        self.assertIsNone(effet.find("Weapon/AllowFriendlyFire"))
                    else:
                        self.assertEqual((variante.findtext("Hitpoints"), variante.findtext("LOS")),
                                         {"bastion": ("15000", "55"), "veille": ("10000", "100")}[branche])
                        self.assertEqual(effet.findtext("Action/DeflectTimeout"), "20")
                self.assertEqual(len(objets.findall(f"Object[@dbid='{obj.get('dbid')}']")), 1)
                action = ET.parse(tac)
                if cle == "soin":
                    self.assertEqual(obj.findtext("Cost[@ResourceType='Supplies']"), "421")
                    self.assertEqual(action.findtext("Action/ActionType"), "AoeHeal")
                    self.assertFalse({"Invulnerable", "Neutral", "ForceToGaiaPlayer"} & {f.text for f in obj.findall("Flag")})
                elif cle == "bouclier":
                    self.assertEqual(obj.findtext("Cost[@ResourceType='Supplies']"), "456")
                    self.assertEqual(obj.findtext("Hitpoints"), "10000")
                    self.assertEqual(len(obj.findall("ShieldType")), 1)
                    self.assertEqual(action.findtext("Action/DeflectTimeout"), "20")
                    self.assertEqual(action.findtext("Action/ProtoObject"), "cov_bldg_shield_01")
                    self.assertEqual(action.findtext("Tactic/PersistentAction"), "PlasmaShieldGen")
                else:
                    self.assertEqual(action.findtext("Tactic/TargetRule/Relation"), "Enemy")
                    self.assertIsNone(action.find("Weapon/AllowFriendlyFire"))
                    self.assertIsNotNone(objets.find(f"Object[@name='{action.findtext('Weapon/Projectile')}']"))

            for nom in ("cov_bldg_shieldGen_01", "cov_bldg_shield_01"):
                path = f"Object[@name='{nom}']"
                def contenu(x):
                    return x.tag, x.attrib, (x.text or "").strip(), [contenu(c) for c in x]
                self.assertEqual(contenu(objets.find(path)), contenu(origine.find(path)))
            self.assertFalse((out / "data/tactics/cov_bldg_shieldGen_01.tactics").exists())

    def test_bases(self):
        self.verifier(True, True, True)

    def test_sans_specialisations(self):
        self.verifier(True, True, True, specialisations=False)

    def test_options_independantes(self):
        for options in product((False, True), repeat=3):
            if not all(options):
                with self.subTest(options=options):
                    self.verifier(*options)
