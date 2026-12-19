"""Vérifications du remaster, y compris les ressources partagées avec la campagne."""
import sys
import tempfile
import unittest
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from build import build
from hwtools.remaster import CARTES, PALETTES, eclairage, famille, FUMEE

VANILLA = ROOT / "_vanilla"


class Reglages(unittest.TestCase):
    def test_palettes(self):
        noms = [nom for cartes in CARTES.values() for nom in cartes]
        self.assertEqual(len(set(noms)), 18)
        self.assertEqual(len(noms), 18)
        for palette in PALETTES:
            root = ET.fromstring("<lightSet><sunUnitColor>253,7,0</sunUnitColor>"
                                 "<sunInclination>70</sunInclination><sunRotation>37</sunRotation></lightSet>")
            eclairage(root, palette, 1)
            self.assertTrue(all(0 <= int(c) <= 255 for c in root.findtext("sunUnitColor").split(",")))
            self.assertEqual(root.findtext("sunRotation"), "37")
            self.assertGreaterEqual(float(root.findtext("sunInclination")), 57)

    def test_exclusions(self):
        for p in ("art/ui/test.pfx", "art/effects/impacts/target.pfx", "art/effects/impacts/placement.pfx",
                  "art/effects/vehicle_fx/unsc/cinematic_dust.pfx", "data/objects.xml"):
            self.assertIsNone(famille(p))
        self.assertEqual(famille("art/effects/projectiles/plasma/test.pfx"), "energie")


@unittest.skipUnless((VANILLA / "_index.json").exists(), "extraction du jeu requise")
class Rendu(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.folder = Path(temp.name)
        cls.out = cls.folder / "on"
        build(["remaster"], cls.out, VANILLA, {}, log=lambda *_: None)

    def test_neutre(self):
        for options in ({"intensite": 0}, dict.fromkeys(
                "arbres ombres vagues reflets vent sous_bois vegetation sols lumiere ambiance balisage chantiers moteurs energie impacts incendies degats atmosphere".split(), False)):
            res = build(["remaster"], self.folder / "off", VANILLA, {"remaster": options},
                        log=lambda *_: None, out_guard=self.folder)
            self.assertEqual(res["fichiers"], {})

    def test_cartes(self):
        cartes = list(self.out.rglob("*.gls"))
        self.assertEqual(len(cartes), 18)
        for p in cartes:
            src = VANILLA / p.relative_to(self.out)
            scene = ET.parse(src.with_suffix(".scn"))
            old, new = ET.parse(src), ET.parse(p)
            self.assertNotEqual(old.findtext("sunUnitColor"), new.findtext("sunUnitColor"))
            self.assertEqual(old.findtext("sunRotation"), new.findtext("sunRotation"))
            lights = [x for x in new.findall("Light") if x.findtext("Name").startswith("CORP_")]
            self.assertEqual(len(lights), 2 * len(scene.findall("Positions/Position")))
            self.assertTrue(all(x.findtext("Shadows") == "false" for x in lights))

    def test_limites(self):
        self.assertTrue(all((p.suffix in (".pfx", ".gls", ".dmg")
                             or p == self.out/"shaders-pc/terrain/terrainfoliage.bin"
                             or p == self.out/"shaders-pc/dirshadowing/dirshadowing.bin"
                             or (p.suffix == ".uax" and p.parent == self.out/"art/corp/arbres")
                             or (p.suffix in (".vis",".ugx",".ddx",".xpr") and p.is_relative_to(self.out/"art/environment"))
                             or (p.suffix == ".ddx" and p.is_relative_to(self.out/"art/terrain"))
                             or (p.suffix in (".xml", ".ddx") and p.parent == self.out/"art/foliage")) for p in self.out.rglob("*") if p.is_file()))
        extras = set()
        for p in (self.out / "art/effects").rglob("*.pfx"):
            src = VANILLA / p.relative_to(self.out)
            if p.relative_to(self.out / "art").as_posix() == FUMEE + ".pfx":
                continue  # Nouvelle ressource vérifiée dans test_degats
            a, b = ET.parse(src).getroot(), ET.parse(p).getroot()
            self.assertIn(len(b) - len(a), (0, 1))
            for x, y in zip(a, b):
                for tag in ("MaxParticles", "EmissionRate", "Loop"):
                    self.assertEqual(x.findtext("EmitterData/" + tag), y.findtext("EmitterData/" + tag))
            if len(b) > len(a):
                extras.add(b[-1].get("Name"))
                self.assertLessEqual(int(b[-1].findtext("EmitterData/MaxParticles")), 2)
        self.assertEqual(extras, {"CORP_Echo", "CORP_Halo"})

    def test_feuillage(self):
        import math
        from PIL import Image
        from hwtools.nature import FEUILLAGES, feuille_bc7

        def vecteur(s):
            return list(map(float,s.split(",")))

        for nom in FEUILLAGES:
            path = Path("art/foliage") / (nom+".xml")
            avant = ET.parse(VANILLA/path).getroot()
            apres = ET.parse(self.out/path).getroot()
            self.assertTrue(any(x.get("pos") != y.get("pos") for x,y in zip(
                avant.iter("vert"),apres.iter("vert"),strict=True)))
            lo,hi = vecteur(apres.get("min")),vecteur(apres.get("max"))
            for a,b in zip(avant.iter("vert"),apres.iter("vert"),strict=True):
                self.assertEqual(a.get("uv"),b.get("uv"))
                self.assertAlmostEqual(math.hypot(*vecteur(b.get("norm"))),1,places=5)
                for x,y,z in zip(lo,vecteur(b.get("pos")),hi):
                    self.assertLessEqual(x,y)
                    self.assertLessEqual(y,z)
                if abs(vecteur(a.get("pos"))[1])<1e-5:
                    self.assertLess(math.dist(vecteur(a.get("pos")),vecteur(b.get("pos"))),1e-4)
            df = path.with_name(nom+"_df.ddx")
            a,b = (VANILLA/df).read_bytes(),(self.out/df).read_bytes()
            self.assertEqual(a[:148],b[:148])
            self.assertEqual(len(a),len(b))
            self.assertNotEqual(a,b)
            self.assertIsNone(feuille_bc7(a[:-1],1))
            self.assertFalse((self.out/path.with_name(nom+"_op.ddx")).exists())
            with Image.open(VANILLA/df) as im, Image.open(self.out/df) as out:
                self.assertEqual(im.getchannel("A").tobytes(),out.getchannel("A").tobytes())

    def test_matieres(self):
        import numpy as np
        from hwtools.nature import texture,profil,plante
        self.assertFalse(plante("art/environment/spine_01_df.ddx"))
        self.assertIsNone(profil("art/terrain/arcadia/pavement_02_df.ddx"))
        self.assertIsNone(texture(b"DDS ", "herbe","df","incomplet",1))
        sols = list((self.out/"art/terrain").rglob("*.ddx"))
        self.assertGreater(len(sols),100)
        for f in sols:
            a = (VANILLA/f.relative_to(self.out)).read_bytes()
            b = f.read_bytes()
            self.assertEqual(len(a),len(b))
            self.assertEqual(a[:128],b[:128])
            self.assertNotEqual(a,b)
            normal = f.name.endswith("_nm.ddx")
            x,y = [np.frombuffer(buf,dtype="u1" if normal else "<u2",offset=128)
                   .reshape(-1,8 if normal else 4) for buf in (a,b)]
            self.assertTrue(np.array_equal(x[:,2:],y[:,2:]))
            self.assertTrue(np.array_equal(x[:,0]>x[:,1],y[:,0]>y[:,1]))

    def test_lumiere(self):
        for f in self.out.rglob("*.gls"):
            a,b = ET.parse(VANILLA/f.relative_to(self.out)),ET.parse(f)
            self.assertNotEqual(a.findtext("bloomSigma"),b.findtext("bloomSigma"))
            self.assertNotEqual(a.findtext("terrainSpecularPower"),b.findtext("terrainSpecularPower"))
            self.assertEqual(a.findtext("sunShadows"),b.findtext("sunShadows"))
            self.assertEqual(a.findtext("EnvironmentMap"),b.findtext("EnvironmentMap"))

    def test_shaders(self):
        import struct
        from hwtools.vent import CHEMIN, PASSES, construire, signatures
        original = (VANILLA/CHEMIN).read_bytes()
        self.assertIsNone(construire(original,0))
        self.assertIsNone(construire(original[:-1],1))
        if sys.platform != "win32":
            self.skipTest("Compilateur HLSL Windows requis")
        rendu = (self.out/CHEMIN).read_bytes()
        self.assertNotEqual(rendu,construire(original,.5))
        debut = nouveau = 0
        for pos in PASSES.values():
            inchanges = original[debut:pos-4]
            self.assertEqual(inchanges,rendu[nouveau:nouveau+len(inchanges)])
            nouveau += len(inchanges)+4
            taille = struct.unpack_from("<I",rendu,nouveau-4)[0]
            bloc = rendu[nouveau:nouveau+taille]
            self.assertEqual(bloc[:4],b"DXBC")
            self.assertEqual(struct.unpack_from("<I",bloc,24)[0],taille)
            self.assertEqual(signatures(original[pos:]),signatures(bloc))
            self.assertIn(b"gAnimTime",bloc)
            nouveau += taille
            debut = pos+struct.unpack_from("<I",original,pos-4)[0]
        self.assertEqual(original[debut:],rendu[nouveau:])

    def test_densite(self):
        from art_deps import Index
        from hwtools import sous_bois
        from hwtools.source import DirSource
        index = Index(VANILLA)
        for nom in sous_bois.MODELES:
            fichiers = list(sous_bois.ressources(nom))
            self.assertTrue(set(index.manquants(fichiers[0])) <= set(fichiers))
        simple = {f.relative_to(self.out).as_posix() for f in self.out.rglob("*.vis")
                  if ET.parse(f).find(".//attach[@type='ModelFile']") is not None}
        self.assertEqual(len(simple),17)
        dense = {}
        sous_bois.appliquer(DirSource(VANILLA),True,lambda p: ET.parse(VANILLA/p),dense.__setitem__)
        variantes = {p for p in dense if p.endswith(".vis")}
        self.assertTrue(simple < variantes)
        self.assertEqual(len(variantes),36)
        for p in variantes:
            vis = dense[p]
            reference = ET.parse(VANILLA/p)
            comp = vis.find("model[@name='"+vis.getroot().get("defaultmodel")+"']/component")
            attache = next(a for a in comp.findall("attach") if a.get("type")=="ModelFile")
            cible = "art/"+attache.get("name").replace(chr(92),"/")+".ugx"
            self.assertIn(b"GrannyRootBone",dense[cible])
            comp.remove(attache)
            self.assertEqual(ET.tostring(vis.getroot()),ET.tostring(reference.getroot()))

    def test_vagues(self):
        import numpy as np
        from hwtools import eau
        for rel,modes in eau.VAGUES.items():
            path = eau.BASE+rel
            a,b = (VANILLA/path).read_bytes(),(self.out/path).read_bytes()
            self.assertEqual(a[:148],b[:148])
            self.assertIsNone(eau.animer(a[:-1],modes,1))
            self.assertIsNone(eau.animer(a,modes,0))
            x,y = (np.frombuffer(d,"u1",offset=148).reshape(30,-1,8) for d in (a,b))
            self.assertTrue(np.all(np.any(x!=y,axis=(1,2))))
            self.assertTrue(np.array_equal(x[:,:,2:],y[:,:,2:]))
            self.assertTrue(np.array_equal(x[:,:,0]>x[:,:,1],y[:,:,0]>y[:,:,1]))
            self.assertTrue(np.array_equal(eau.pente(32,32,0,modes),eau.pente(32,32,30,modes)))

    def test_reflets(self):
        import struct
        from hwtools import eau
        from hwtools.infirmerie import modele
        for path,cibles in eau.surfaces():
            a,b = (VANILLA/path).read_bytes(),(self.out/path).read_bytes()
            self.assertEqual(len(a),len(b))
            self.assertNotEqual(a,b)
            self.assertIsNone(eau.reflets(a[:-1],cibles,1))
            self.assertEqual(modele(b,{}),b)  # ECF, Adler et CRC de la table
            for i in range(32,32+24*int.from_bytes(b[16:18],"big"),24):
                k,p,n = struct.unpack_from(">QII",b,i)
                if k!=0x704:
                    self.assertEqual(a[p:p+n],b[p:p+n])
                    continue
                mat = b[p:p+n]
                noeuds,attrs = struct.unpack_from("<II",mat,12)
                noms = 28+noeuds+attrs
                for cle,val in zip(eau.CHAMPS,cibles):
                    marqueur = struct.pack("<HH",mat.index(cle.encode()+b"\0",noms)-noms,0x094e)
                    offset = mat.index(marqueur,28+noeuds,noms)-4
                    self.assertAlmostEqual(struct.unpack_from("<f",mat,offset)[0],val,places=5)

    def test_arbres(self):
        import math
        import struct
        import zlib
        from hwtools import arbres
        self.assertIsNone(arbres.courbe(b"inconnu",1,1,1))
        clips = list((self.out/"art/corp/arbres").glob("*.uax"))
        self.assertEqual(len(clips),23)
        for f in clips:
            data = f.read_bytes()
            self.assertEqual(zlib.adler32(data[64:]),struct.unpack_from(">I",data,48)[0])
            temps = struct.unpack_from("<10f",data,64+880)
            self.assertEqual(temps[-1],struct.unpack_from("<f",data,64+1624)[0])
            self.assertTrue(all(x<y for x,y in zip(temps,temps[1:])))
            controles = [struct.unpack_from("<4f",data,64+928+i*16) for i in range(10)]
            self.assertEqual(controles[:2],controles[-2:])
            for q in controles:
                self.assertAlmostEqual(math.hypot(*q),1,places=6)
                self.assertLess(2*math.acos(q[-1]),math.radians(1.8))
            self.assertEqual(data[64+10164:64+10188],bytes(24))
        references = [x.text for f in self.out.rglob("*.vis")
                      for x in ET.parse(f).findall(".//anim[@type='Idle']/asset/file")]
        self.assertEqual({Path(s.replace(chr(92),"/")).name for s in references},{f.stem for f in clips})

    @unittest.skipUnless(sys.platform=="win32","Compilateur HLSL Windows requis")
    def test_ombres(self):
        import struct
        from hwtools.vent import OMBRES,construire,signatures
        a,b = (VANILLA/OMBRES).read_bytes(),(self.out/OMBRES).read_bytes()
        self.assertIsNone(construire(a[:-1],1,ombres=True))
        self.assertEqual(a[:795],b[:795])
        self.assertEqual(signatures(a[799:]),signatures(b[799:]))
        self.assertNotEqual(a,b)
        fin = lambda d: 799+struct.unpack_from("<I",d,795)[0]
        self.assertEqual(a[fin(a):],b[fin(b):])

    def test_atmosphere(self):
        chemins = list((self.out / "art/effects/environment").rglob("*.pfx"))
        self.assertTrue(chemins)
        for p in chemins:
            avant = ET.parse(VANILLA / p.relative_to(self.out))
            apres = ET.parse(p)
            for a,b in zip(avant.findall("ParticleEmitter"), apres.findall("ParticleEmitter"), strict=True):
                self.assertEqual(a.findtext("EmitterData/ParticleLife"), b.findtext("EmitterData/ParticleLife"))
                self.assertLessEqual(float(b.findtext("OpacityData/Value","0")),
                                     float(a.findtext("OpacityData/Value","0")) + 1e-6)

    def test_degats(self):
        fichiers = list(self.out.rglob("*.dmg"))
        self.assertEqual(len(fichiers), 7)
        for p in fichiers:
            events = ET.parse(p).findall("percentagebased/event")
            action = events[1].find("action")
            self.assertEqual(action.text, events[2].find("action[@type='attachparticle']").text)
            self.assertEqual(action.get("effect").replace("\\", "/"), FUMEE)
        smoke = ET.parse(self.out / ("art/" + FUMEE + ".pfx")).getroot()
        self.assertEqual([x.get("Name") for x in smoke], ["smoke"])
        self.assertEqual(smoke.findtext("ParticleEmitter/EmitterData/MaxParticles"), "10")
