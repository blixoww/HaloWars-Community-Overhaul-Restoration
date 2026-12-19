"""Tests du moteur de patch XML, des modules et du compilateur (PLAN M-01 à M-03).

Lancement : .venv\\Scripts\\python -m unittest discover -s tests -v
"""
from __future__ import annotations

import json
import re
import shutil
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
from hwtools.modules import ModuleError, Module, resolve_order  # noqa: E402
from hwtools.patch import PatchError, apply_operation, dump_xml, load_xml, parse_patch_file, select  # noqa: E402

DOC = """<Objects>
  <!-- commentaire conservé -->
  <Object name="Unsc_Inf_Marine_01" dbid="1">
    <Hitpoints>720</Hitpoints>
    <Flag>Repairable</Flag>
    <Flag>KBAware</Flag>
    <Command Type="TrainSquad" Position="1">unsc_veh_warthog_01</Command>
  </Object>
  <Object name="cov_bldg_barracks_01" dbid="2">
    <Command Type="TrainSquad" Position="1">cov_inf_grunt_01</Command>
  </Object>
</Objects>"""


def op(xml: str) -> ET.Element:
    return ET.fromstring(xml)


class TestSelect(unittest.TestCase):
    def setUp(self):
        self.root = load_xml(DOC.encode()).getroot()

    def test_casse_ignoree_sur_name(self):
        self.assertEqual(len(select(self.root, "Object[@name='unsc_inf_marine_01']")), 1)
        self.assertEqual(len(select(self.root, "Object[@NAME='UNSC_INF_MARINE_01']")), 1)

    def test_texte_et_enfant(self):
        self.assertEqual(len(select(self.root, "Object/Flag[.='repairable']")), 1)
        self.assertEqual(len(select(self.root, "Object[Hitpoints='720']")), 1)

    def test_index_last_descendant(self):
        self.assertEqual(select(self.root, "Object[2]")[0][1].get("dbid"), "2")
        self.assertEqual(select(self.root, "Object[last()]")[0][1].get("dbid"), "2")
        self.assertEqual(len(select(self.root, "//Command")), 2)
        self.assertEqual(len(select(self.root, "Object[@name='unsc_inf_marine_01']/Command[@Type='TrainSquad'][@Position='1']")), 1)

    def test_crochets_et_slash_dans_valeur(self):
        self.assertEqual(select(self.root, "Object[@name='a/b[c]']"), [])


class TestOperations(unittest.TestCase):
    def setUp(self):
        self.root = load_xml(DOC.encode()).getroot()

    def test_add_last_et_first(self):
        apply_operation(self.root, op("""<Add parent="Object[@name='cov_bldg_barracks_01']">
            <Command Type="TrainSquad" Position="0">x</Command></Add>"""))
        apply_operation(self.root, op("""<Add parent="Object[@name='cov_bldg_barracks_01']" position="first"><Flag>F</Flag></Add>"""))
        kids = list(select(self.root, "Object[@name='cov_bldg_barracks_01']")[0][1])
        self.assertEqual(kids[0].tag, "Flag")
        self.assertEqual(kids[-1].text, "x")

    def test_set_texte_et_attribut(self):
        apply_operation(self.root, op("""<Set path="Object[@name='unsc_inf_marine_01']/Hitpoints">800</Set>"""))
        apply_operation(self.root, op("""<Set path="Object[@name='unsc_inf_marine_01']" attribute="DBID">99</Set>"""))
        o = select(self.root, "Object[@name='unsc_inf_marine_01']")[0][1]
        self.assertEqual(o.findtext("Hitpoints"), "800")
        self.assertEqual(o.get("dbid"), "99")  # casse d'attribut existante réutilisée
        self.assertNotIn("DBID", o.attrib)
        # valeur numériquement égale : rien ne change (réglage neutre)
        self.assertEqual(apply_operation(self.root, op("""<Set path="Object[@name='unsc_inf_marine_01']/Hitpoints">800.0</Set>""")), 0)
        self.assertEqual(o.findtext("Hitpoints"), "800")

    def test_remove(self):
        apply_operation(self.root, op("""<Remove path="Object/Flag[.='KBAware']" />"""))
        self.assertEqual(len(select(self.root, "//Flag")), 1)
        n = apply_operation(self.root, op("""<Remove path="//Command" all="true" />"""))
        self.assertEqual(n, 2)

    def test_replace(self):
        apply_operation(self.root, op("""<Replace path="Object[@name='unsc_inf_marine_01']/Hitpoints"><Hitpoints>1</Hitpoints></Replace>"""))
        o = select(self.root, "Object[@name='unsc_inf_marine_01']")[0][1]
        self.assertEqual(list(o)[0].text, "1")

    def test_copy(self):
        n = apply_operation(self.root, op('<Copy path="Object[@name=\'cov_bldg_barracks_01\']" '
                                          'set-name="cov_bldg_barracks_01_fs" set-DBID="60001"/>'))
        self.assertEqual(n, 1)
        objs = [o.get("name") for o in self.root.findall("Object")]
        self.assertEqual(objs[-2:], ["cov_bldg_barracks_01", "cov_bldg_barracks_01_fs"])
        new = self.root.findall("Object")[-1]
        self.assertEqual(new.get("dbid"), "60001")  # casse d'origine de l'attribut conservée
        self.assertEqual(new.find("Command").text, "cov_inf_grunt_01")

    def test_scale(self):
        n = apply_operation(self.root, op('<Scale path="Object[@name=\'unsc_inf_marine_01\']/Hitpoints" factor="1.5"/>'))
        self.assertEqual(n, 1)
        self.assertEqual(select(self.root, "Object[@name='unsc_inf_marine_01']/Hitpoints")[0][1].text, "1080")
        self.assertEqual(apply_operation(self.root, op('<Scale path="Object" all="true" factor="1"/>')), 0)
        apply_operation(self.root, op('<Scale path="Object[@name=\'cov_bldg_barracks_01\']" attribute="DBID" factor="0.1"/>'))
        self.assertEqual(select(self.root, "Object[@name='cov_bldg_barracks_01']")[0][1].get("dbid"), "1")  # jamais 0
        with self.assertRaisesRegex(PatchError, "pas un nombre"):
            apply_operation(self.root, op('<Scale path="Object[@name=\'unsc_inf_marine_01\']/Flag[1]" factor="2"/>'))
        apply_operation(self.root, op('<Scale path="Object[@name=\'unsc_inf_marine_01\']/Hitpoints" decimal="true" factor="0.5"/>'))
        self.assertEqual(select(self.root, "Object[@name='unsc_inf_marine_01']/Hitpoints")[0][1].text, "540.0")

    def test_erreurs(self):
        with self.assertRaisesRegex(PatchError, "aucune cible"):
            apply_operation(self.root, op("""<Set path="Object[@name='inexistant']/Hitpoints">1</Set>"""))
        with self.assertRaisesRegex(PatchError, "2 cibles"):
            apply_operation(self.root, op("""<Set path="Object">1</Set>"""))
        self.assertEqual(apply_operation(self.root, op("""<Remove path="Object[@name='zz']" optional="true" />""")), 0)
        with self.assertRaisesRegex(PatchError, "opération inconnue"):
            apply_operation(self.root, op("""<Delete path="Object" />"""))
        with self.assertRaisesRegex(PatchError, "exactement un"):
            apply_operation(self.root, op("""<Replace path="Object[1]"><A/><B/></Replace>"""))

    def test_commentaires_conserves(self):
        out = dump_xml(ET.ElementTree(self.root)).decode()
        self.assertIn("commentaire conservé", out)
        self.assertTrue(out.startswith("<?xml"))


class TestFichierDePatch(unittest.TestCase):
    TXT = """<Patches>
      <Patch target="data\\objects.xml">
        <Set path="Object[@name='unsc_inf_marine_01']/Hitpoints">{{pv}}</Set>
        <Set si="!doux" path="Object[@name='unsc_inf_marine_01']" attribute="dbid">7</Set>
      </Patch>
      <Patch target="data/squads.xml" si="doux"><Remove path="Squad" /></Patch>
    </Patches>"""

    def test_reglages_et_conditions(self):
        res = parse_patch_file(self.TXT, {"pv": 900, "doux": True})
        self.assertEqual([t for t, _ in res], ["data/objects.xml", "data/squads.xml"])
        self.assertEqual(res[0][1][0].text, "900")
        self.assertEqual(len(res[0][1]), 1)  # l'opération si="!doux" est écartée
        self.assertEqual(len(parse_patch_file(self.TXT, {"pv": 1, "doux": False})), 1)

    def test_filtres_et_conditions_non_booleennes(self):
        txt = """<Patches><Patch target="t.xml">
            <Set path="a" si="couleur">{{couleur|rgb}}/{{couleur|sombre}}</Set>
            <Set path="b" si="!couleur">vide</Set>
            <Set path="c">{{vitesse|inverse}}</Set></Patch></Patches>"""
        ops = parse_patch_file(txt, {"couleur": "#FF8000", "vitesse": 2.0})[0][1]
        self.assertEqual([o.tag for o in ops], ["Set", "Set"])
        self.assertEqual(ops[0].text, "255 128 0/127 64 0")
        self.assertEqual(ops[1].text, "0.5")
        ops = parse_patch_file(txt, {"couleur": "", "vitesse": 1.0})[0][1]
        self.assertEqual([o.get("path") for o in ops], ["b", "c"])

    def test_reglage_couleur_et_bornes(self):
        m = Module(id="m", path=Path("."), nom="M", reglages={
            "c": {"type": "couleur", "defaut": ""}, "v": {"type": "float", "defaut": 1.0, "min": 0.25, "max": 4}})
        self.assertEqual(m.settings({"c": "#a0b0c0"})["c"], "#A0B0C0")
        with self.assertRaises(ModuleError):
            m.settings({"c": "rouge"})
        with self.assertRaisesRegex(ModuleError, "bornes"):
            m.settings({"v": "10"})

    def test_reglage_inconnu(self):
        with self.assertRaisesRegex(PatchError, "réglage inconnu"):
            parse_patch_file(self.TXT, {"doux": True})


class TestModules(unittest.TestCase):
    def mods(self, **deps):
        return {k: Module(id=k, path=Path(k), nom=k, dependances=v) for k, v in deps.items()}

    def test_ordre_des_dependances(self):
        order = resolve_order(["c", "a", "b"], self.mods(a=["b"], b=[], c=["a"]))
        self.assertEqual([m.id for m in order], ["b", "a", "c"])

    def test_dependance_absente_et_incompatibilite(self):
        with self.assertRaisesRegex(ModuleError, "dépend de"):
            resolve_order(["a"], self.mods(a=["b"], b=[]))
        m = self.mods(a=[], b=[])
        m["a"].incompatibilites = ["b"]
        with self.assertRaisesRegex(ModuleError, "incompatible"):
            resolve_order(["a", "b"], m)

    def test_cycle(self):
        with self.assertRaisesRegex(ModuleError, "circulaire"):
            resolve_order(["a", "b"], self.mods(a=["b"], b=["a"]))


class TestBuild(unittest.TestCase):
    """Build complet sur un faux jeu et un faux projet, dans un dossier temporaire."""

    def test_build_ecrit_seulement_les_fichiers_touches(self):
        import build as builder
        tmp = Path(tempfile.mkdtemp())
        try:
            (tmp / "_vanilla/data").mkdir(parents=True)
            (tmp / "_vanilla/data/objects.xml").write_text(DOC, "utf-8")
            (tmp / "_vanilla/data/squads.xml").write_text("<Squads/>", "utf-8")
            m = tmp / "modules/m1"
            (m / "patches").mkdir(parents=True)
            (m / "files/art").mkdir(parents=True)
            (m / "files/art/nouveau.txt").write_text("x", "utf-8")
            (m / "module.json").write_text(json.dumps({"id": "m1", "nom": "M1", "editions": ["remaniee"],
                                                       "reglages": {"pv": {"type": "int", "defaut": 5}}}), "utf-8")
            (m / "patches/a.xml").write_text("""<Patch target="data/objects.xml">
                <Set path="Object[@name='unsc_inf_marine_01']/Hitpoints">{{pv}}</Set></Patch>""", "utf-8")
            (tmp / "editions").mkdir()
            (tmp / "editions/remaniee.json").write_text(json.dumps({"id": "remaniee", "modules": ["m1"]}), "utf-8")
            rep = builder.build(["etendue"], tmp / "build/t", tmp / "_vanilla", {"m1": {"pv": "42"}},
                                root=tmp, log=lambda *_: None)
            self.assertEqual(sorted(rep["fichiers"]), ["art/nouveau.txt", "data/objects.xml"])
            out = ET.parse(tmp / "build/t/data/objects.xml").getroot()
            self.assertEqual(out.find("Object/Hitpoints").text, "42")
            self.assertFalse((tmp / "build/t/data/squads.xml").exists())
            self.assertTrue((tmp / "build/t.build.json").exists())
            self.assertEqual((tmp / "_vanilla/data/objects.xml").read_text("utf-8"), DOC)  # lecture seule
        finally:
            shutil.rmtree(tmp)

    def test_textes_ajoutes_a_toutes_les_langues(self):
        import build as builder
        tmp = Path(tempfile.mkdtemp())
        try:
            (tmp / "_vanilla/data").mkdir(parents=True)
            for lang in ("fr", "en", "de"):
                (tmp / f"_vanilla/data/stringtable-{lang}.xml").write_text(
                    '<StringTable version="1"><Language name="x"><String _locID="1">é</String></Language></StringTable>',
                    "utf-8-sig")  # UTF-8 avec BOM, comme le jeu
            m = tmp / "modules/m1"
            m.mkdir(parents=True)
            (m / "module.json").write_text(json.dumps({"id": "m1", "nom": "M1"}), "utf-8")
            (m / "textes.json").write_text(json.dumps({"60001": {"fr": "RETOUR", "en": "BACK"}}), "utf-8")
            builder.build(["m1"], tmp / "build/t", tmp / "_vanilla", {}, root=tmp, log=lambda *_: None)
            got = {lang: ET.parse(tmp / f"build/t/data/stringtable-{lang}.xml").getroot()
                   .find("Language/String[@_locID='60001']").text for lang in ("fr", "en", "de")}
            self.assertEqual(got, {"fr": "RETOUR", "en": "BACK", "de": "BACK"})  # repli sur l'anglais
            # BOM conservé : sans lui le jeu lit le fichier en ANSI et casse tous les accents
            self.assertTrue((tmp / "build/t/data/stringtable-fr.xml").read_bytes().startswith(b"\xef\xbb\xbf"))
            (m / "textes.json").write_text(json.dumps({"500": {"fr": "x"}}), "utf-8")
            with self.assertRaisesRegex(builder.BuildError, "hors de la plage"):
                builder.build(["m1"], tmp / "build/t", tmp / "_vanilla", {}, root=tmp, log=lambda *_: None)
        finally:
            shutil.rmtree(tmp)

    def test_fichier_cree_depuis_un_fichier_du_jeu(self):
        import build as builder
        tmp = Path(tempfile.mkdtemp())
        try:
            (tmp / "_vanilla/data").mkdir(parents=True)
            (tmp / "_vanilla/data/a.xml").write_text('<R><V ID="1">60000</V></R>', "utf-8")
            m = tmp / "modules/m1"
            (m / "patches").mkdir(parents=True)
            (m / "module.json").write_text(json.dumps({"id": "m1", "nom": "M1"}), "utf-8")
            (m / "patches/p.xml").write_text('<Patches><Patch target="data/b.xml" source="data/a.xml">'
                                             '<Set path="V[@ID=\'1\']">10000</Set></Patch>'
                                             '<Patch target="data/c.xml" source="data/a.xml"><Set path="V">60000</Set></Patch>'
                                             '</Patches>', "utf-8")
            builder.build(["m1"], tmp / "build/t", tmp / "_vanilla", {}, root=tmp, log=lambda *_: None)
            self.assertEqual(ET.parse(tmp / "build/t/data/b.xml").getroot().findtext("V"), "10000")
            self.assertTrue((tmp / "build/t/data/c.xml").is_file())  # copie conforme : écrite quand même
            self.assertFalse((tmp / "build/t/data/a.xml").exists())  # l'original n'est pas touché
        finally:
            shutil.rmtree(tmp)


class ForcesSpeciales(unittest.TestCase):
    def test_chaque_troupe_sort_de_son_batiment(self):
        # Sortie d'un bâtiment UNSC : par l'animation anim0 de la naissance ; sans elle (Rhino, tireurs…),
        # l'unité restait bloquée au point d'apparition → elle doit naître au point de sortie.
        import gen_forces_speciales as gen
        racine = Path(__file__).resolve().parents[1]
        vanilla = racine / "_vanilla"
        if not (vanilla / "data/objects.xml").exists():
            self.skipTest("_vanilla absent")
        patch = (racine / "modules/forces-speciales/patches/20-escouades.xml").read_text("utf-8")
        conception = json.loads((racine / "modules/forces-speciales/conception.json").read_text("utf-8"))
        objects = {o.get("name").lower(): o for o in ET.parse(vanilla / "data/objects.xml").getroot()}
        escouades = {(q.get("name") or "").lower(): q for q in ET.parse(vanilla / "data/squads.xml").getroot()}
        atu = racine / "modules/forces-speciales/atu"  # troupes reprises d'All The Units
        if (atu / "objets.xml").exists():
            objects.update({o.get("name").lower(): o for o in ET.parse(atu / "objets.xml").getroot()})
            escouades.update({q.get("name").lower(): q for q in ET.parse(atu / "escouades.xml").getroot()})
        for cle, e in conception["escouades"].items():
            with self.subTest(cle):
                bloc = re.split(rf"Squad\[@name='[^']*'\]\" set-name=\"{e['nom_interne']}\"", patch)[1].split("<!--", 1)[0]
                birth = ET.fromstring(bloc[bloc.index("<Birth"):bloc.index("</Birth>") + 8])
                unite = e.get("unite_source") or escouades[e["copie_de"].lower()].find("Units/Unit").text.strip()
                vis = e.get("unite", {}).get("Visual") or objects[unite.lower()].findtext("Visual")
                if birth.get("endPoint") and birth.get("spawnpoint") != birth.get("endPoint"):
                    self.assertIn(birth.get("anim0"), gen.anims_vis(vanilla, vis))

    def test_chaque_troupe_est_selectionnable_et_tire(self):
        # Sur la dernière construction (build/_t) : chaque unité d'une escouade du mod se sélectionne, a son modèle
        # et ses tactiques, et chaque action d'arme joue une animation portant une balise d'attaque (sinon
        # l'unité vise sans jamais tirer : Pélican, Albatros, Rangers d'All The Units…).
        racine = Path(__file__).resolve().parents[1]
        build = racine / "build/_t"
        if not (build / "data/squads.xml").exists():
            self.skipTest("build/_t absent")
        bases = [build, racine / "modules/forces-speciales/files", racine / "_vanilla"]

        def lire(rel):
            for b in bases:
                f = b / rel
                if not f.exists() and f.parent.is_dir():
                    f = next((x for x in f.parent.iterdir() if x.name.lower() == f.name.lower()), f)
                if f.exists():
                    return f.read_text("utf-8", "ignore")
            return None
        objets = {o.get("name").lower(): o for o in ET.parse(build / "data/objects.xml").getroot()}
        conception = json.loads((racine / "modules/forces-speciales/conception.json").read_text("utf-8"))
        squads = {(q.get("name") or "").lower(): q for q in ET.parse(build / "data/squads.xml").getroot()}
        sys.path.insert(0, str(racine / "tools"))
        import art_deps
        index_art = art_deps.Index(racine / "_vanilla", racine / "modules/forces-speciales/files")
        types_armes = {w.findtext("Name") for w in ET.parse(build / "data/weapontypes.xml").getroot()}
        for cle, e in conception["escouades"].items():
            for u in squads[e["nom_interne"].lower()].findall("Units/Unit"):
                with self.subTest(f"{cle} / {u.text.strip()}"):
                    o = objets[u.text.strip().lower()]
                    self.assertEqual(o.findtext("SelectType"), "Unit")
                    vis = lire("art/" + o.findtext("Visual").replace("\\", "/"))
                    tac = lire("data/tactics/" + o.findtext("Tactics"))
                    self.assertIsNotNone(vis)
                    self.assertIsNotNone(tac)
                    # seules comptent les pièces attachées au modèle principal (passagers du Warthog de transport
                    # définis mais jamais fixés : ni visibles, ni tireurs)
                    modeles = {m.group(1).lower(): m.group(0) for m in re.finditer(r'<model name="([^"]+)">.*?</model>', vis, re.S)}
                    defaut = (re.search(r'defaultmodel="([^"]+)"', vis) or [None, ""])[1].lower()
                    pile_0 = defaut if defaut in modeles else next(iter(modeles))
                    pile = [pile_0]
                    vus = set()
                    while pile:
                        n = pile.pop().lower()
                        if n in vus or n not in modeles:
                            continue
                        vus.add(n)
                        pile += re.findall(r'<attach type="ModelRef" name="([^"]+)"', modeles[n])
                        pile += re.findall(r'modelref="([^"]+)"', modeles[n])
                    # modèle principal présent (Commandos invisibles : .ugx jamais repris)
                    corps_ = re.search(r'<asset type="Model">.*?<file>([^<]+)</file>', modeles[pile_0], re.S)
                    if corps_:
                        rel = "art/" + corps_.group(1).replace("\\", "/") + ".ugx"
                        self.assertTrue(index_art.connu(rel.lower()), f"modèle absent : {rel}")
                    tags: dict[str, str] = {}
                    for n in vus:
                        for m in re.finditer(r'<anim type="([^"]+)".*?</anim>', modeles[n], re.S):
                            tags[m.group(1).lower()] = tags.get(m.group(1).lower(), "") + m.group(0)
                    racine_t = ET.fromstring(tac)
                    ordre = [c.tag for c in racine_t]
                    if "Tactic" in ordre:  # armes et actions avant la Tactic qui les cite (Albatros sans attaque)
                        self.assertFalse({"Weapon", "Action"} & set(ordre[ordre.index("Tactic"):]))
                    for w in racine_t.iter("WeaponType"):  # type non défini : aucun dégât (Pélican lance-roquettes)
                        self.assertIn(w.text.strip(), types_armes)
                    for a in racine_t.iter("Action"):
                        if a.findtext("Weapon") and a.findtext("Anim") and not a.findtext("Name", "").startswith(("JumpPack", "Chaff")):  # bond, leurres
                            self.assertIn('type="Attack"', tags.get(a.findtext("Anim").lower(), ""),
                                          f"action {a.findtext('Name')} : animation {a.findtext('Anim')} sans tir")

    def test_chaque_escouade_formable_est_activee(self):
        # Une escouade reste grisée tant qu'une technologie de faction ne l'active pas (Enable sur ProtoSquad).
        racine = Path(__file__).resolve().parents[1] / "modules/forces-speciales"
        conception = json.loads((racine / "conception.json").read_text("utf-8"))
        patch = (racine / "patches/10-batiments.xml").read_text("utf-8")
        for cle, esc in conception["escouades"].items():
            with self.subTest(cle):
                self.assertIn(f'subtype="Enable" relativity="Absolute"><Target type="ProtoSquad">{esc["nom_interne"]}<', patch)

    def test_ia_forme_les_troupes_speciales(self):
        racine = Path(__file__).resolve().parents[1] / "modules/forces-speciales"
        conception = json.loads((racine / "conception.json").read_text("utf-8"))
        ia = (racine / "patches/40-ia.xml").read_text("utf-8")
        batiments = (racine / "patches/10-batiments.xml").read_text("utf-8")
        # le jeu charge SkirmishAI_raw_ (pas skirmishai.triggerscript, compilé et inutilisé)
        self.assertNotIn('target="data/triggerscripts/skirmishai.triggerscript"', ia)
        script = ia.split("Match à mort")[0]
        self.assertIn('target="data/triggerscripts/skirmishai_raw_.triggerscript"', script)
        self.assertEqual(script.count('DBID="60"'), 2)  # TechActivate de corp_ia_unsc et corp_ia_cov
        for cle, esc in conception["escouades"].items():
            with self.subTest(cle):
                forme = esc.get("ia", 1 if esc.get("pop") else 2) > 0
                self.assertEqual(f"<c>{esc['nom_interne']}</c>" in ia, forme)
                if forme:  # commande cachée du bâtiment de base, désactivée pour tous puis rendue à l'IA
                    self.assertIn(f'amount="0" subtype="CommandEnable" commandType="TrainSquad" CommandData="{esc["nom_interne"]}"', batiments)
                    self.assertIn(f'amount="1" subtype="CommandEnable" commandType="TrainSquad" CommandData="{esc["nom_interne"]}"', batiments)
        # l'IA vérifie sa faction (sinon une IA UNSC formait des Brutes au QG) et recherche les améliorations
        self.assertIn("CompareCiv", script)
        self.assertIn('commandType="Research"', batiments)

    def test_cercles_de_selection(self):
        racine = Path(__file__).resolve().parents[1] / "modules/forces-speciales"
        conception = json.loads((racine / "conception.json").read_text("utf-8"))
        icones = (racine / "patches/15-icones.xml").read_text("utf-8")
        for cle, esc in conception["escouades"].items():
            with self.subTest(cle):
                self.assertIn(f'owner="{esc["nom_interne"]}"', icones.split("hud_decal.xml")[1])



class Batiments(unittest.TestCase):
    def test_tourelles_construites(self):
        """Chaque tourelle : objet, modèle et tactiques présents, case du menu de l'emplacement, activation."""
        racine = Path(__file__).resolve().parents[1]
        construit = racine / "build/_t/data/objects.xml"
        if not construit.exists():
            self.skipTest("build/_t absent")
        spec = json.loads((racine / "modules/batiments/conception.json").read_text("utf-8"))
        objets = {o.get("name"): o for o in ET.parse(construit).getroot()}
        techs = (racine / "build/_t/data/techs.xml").read_text("utf-8")
        copies = (racine / "modules/batiments/copies.txt").read_text("utf-8").lower()
        for cle, t in spec["tourelles"].items():
            with self.subTest(cle):
                nom = f"corp_bldg_{cle}_01"
                o = objets[nom]
                # modèle et tactique propres au mod (v0.37.0) ou repris du jeu
                existe = lambda rel: any((racine / d / rel).is_file() for d in ("build/_t", "_vanilla")) or rel.lower() in copies
                self.assertTrue(existe("data/tactics/" + o.findtext("Tactics")))
                self.assertEqual(len(o.findall("Visual")), 1)
                self.assertEqual(o.find("Socket").text, "TurretSocket")
                self.assertTrue(existe("art/" + o.findtext("Visual").replace("\\", "/")))
                empl = "unsc_bldg_turretSocket_01" if t["faction"] == "unsc" else "cov_bldg_turretSocket_01"
                cmds = {(c.get("Position"), c.text) for c in objets[empl].findall("Command")}
                self.assertIn((str(t["position"]), nom), cmds)
                self.assertEqual(len({p for p, _ in cmds}), len(cmds))  # une case par tourelle
                self.assertIn(f'<Target type="ProtoUnit">{nom}</Target>', techs)


class Declencheurs(unittest.TestCase):
    def test_parametres_facultatifs_presents(self):
        """Le jeu plante si un paramètre facultatif manque : il doit pointer vers une variable vide."""
        from hwtools.triggers import Bloc, Signature
        script = Path(tempfile.mkdtemp()) / "s.triggerscript"
        script.write_text('<TriggerScript><TriggerVars><TriggerVar ID="0" Type="Player" /></TriggerVars>'
                          '<Triggers><Trigger ID="0" /></Triggers></TriggerScript>', "utf-8")
        sig = Signature("Effect", "Revealer", 285, 3, {"Owner": (1, False), "LOS": (4, False), "Lifespan": (3, True)},
                        {"CreatedRevealer": (5, True)}, {"Owner": "Player", "LOS": "Float", "Lifespan": "Time",
                                                          "CreatedRevealer": "Object"})
        b = Bloc(script, {"Revealer": sig})
        e = ET.fromstring(b.e("Revealer", Owner=0, LOS=b.v("Float", 10)))
        self.assertEqual(sorted(int(x.get("SigID")) for x in e), [1, 3, 4, 5])
        self.assertEqual(sum('IsNull="true"' in v for v in b.vars), 2)

if __name__ == "__main__":
    unittest.main()


class ScriptIA(unittest.TestCase):
    def test_aucun_identifiant_en_double_dans_le_script_construit(self):
        # Plusieurs modules ajoutent des variables, déclencheurs, conditions et effets au script de l'IA, chacun
        # dans sa plage (marges de Bloc) : un recouvrement ferait pointer un déclencheur vers la variable d'un autre.
        racine = Path(__file__).resolve().parents[1]
        construit = racine / "build/_t/data/triggerscripts/skirmishai_raw_.triggerscript"
        jeu = racine / "_vanilla/data/triggerscripts/skirmishai_raw_.triggerscript"
        if not (construit.exists() and jeu.exists()):
            self.skipTest("build/_t absent")
        r, v = ET.parse(construit).getroot(), ET.parse(jeu).getroot()
        for section in ("TriggerVars", "Triggers"):
            ids = [x.get("ID") for x in r.find(section)]
            self.assertEqual(len(ids), len(set(ids)), section)
        for balise in ("Condition", "Effect"):  # le jeu a déjà des doublons : seuls les ajouts sont vérifiés
            maxi = max(int(x.get("ID")) for x in v.iter(balise))
            ids = [x.get("ID") for x in r.iter(balise) if int(x.get("ID")) > maxi]
            self.assertEqual(len(ids), len(set(ids)), balise)
