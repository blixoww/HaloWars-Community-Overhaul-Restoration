# HALO WARS — Community Overhaul & Restoration Project
### Plan directeur et suivi d'avancement

Ce document est la **source de vérité** de l'avancement. Il est tenu à jour à chaque session.
Le **cahier des charges** est [projet mod Halo Wars.md](projet%20mod%20Halo%20Wars.md), à la racine du projet.
Chaque point du cahier des charges correspond à au moins une tâche (voir la table de correspondance en fin de document).

**Statuts :** ✅ fait · 🧪 fait, à tester en jeu · 🔧 en cours · ⬜ à faire · ❓ faisabilité à établir · ⛔ abandonné

---

## Principes d'architecture

1. **Aucun fichier de Microsoft dans le mod.** Le mod est distribué sous forme de patchs et de contenu original. L'installeur le reconstruit sur la machine du joueur à partir de *sa* copie du jeu (et de *sa* copie de MCC pour les musiques).
2. **Modulaire (§11).** Une fonctionnalité = un module (`modules/<id>/`). Les modules modifient les XML par opérations de patch, pas par copies entières. Toute modification de gameplay est activable, désactivable ou réglable.
3. **Trois expériences (§11)**, sous forme de listes de modules :
   - **Classique+** : proche de l'original, simplement enrichi ;
   - **Étendue** : unités, contenus et possibilités en plus ;
   - **Remaniée** : nouvelles mécaniques et règles stratégiques.
4. **Priorité au contenu existant et à la compréhension du moteur (§11)**, sans exclure les modifications du moteur (phase 10).
5. Chargement officiel du jeu via `%LOCALAPPDATA%\Halo Wars\ModManifest.txt`, et outillage maison en Python porté de sources ouvertes (KSoft.Phoenix, MIT).

---

## Phase 0 — Fondations : outillage et connaissance du jeu

| ID | Tâche | Statut | Notes |
|---|---|---|---|
| F-01 | Structure du projet, dépôt git, environnement Python | ✅ | |
| F-02 | Lecteur `.era` (déchiffrement PhxTEA, ECF, flux compressés) | ✅ | `tools/hwtools/era.py` |
| F-03 | Convertisseur XMB → XML | ✅ | `tools/hwtools/xmb.py` : PC (64 bits) et Xbox 360 (32 bits) |
| F-04 | Extraction complète du jeu vers `_vanilla/` | ✅ | `tools/extract.py` : 13 732 fichiers, 0 erreur |
| F-05 | Inventaire des données (objets, escouades, technologies, leaders) | ✅ | `tools/inventory.py` → `docs/inventaire.md` |
| F-06 | Inventaire du contenu inutilisé | 🔧 | Unités et bâtiments : faits. Reste : icônes et chaînes orphelines, capacités et pouvoirs |
| F-07 | Documentation des formats | 🔧 | ERA et XMB faits ; reste UGX, UAX, SCN, gfx, Wwise, DDX, PFX, LGT |
| F-08 | XML → XMB et reconstruction `.era` | ⬜ | Seulement si les fichiers libres ne suffisent pas |
| F-09 | Mode développeur : lancement avec le mod, journaux, plantages | ⬜ | |
| F-10 | Évaluer les outils communautaires (Cutter, Forge, StumpyTriggerscripter, Wwise-Unpacker, JPEXS) | ⬜ | |
| F-11 | Prise en compte des fichiers `*_update.xml` du jeu dans les outils | ⬜ | Aujourd'hui seulement des entrées « Capture du drapeau » |

## Phase 1 — Système de mod et installation (§11)

| ID | Tâche | Statut | Notes |
|---|---|---|---|
| M-01 | Format de module `module.json` (dépendances, incompatibilités, éditions, réglages) | ✅ | `tools/hwtools/modules.py`, `editions/*.json` |
| M-02 | Moteur de patch XML (ajouter, modifier, supprimer, ciblage XPath) | ✅ | `tools/hwtools/patch.py` : Add/Set/Remove/Replace/Copy, casse ignorée, réglages `{{x}}` et conditions `si=` ; 18 tests unitaires OK |
| M-03 | Compilateur : jeu d'origine + modules → `build/<édition>/` | ✅ | `tools/build.py` ; n'écrit que les fichiers modifiés ou ajoutés |
| M-04 | Validateur de références croisées (objet, escouade, technologie, icône, chaîne) | 🔧 | `tools/validate.py` : commandes, escouades, effets de tech, chaînes. Reste : icônes, tactics, pouvoirs, capacités |
| M-05 | Installeur : Steam et Microsoft Store, compilation locale, ModManifest (avec sauvegarde) | ✅ Steam | `dist/HaloWars-CORP-Installateur-<version>.exe` (24 Mo ; fenêtre, plus un mode ligne de commande `--installer`, `--desinstaller`, `--etat`). Détection Steam automatique. Le mod est compilé en ~1 s **directement depuis les .era du joueur** (`hwtools/source.py`, lecture sélective). Rien n'est écrit dans le dossier du jeu ; le mod va dans `%LOCALAPPDATA%\HaloWars-CORP`. Microsoft Store : ⬜ (chemins à relever) |
| M-05b | **Build automatique** : `construire.bat` → tests, génération des modules, compilation et validation des 3 éditions, empaquetage de l'installeur | ✅ | `tools/package.py` ; s'arrête à la première erreur |
| M-05c | **Installation manuelle** : dossier du mod à placer où l'on veut, puis chemin à écrire dans ModManifest | ✅ | Bouton « Exporter (installation manuelle)… » (chemin copié dans le presse-papiers), `--exporter <dossier>`, `tools/install.py export`. Le build produit aussi `dist/installation-manuelle/HaloWars-CORP-<édition>/` avec un LISEZ-MOI. Ces dossiers contiennent des fichiers dérivés du jeu : usage personnel, on publie l'installeur |
| M-06 | Choix de l'expérience (Classique+, Étendue, Remaniée) et des modules optionnels | ✅ | Boutons d'expérience, cases par module et bouton « Réglages… » : cases, nombres bornés, couleurs. Valeurs vérifiées avant d'être acceptées ; **14/12/2026 (choix de l'utilisateur)** : une seule édition, la **Remaniée** (Classique+ et Étendue retirées ; leurs noms restent acceptés comme alias). La personnalisation passe par les cases des modules |
| M-07 | Désinstallation propre | ✅ | ModManifest rétabli à l'octet près (vide, autre mod, ou retiré s'il n'existait pas) ; dossier du mod supprimé. Vérifié par empreinte avant/après |
| M-08 | Mise à jour automatique | ⬜ | Réinstaller une nouvelle version garde déjà le ModManifest d'origine |
| M-09 | Textes localisés (FR et EN au minimum) pour tout ajout | 🔧 | `modules/<id>/textes.json` injecté dans les 13 tables de langue (repli sur l'anglais). Identifiants du mod : **60000 et plus** (0 à 59999 réservés par le jeu) |
| M-10 | **Test : `update="true"` permet-il d'ajouter ou de modifier une entrée sans remplacer le fichier entier ?** | ⬜ | Décisif pour M-02 |
| M-11 | **Test : un bâtiment peut-il changer de menu par recherche, et revenir en arrière ?** | 🔧 | Le jeu le fait déjà : les tourelles UNSC changent de type et reviennent (`TransformUnit` + `UniqueProtoUnitInstance`). Prototype prêt : T-05 |
| M-12 | Greffer la logique du mod au script par joueur des modes de jeu (`gamemodes.xml` → `SkirmishPlayer.triggerscript`) sans perdre la logique d'origine | ⬜ | Plus nécessaire au sous-menu (S1 se fait uniquement par les données) ; reste utile aux modes de jeu (J-02) |

## Phase 2 — Restauration du contenu (§5)

Proposition détaillée : [docs/integration-troupes.md](docs/integration-troupes.md). Liste complète et coûts : [docs/troupes.md](docs/troupes.md).

| ID | Tâche | Cahier | Statut | Notes |
|---|---|---|---|---|
| R-01 | Élites Needler (2 Élites, boucliers, Needlers) en escarmouche | §5.1 (exemple) | 🔧 | Sous-menu de la caserne Covenant, exclusif à l'Arbiter, 125 (`corp_inf_needlerElites_01`). **À tester en jeu (T-03)** |
| R-02 | Variantes d'infanterie UNSC et Covenant | §5.1 | ⬜ | Horde de Grognards, Rapaces tireurs d'élite, Spartans nommés ; **v0.18.0** : Lance d'Élite (escouade `cov_inf_needlerGrunt_01` du jeu, référencée nulle part : Élite + 3 Grognards à Needler), caserne Covenant emplacement 3, tous leaders. Le générateur gère les escouades à plusieurs unités (une copie par unité). NB : `cov_inf_grunt_02/03`, `cov_inf_bruteGrunt_0x`, `unsc_inf_marine_02/03` ne sont pas inutilisées (formes améliorées des escouades de base) ; **v0.19.0** : menu **Soutien** du QG (3 niveaux de base, les deux factions ; bouton en case 3 à la place de VERROUILLER, reporté en case 4 du sous-menu) : Warthog Spartan, Tireurs d'élite (3 tireurs rebelles) pour l'UNSC ; Levée de Grognards (6, coût 75), Rapaces à Needler (4) pour les Covenants. Textes du module déplacés en 61001+ (60001-60199 dépassé) ; **v0.19.4** : **Police d'Arcadia** (menu Soutien du QG, à la place des Warthogs) : troupe de début de partie demandée par l'utilisateur, 4 policiers (450 PV, pistolet 9 DPS portée 28, vitesse 11, population 0,25 chacun), capture ajoutée (animation Idle : le modèle n'a pas Build), coût 75, 10 s ; **v0.21.1** : Police d'Arcadia **retirée** à la demande (menu Soutien de l'UNSC : seulement les Tireurs d'élite) |
| R-03 | Unités exclusives aux missions | §5.1 | 🔧 | Faits (à tester) : Rhino plasma (×2), Forge en Warthog, Anders, Spartans Alice, Douglas et Jérôme, Pélican, Esprit. Module `forces-speciales` ; **modèles absents de l'escarmouche** (le Rhino était invisible : modèle seulement dans PHXscn06/07.era ; Anders, Forge, animations de Douglas et des Rapaces aussi) : `tools/art_deps.py` suit les dépendances réelles (.vis → .ugx/.uax/.pfx, .ugx → .ddx), le générateur écrit `copies.txt` (91 fichiers), l'installeur les recopie depuis les archives du joueur ; **v0.18.0** : Moniteurs (`cov_air_monitor_01`, ×2, 1 500 PV, pop. 1, icône des Sentinelles), usine légère Covenant emplacement 2. Caserne UNSC pleine (3 emplacements par leader occupés) : tireurs rebelles et ASCO + médecin en attente d'un emplacement ; **v0.19.0** : Warthog Spartan (`cpgn_scn10_warthog_01`, Spartans à bord : 6 500 PV, mitrailleuse 150, missiles sol-sol et sol-air 70, portée 55), menu Soutien du QG ; **v0.19.1** : Warthog Spartan retiré (choix de l'utilisateur). **Troupes bloquées dans le bâtiment** (Rhino, tireurs d'élite, et par la même cause milice et Anders) : un bâtiment UNSC fait sortir l'unité par l'animation `anim0` de la naissance (Train) ; les modèles de créatures et de campagne ne l'ont pas → naissance au point de sortie (`spawnpoint` = `endPoint`, sans animation), automatique dans le générateur, test de non-régression ; **v0.22.0** : Pélican et Esprit (transports sans arme, « ne servent à rien ») remplacés par le **Pélican de combat** et l'**Esprit armé** d'All The Units (R-20) |
| R-04 | Bâtiments de campagne, et rendre certaines structures constructibles | §5.2 | ⬜ | Mégatourelle, tourelles Spectre, boucliers, murs d'énergie |
| R-05 | Capacités exclusives à la campagne | §5.3 | ⬜ | Inventaire des capacités à faire (F-06) |
| R-06 | Variantes de véhicules | §5.1 | 🔧 | Trois variantes jamais utilisées (modèles dans les archives), devenues des troupes spéciales à statistiques et tactiques propres (`forces-speciales`, options `unite_source` et `tactiques` du générateur). **Éléphant d'assaut** (`unsc_veh_elephant_02`, Cutter, dépôt emplacement 3, 600 + 2 énergie) : 13 000 PV, mitrailleuses 80 DPS portée 60, canon de déploiement 500 DPS portée 75. **Warthog de reconnaissance** (`unsc_veh_warthogLCE_01`, tous leaders UNSC, dépôt emplacement 2, 300 + 1) : canon Gauss et lance-grenades d'emblée, vision 100, 3 000 PV. **Wraith de siège** (`cov_veh_wraithLCE_01`, tous leaders Covenant, usine lourde emplacement 1, 450 + 2) : mortier portée 90 et 150 DPS, vision 70, 9 500 PV. Module `apparences` retiré à la demande. **À tester (T-17)** ; **v0.16.0** : Escarmoucheurs (Rapaces needler) remplacés par l'ESSAIM DE GROGNARDS (8 Grognards, `cov_inf_gruntHorde_01` de la campagne, Arbiter) ; troupes aux tactiques de campagne/créatures : actions et règles de l'ascenseur gravitationnel covenant (HotDropPickup) et des téléporteurs Forerunner ajoutées (Élites needler bloqués) ; troupes covenantes copiées de créatures : types Covenant et CanBeProtected ; **v0.17.0** : match à mort : améliorations des troupes du mod données au départ (deathmatchplayer, déclencheurs 9 et 14) ; renfort général réglable (`renfort_pv` 1,2 : PV et boucliers ; `renfort_degats` 1,15) ; **v0.19.1** : Warthog de reconnaissance déplacé dans le menu Soutien du QG ; modèle propre (`files/art/.../corp_warthogReco_01.vis`, généré) où tourelle, canon Gauss, mitrailleur et grenadier sont visibles d'office (dans le jeu, ils n'apparaissent qu'avec les améliorations du Warthog) ; **v0.19.2** : reconnaissance rendu au dépôt (emplacement 2). **Warthog de transport** (menu Soutien du QG) : le Warthog à banquettes de Halo 3 n'existe pas dans les fichiers ; approximation choisie par l'utilisateur : modèle généré sans tourelle, passager (`Bone Sniper`) et marine à l'emplacement du mitrailleur (`bone_turret_01`), pilote intégré ; fusils (mitrailleuse 50 DPS, portée 35, visée par `PassengerTurret`), 2 800 PV, coût 125. Rendu des marines à vérifier en jeu ; **v0.19.3** : Warthog de reconnaissance et Warthog de transport **retirés** à la demande de l'utilisateur (15/12/2026) |
| R-07 | Unités prévues mais absentes du jeu final (Albatross…) | §5.1 | 🔧 | **v0.21.0** : **Albatros** (base aérienne, emplacement 3) : l'objet du jeu n'avait ni escouade ni tactiques (modèle avec la seule animation Idle) ; escouade du Hornet, modèle de l'Albatross, vaisseau de soutien sans arme qui répare automatiquement les unités alliées (action RepairOther de l'Ingénieur, portée 8, sans rayon covenant), 3 500 PV, vitesse 13, population 2, coût 300 + 2 ; améliorations dont « Équipes de maintenance » (WorkRate +30 %, effets de tech ciblant une action). Restent : Cougar, Falcon, Mongoose… (modèles absents) ; **v0.22.0** : Albatros **armé** (retour de l'utilisateur : il réparait mais n'attaquait pas) : modèle généré `corp_albatros_01.vis` avec une animation de tir (balises Attack sur bone_FX01-04), 4 mitrailleuses 60 DPS portée 35 ; améliorations de combat |
| R-08 | **Intégration aux menus** : conception retenue le 13/12 = sous-menu « Forces spéciales » propre à chaque bâtiment ; base inchangée ; unité exclusive de chaque leader dans le bâtiment approprié | §5.1, §6.3 | ✅ | Conception ; mise en œuvre : R-18, R-19 |
| R-09 | **Coûts équilibrés** des troupes ajoutées | §6.4 | 🔧 | Modèle √(PV × DPS), R² = 0,83 sur 31 escouades. Reste : types d'armure, portée, capacités |
| R-10 | Bâtiments-catégories (emplacements 0 et 4 du menu de construction) | §6.1, §6.3 | ⬜ | Laissé de côté au profit des sous-menus ; reste disponible pour de nouveaux bâtiments (G-04) |
| R-11 | Limiter un héros à un exemplaire | §5.1 | 🔧 | Catégories de population `CorpHeros`, `CorpAlice`, `CorpDouglas` (`gamedata.xml`), plafond 1 chez les leaders UNSC (`leaders.xml`) ; Rhino plafonné à 2. **À tester (T-07)** |
| R-18 | **Sous-menu « Forces spéciales »** à l'emplacement 0 des bâtiments de production, **bâtiment par bâtiment** : troupes en 1 à 3, leurs améliorations en 5 à 7, « Retour » en 0 | §5.1, §6.3 | 🔧 | **Fait pour 5 bâtiments** (caserne, dépôt et base aérienne UNSC ; caserne et usine légère Covenant), généré depuis `modules/forces-speciales/conception.json` (`tools/gen_forces_speciales.py`). Usine lourde Covenant : en attente de contenu. **À tester (T-05)** |
| R-19 | **Unités exclusives par leader**, dans le sous-menu du bâtiment approprié (la base n'est pas modifiée) | §5.1, §6.3 | 🔧 | Deux par leader : Cutter = Jérôme (caserne) + Spartan Oméga (base aérienne, héros) ; Anders = Anders (caserne) + 2 Sentinelles forerunner (base aérienne) ; Forge = Forge en Warthog (dépôt) + Milice coloniale (caserne) ; Arbiter = Élites Needler + Escarmoucheurs (rapaces needler) ; Chef Brute = Horde + Meute de Grognards needler ; Prophète = Rapaces tireurs + Phalange de rapaces (caserne Covenant). Copies nettoyées par le générateur : type Creep et drapeaux Rebel / Forerunner / formation instantanée retirés, laisse ≥ 15 (laisse 0 = l'escouade ne va pas au contact), nom de l'unité. Rapaces tireurs refaits depuis le rapace tireur des créatures (celui de la campagne était inachevé : sans bouclier, laisse 0, tir sans dégâts). **À tester (T-06)** ; **v0.22.0** : Spartan Oméga **retiré** à la demande (les Spartans sont déjà à la caserne) ; Sentinelles d'Anders déplacées au menu Soutien du QG (emplacement 3) |
| R-20 | Chaînes d'amélioration (3 niveaux) des nouvelles troupes | §6.3 | 🔧 | **Faites** : 33 améliorations (3 par troupe) aux emplacements 5 à 7 des sous-menus, chaînées par prérequis, réservées au bon leader pour les unités exclusives. Effets du jeu : dégâts, PV, boucliers, vitesse, recharge des boucliers. Chaque troupe a sa propre unité, donc ses améliorations ne touchent qu'elle. **À tester (T-08)** |
| R-12 | Objets et éléments interactifs de la campagne | §5.2 | ⬜ | |
| R-13 | Variantes de bâtiments et d'améliorations | §5.2 | ⬜ | |
| R-14 | Mécaniques abandonnées ou inutilisées présentes dans les fichiers | §5.3 | ❓ | |
| R-15 | Fonctionnalités des démos E3 2007 et 2008 | §5.3, §10 | ❓ | Annexe A |
| R-16 | Module « Mercenaires » : rebelles, pirates, Grunts rebelles recrutables par contrôle de leur base | §5.1, §6.2 | ⬜ | |
| R-21 | **Troupes reprises du mod All The Units** (demande de l'utilisateur, 15/12/2026) | §5.1 | 🔧 | `tools/import_atu.py` lit l'archive du mod (Documents) et reprend, pour les escouades de `atu/selection.json`, tout ce que le jeu n'a pas : objets, escouades, tactiques, modèles, animations, effets et **textures** (suivis dans les .vis/.pfx/.ugx) ; un fichier du mod qui remplace un fichier du jeu n'est jamais repris (le jeu reste intact), sauf le modèle d'une unité coupée que le mod complète (repris sous `atu_…`). **v0.22.0** (7 troupes, statistiques du mod divisées par 2 environ) : Pélican de combat (base aérienne 1), Falcon (base aérienne 2), ODST (QG UNSC, Soutien 1), Esprit armé (Sommet 1), Spectre et Revenant (usine lourde 2-3), Élites Rangers (QG Covenant, Soutien 3). **v0.23.0** (demande du 15/12 : « reprends une grosse partie d'All The Units ») : **37 troupes du mod**, avec ses statistiques (sauf Général Élite : coût 250 + 1), remplacent la plupart de mes troupes (bugguées ou mal équilibrées selon l'utilisateur) ; gardées : Élites Needler (Arbiter), Horde (Brute), Alice, Douglas, Jérôme (désormais pour tous les leaders), Albatros. **Sous-menus à 6 troupes** (1-3, 5-7) ; case 4 = page des améliorations (double `_fa` : retour en 0, chaque amélioration à la case de sa troupe, Détruire / VERROUILLER en 4). Caserne UNSC : Alice, Douglas, Jérôme, Tireurs d'élite, Marine lance-roquettes, Grenadier ; dépôt : **Warthogs LCE, Gauss, lance-missiles**, Scorpion lourd, Badger ; base aérienne : Falcon, Pélican d'assaut, Albatros, Hawk lance-roquettes, Pélican lance-roquettes, Vulture Mjolnir ; QG (Soutien) : **Warthog de transport** (3 marines à l'arrière), ODST, Commandos, Mécha d'assaut, Marines à pompe. Caserne Covenant : Élites Needler / Horde, Grognard Fuel Rod, Escouade de Rapaces, Lance de Grognards, Rangers, Général Élite ; usine légère : Banshee du Temple, Ghosts Needler, Brute, Grognard ; usine lourde : Spectre, Revenant, Prowler, Wraith anti-aérien, Shadow, Wraith lourd ; QG (Soutien) : Brute et Élite Fuel Rod, Escouade de Brutes, Brutes à réacteur. **Icônes** : images personnalisées d'All The Units (`atu/icones.json`, textures reprises) ou de la troupe d'origine, ajoutées à `hud_menu_unsc/cov.xml` (bouton, portrait, améliorations ; patch `15-icones.xml`). **Tirs vérifiés** : nouveau test `test_chaque_troupe_est_selectionnable_et_tire` (sélection Unit, modèle et tactiques présents, chaque action d'arme joue une animation à balise Attack) ; bugs du mod corrigés : carabine des Rangers, Fuel Rod des Brutes (attaque sautée), tourelle améliorée du Spectre, laser du Hawk ; écartés : Grognards Ultra (Needler sans animation), Puma (modèle absent), Spirit, Médecin, drone (non sélectionnable). Manques connus : conducteur du Warthog de transport, quelques pièces d'armure Brute (modèles absents du mod). À tester en jeu ; **v0.23.1** (retours de test) : types d'arme cités par ATU sans définition (20, dont ceux des roquettes du Pélican) → type du jeu équivalent à l'import ; armes et actions ajoutées placées avant la Tactic (Albatros sans attaque, actions de téléporteur) ; Albatros à FlightLevel 0 comme l'objet du jeu (disparition selon l'angle, à confirmer) ; marines du Warthog de transport fixés aux sièges de la tourelle (définis mais jamais attachés, donc ni visibles ni tireurs) ; tourelle à plasma du Wraith anti-aérien attachée (même défaut) ; tirs du Mécha depuis le bon bras (os gauche/droit échangés dans les balises) ; infanterie du menu Soutien UNSC (ODST, Commandos, Marines à pompe) en sortie directe (leur Train, calé sur la caserne, les menait dans les murs du QG) ; type Rebel retiré des copies ; Badger retiré. Test étendu : pièces réellement attachées, types d'arme définis, ordre des tactiques. Sélection générale immobile et Warthog de départ qui n'attaque pas : probablement l'ODST coincé dans le QG (le groupe ne trouvait pas de chemin) — à revérifier ; **v0.23.2** : l'import s'arrêtait au premier fichier d'un nom (.vis homonyme) → modèles jamais repris : Commandos invisibles, corps des Brutes (brute_noarmor/brute_minor) absents (« dans le sol ») ; textures citées avec « / » dans les .ugx (Falcon : présentes seulement dans l'archive d'Anders) reprises, aussi dans art_deps ; Albatros refait sur les tactiques du Hornet (roquettes 120 + mitrailleuses 90, sans points d'arme absents du modèle, moteurs pivotants retirés), réparation 0,3, 6 000 PV, vitesse 18 ; Pélican d'assaut : laser 260, mitrailleuse 240, 20 000 PV. Test : modèle principal présent. Élites Needler (Arbiter) et Horde (Chef Brute) vérifiées : case 1 de la caserne Covenant ; **v0.23.3** : textures citées sans séparateur initial dans les .ugx d'ATU (marines du Falcon blancs) → renommées « /chemin » à longueur égale et recopiées ; cercle de sélection au sol (`unitselection`, image de hud_decal) pour toutes les troupes ajoutées (clé « selection » de la conception) ; Albatros : mitrailleuse en tir secondaire (SecondaryTurretAttack) sur les modèles d'armes du Hornet attachés avec leurs points d'arme, comme le Hornet et le Pélican d'ATU (avant : deux RangedAttack, seules les roquettes tiraient, une salve / 6 s) ; roquettes toutes les 3 s, mitrailleuse 100 ; animations de déplacement. Disparition de l'Albatros : cause non identifiée (boîte englobante du modèle saine) |
| R-17 | Faune et créatures neutres | §2.3, §5.1 | ❓ | |

## Phase 3 — Gameplay, économie, escarmouche (§4, §6)

| ID | Tâche | Cahier | Statut | Notes |
|---|---|---|---|---|
| G-01 | Réglages : ressources de départ, génération, vitesses de construction, de production et de recherche, population, coûts | §4.2 | 🔧 | **Module `regles-partie`** : ravitaillement de départ, vitesse de génération (cadence des plateformes), vitesses de construction, production et recherche, population (départ, maximum, bonus), coûts des unités, bâtiments et améliorations. Neutre par défaut : rien n'est modifié tant qu'on ne règle rien. Réglable dans l'installeur. S'applique aussi à la campagne. **À tester (T-09)**. Réglage depuis le menu du jeu : U-01 |
| G-02 | Couleur de l'armée du joueur et de chaque IA | §4.1 | 🔧 | **Dans le salon** : ligne « Couleur : … » du menu PARAMÈTRES JOUEUR de chaque emplacement ; seulement les couleurs de la faction (UNSC : palettes 1-6, 14 ; Covenant : 7-12, 14 ; la 13, bordeaux, est celle des rebelles et créatures : jamais proposée) ; jamais deux joueurs de la même couleur dans une partie (choix appliqués d'abord, puis les joueurs « d'origine » reçoivent une couleur libre de leur faction, jamais la 13) ; pastille sur l'emplacement ; appliqué à la création des joueurs (DLL native, `docs/natif.md`). Panneau F10 et module de données `couleurs` retirés à la demande de l'utilisateur. **À tester (T-10)** ; **v0.16.0** : joueurs hors salon (rebelles de la carte) : couleur du scénario jamais modifiée, et réservée |
| G-03 | Nouvelles unités, variantes et spécialisations | §6.3 | ⬜ | |
| G-04 | Nouveaux bâtiments, spécialisations, défenses de base | §6.1 | ⬜ | Bâtiments-catégories (R-10) |
| G-05 | Économie : nouvelles ressources, entretien, contrôle de zones, revenus selon le développement de la base | §6.2 | ⬜ | Modules optionnels et réglables |
| G-06 | Équilibrage : statistiques, coûts, rapports de force, compositions | §6.4 | ⬜ | S'appuie sur R-09 ; `damagetypes.xml` pour les rapports de force |
| G-07 | Assouplir les restrictions de construction, alternatives aux emplacements prédéfinis | §6.1 | ❓ | Voir E-03 |
| G-08 | Sauvegarder les configurations personnalisées | §4.1 | ✅ | Installeur : « Enregistrer… » et « Charger… » (expérience, modules et réglages en JSON, dans `%APPDATA%\HaloWars-CORP\configurations`, conservés après désinstallation). La dernière configuration installée est reprise au lancement |
| G-09 | Difficulté et comportement de l'IA réglables | §4.2 | 🔧 | **Dans le salon**, menu de chaque IA (DLL, `native/src/ia.cpp`) : « Niveau » (d'origine, Légendaire + 1,33, Légendaire ++ 1,67, Cauchemar 2 : difficulté du joueur `+0x308`, les courbes du jeu vont jusqu'à 2), « Économie » (courbes EconMultiplier et DeathMatchMultiplier de cette IA) et « Combat » (DamageGiven ×, DamageTaken ÷), ×0,5 à ×3. Chaque IA charge sa copie de `aidifficultysettings.xml` à sa création (`0x14E220`). Le module d'installeur `difficulte-ia` (v0.8.0) est retiré au profit du salon. **À tester (T-12)** |
| G-10 | Conditions de victoire réglables | §4.2 | 🔧 | **Module `conditions-victoire`** : nouveaux modes de `gamemodes.xml`, choisis dans le salon comme Standard (le salon énumère tous les modes, 19 au plus, `0xD7540`). ANÉANTISSEMENT = guerre d'usure (60 renforts par joueur, chaque escouade militaire disparue en coûte un, compteur en haut de l'écran, à zéro défaite). ROI DE LA COLLINE dynamique : zones successives (au centre de la carte = moyenne des bases de départ, première après 3 min ; cycle zone centrale ≤ 0,15 R, zone décalée ≤ 0,45 R, sa symétrique ; R = distance du centre aux bases de l'équipe 1 ; tirage `RandomLocation` praticable par un Scorpion, obstacles compris ; rejeté s'il y a une base de départ à moins de 0,55 R, 15 tirages puis repli au centre. Les emplacements de base, essayés en v0.12.2, plaçaient la 1re zone à côté d'une base ennemie : simulation sur les 18 cartes, `.scn`, 1v1 100 % de tirages valides, Exile 3v3 14 %), annoncées 10 s avant (flèche, icône grise sur la minicarte, zone révélée), actives 90 s, puis 30 s sans zone ; l'équipe seule dans la zone marque 3 pts/s, 2 au-delà de 30 points pris dans cette zone, 1 au-delà de 75 (une zone dominée rapporte moins) ; victoire à 400 ; icône colorée selon l'état (libre, équipe 1, équipe 2, contestée) ; balise grise discrète permanente sur la minicarte (`corp_colline_balise`) : zone en cours, ou prochaine zone pendant les pauses (lieu choisi dès la fermeture de la précédente) ; score en direct : barre de l'Épreuve de force (`TowSetScore`, écart comme ce mode) + scores, objectif et état de la zone en haut de l'écran ; chronos « PROCHAINE ZONE » / « FIN DE LA ZONE ». Scripts dérivés de ceux de l'escarmouche (`<Patch source=…>`) + déclencheurs générés par `tools/gen_modes.py` (`hwtools/triggers.py`). **IA** (ajouts à `skirmishai.triggerscript`) : reconnaît le mode à ses marqueurs (`corp_colline_marqueur`, `corp_usure_marqueur`) pendant la première minute ; colline : toutes les 10 s, s'il y a une zone (annoncée ou active), mission du décideur sur la zone si elle est vide ou ennemie (toutes les 40 s si son camp la tient), par le mécanisme du mode drapeau (`SpecialMission` = « CreateMissionAtLocation ») ; usure : attaques deux fois moins pressées (`DecreasePerSecond` × 0,5). **À tester (T-13, T-15)** ; **v0.15.3** : balise de minicarte enfin permanente — comme la capture du drapeau du jeu (capflagworld), petits révélateurs (10 m) de chaque joueur sous la balise, sinon le brouillard la cachait ; drapeau moteur `AlwaysVisibleOnMinimap` sur balise, icône et flèche |
| G-11 | Disponibilité de certaines unités et capacités réglable | §4.2 | 🔧 | Unités : Scarab, Spartans, Vautour, héros Covenant (`regles-partie`) et chaque troupe spéciale (`forces-speciales`). Capacités et pouvoirs des leaders : ⬜ |
| G-12 | Nouvelles capacités et améliorations | §6.3 | ⬜ | |
| G-13 | Rééquilibrer les capacités des commandants | §6.4 | ⬜ | |

## Phase 4 — Modes de jeu (§8)

| ID | Tâche | Statut | Notes |
|---|---|---|---|
| J-01 | Structure des triggerscripts et des modes existants (CapFlag, ScoreRace, WaveAttack) | 🔧 | Format compris (variables, déclencheurs, conditions et effets avec SigID) ; **catalogue de 637 signatures** : `tools/trigger_catalog.py` → `docs/triggers-catalogue.md` / `.json`. Reste : analyse des modes existants |
| J-02 | Générateur de triggerscripts en Python | ⬜ | S'appuie sur le catalogue (signatures réelles uniquement) |
| J-03 | Domination | ⬜ | |
| J-05 | Survie | ⬜ | |
| J-06 | Conquête | ⬜ | |
| J-07 | Annihilation | ⬜ | |
| J-08 | Guerre totale | ⬜ | |
| J-09 | Scénarios personnalisés (conditions de victoire, objectifs, paramètres) | ⬜ | |

## Phase 5 — Intelligence artificielle (§3)

| ID | Tâche | Cahier | Statut |
|---|---|---|---|
| A-01 | Cartographier l'IA (`.ai`, `.tactics`, `aidata`, scripts `skirmishai`) | §3 | 🔧 | `aidata/*trainlists.ai` : listes de production (escouade, nombre visé) ; `*buildlists.ai` : constructions ; `aidifficultysettings.xml` : courbes selon la difficulté. Script `triggerscripts/skirmishai.triggerscript` (2,3 Mo, effets identifiés par DBID ; noms dans `skirmishai_raw_`) : variable 7 = joueur de l'IA, déclencheur 20 = démarrage, `TechActivate` = DBID 60. Variables numérotées sans trou |
| A-02 | Adapter les unités à celles de l'adversaire (anti-infanterie, anti-véhicule, anti-aérien) | §3.1, §3.2 | 🔧 | **Module `ia-tactique`**. L'IA d'origine a un système de contre-unités (`skirmishai`, déclencheurs 3019 à 3055 du script compilé) : analyse des escouades ennemies et alliées connues (`AIAnalyzeKBSquadList`), six composantes (CVLight infanterie, CVMedium véhicules, CVLightArmored, CVMediumAir, CVHeavy, CVBuilding), besoin = composante ennemie × `CntFinalMultiplier` (2 × `CntPercentCounter` × liste × stratégie) si l'équipe n'en a pas assez ; chaque escouade formable est notée (valeur contre ce besoin ÷ coût et population), la meilleure est commandée (20 au plus). Bridé : actif seulement après 300 s (déclencheur 1969), analyse toutes les 150 s en Facile et Normal (`CntCounterCalculationRate`), **erreur d'origine** (effet 9604 du déclencheur 3029 : la 6e composante lit CVStarsHeavy au lieu de CVStarsLightArmored). Corrigé : erreur, délai 120 s, analyse toutes les 45 s en Normal, 8 s et réponse 1,4 au niveau Cauchemar (courbes prolongées jusqu'à 2). Spartans, Warthogs et Cyclopes exclus des contre-unités par le jeu (`NotValidCounter`). **À tester (T-16)** ; **v0.17.0** : patch reporté sur SkirmishAI_raw_ (déclencheur 3030, effet 9605 → variable 26097 ; délai : variable 27600) |
| A-03 | Attaques, défenses, contre-attaques, attaques coordonnées | §3.1, §3.2 | 🔧 | **v0.24.0, module `ia-tactique` (`30-attaques.xml`)**. Décideur d'origine : mission lancée quand la meilleure cible atteint MinimumToLaunch (var. 1371), remis à 0,5 à chaque mission (décl. 2190) et baissant de 0,003/s (var. 1376) ; étapes de mission (AIWrapperModifyParms) avec MinRalliedPercent 0,5 (ralliement 2192 : var. 17336, assaut 2197 : 17355, défense 2193 : 17317) ; 4 escouades minimum pour toute mission (2155, défenses comprises : non modifié). Fait : ralliement 0,8 avant d'attaquer et 0,7 avant l'assaut, défense à 0,25, seuil −0,0045/s, **riposte** : une mission de défense (décl. 1378, après la remise à 0,5 dans la chaîne 2154 → 2190 → … → 1378) met le seuil à 0,15. Tout réglable. Test : identifiants des variables vérifiés contre le script du jeu. **À tester (T-16)**. **v0.25.0 — coordination** (`tools/gen_ia_tactique.py` → `40-coordination.xml`) : le jeu ne coordonne pas ses IA alliées (échanges avec un allié humain seulement) ; toutes les 30 s, une IA qui a un allié en jeu multiplie (×2) la valeur des cibles du premier adversaire en jeu hors créatures (AISetPlayerAssetModifier, comme l'attaque éclair du décl. 2518) : même liste, même ordre → même cible pour toute l'équipe ; rien en chacun pour soi. Reste : retraite (MinRetreatRatio 0,5) |
| A-04 | Gestion des ressources et développement des bases | §3.1 | ⬜ |
| A-05 | L'IA utilise chaque unité restaurée ou ajoutée | §3, §5 | 🔧 | Troupes spéciales : commande cachée sur le bâtiment de base (CommandEnable 0 pour tous), rendue à l'IA par `corp_ia_unsc` / `corp_ia_cov` activées au démarrage de son script ; ajoutées en fin de chaque liste de production de sa faction (héros 1, autres 2, transports 0) ; troupes de leader activées seulement avec ce leader. **À tester (T-11)** ; **revérifié (v0.15.1)** : les 18 troupes non-transport ont escouade, commande cachée, activation (leader ou base) et activation IA ; l'IA commande la première ligne non satisfaite de sa liste et repart du début avec des quantités multipliées : en fin de liste, nos troupes n'étaient presque jamais formées → lignes insérées au milieu de chaque liste (15 UNSC, 7 Covenant) ; Esprit et Pélican exclus (transports) ; **v0.15.3** : réglage `forces-speciales.rapport_ia` (défaut non) : message à tous la 1re fois qu'une IA a chaque troupe du mod (CanGetSquads sur MyPlayer, script de l'IA, marge 400) — preuve en partie ; **v0.16.0** : rapport retiré ; l'IA ne formait toujours pas ces troupes → production directe dans le script de l'IA (réglages `ia_production`, `ia_debut` 300 s, `ia_intervalle` 30 s) : à tour de rôle, première troupe possible (leader via PlayerUsingLeader, objectif « ia » en comptant la formation, bâtiment possédé, réacteurs, CanPayCost, CheckPop) commandée par `BuildingCommand` (comme le déclencheur 3086 du jeu), coût payé ; **v0.17.0 — cause réelle** : le jeu charge `SkirmishAI_raw_.triggerscript` (nom écrit dans xgameFinal.exe, RVA 0x14E772, création de l'IA 0x14E4D0) ; `skirmishai.triggerscript` (compilé, root_update.era) n'est pas utilisé : toutes nos modifications de l'IA (A-02, A-05, A-11/12, missions des modes) étaient sans effet. Reportées sur le script réel (variables nommées : MyPlayer 69, LatestMissionID 293…) ; test de non-régression |
| A-06 | Déplacements et positionnement tactique | §3.1 | ⬜ |
| A-07 | Cohérence des déplacements et des engagements | §2.4 | ⬜ |
| A-08 | Gestion des compositions d'armée, cohérence des décisions stratégiques | §3.1 | ⬜ |
| A-09 | Parties contre plusieurs adversaires | §3.1 | ⬜ |
| A-10 | Répartition des unités selon leur spécialisation | §3.2 | ⬜ |
| A-11 | Protection des unités importantes | §3.2 | 🔧 | Volet offensif fait (module `ia-tactique`) : l'IA vise d'abord les héros adverses (type `Hero` : Spartans, Arbiter, Chef Brute, Prophète, héros du mod), multiplicateur de valeur de cible ×3 réglable. **v0.25.0 — protection** (`50-heros.xml`) : toutes les 3 s, chaque escouade Hero de l'IA sous 35 % de vie est retirée de sa mission (AIRemoveFromMissions) et renvoyée à MyBaseLocation (var. 519), ordre renouvelé tant qu'elle reste sous le seuil ; réglable. **À tester (T-16)**. Reste : escorte |
| A-12 | Réaction aux menaces prioritaires | §3.2 | 🔧 | **Module `ia-tactique`** : `AISetAssetMultipliers` (DBID 878) pour tout le joueur au démarrage (déclencheur 20, mission nulle) et dans chaque mission dont le jeu fixe ses « cibles détestées » (déclencheur 1306, ajout après son Clear) : héros ×3, Scarab et Vautour ×1,5 (réglables). Le jeu ne s'en servait que pour des bâtiments (réacteurs, emplacements de ravitaillement, bases), seulement dans certaines stratégies. **À tester (T-16)** |
| A-13 | Banc d'essai IA contre IA automatisé | — | ❓ |

## Phase 6 — Audio (§2.1)

| ID | Tâche | Statut | Notes |
|---|---|---|---|
| S-01 | Lire et reconstruire les banques Wwise (`.pck` / `.bnk`) | ⬜ | |
| S-02 | Musiques de Halo 2, Halo 3, ODST, Reach et Halo 4, extraites de MCC chez le joueur | ⬜ | Exemple du cahier : « Skyline » (ODST) en combat |
| S-03 | Musique adaptée à l'intensité, avec transitions entre préparation, engagement et combat majeur | ⬜ | |
| S-04 | Enrichir les sons des armes, véhicules, unités, explosions et bâtiments | ⬜ | |
| S-05 | Plus de variations sonores | ⬜ | |
| S-06 | Identité sonore propre à chaque faction | ⬜ | |

## Phase 7 — Visuel, immersion, dynamisme (§2.2 à §2.4, autres idées)

| ID | Tâche | Cahier | Statut |
|---|---|---|---|
| V-01 | Explosions, impacts, fumée, poussière, débris, effets énergétiques (`.pfx`) | §2.2 | ⬜ |
| V-02 | Éclairages et ombres (`.lgt`, réglages de rendu) | §2.2, §2.3 | ⬜ |
| V-03 | Pipeline de modèles 3D (UGX et UAX ↔ Blender) | §5, §6.3 | ❓ |
| V-04 | Dégâts visibles et **destruction évolutive** (états de dégradation des bâtiments, véhicules, décor) | §2.2, autres idées | ❓ |
| V-05 | Animations plus variées, réactions aux impacts et aux explosions | §2.4, autres idées | ❓ |
| V-06 | Post-traitement optionnel (ReShade) | §2.2 | ⬜ |
| V-07 | Environnements plus naturels, végétation plus dense | §2.3 | ❓ |
| V-08 | Textures améliorées | §2.2 | ❓ |
| V-09 | Effets des armes : plasma, projectiles, explosions Covenant | §2.2 | ⬜ |
| V-10 | Effets des capacités spéciales et des pouvoirs des commandants | §2.2 | ⬜ |
| V-11 | Interactions avec l'environnement (unités qui y réagissent) | §2.3, autres idées | ❓ |
| V-12 | Sentiment de bataille à grande échelle, mise en scène des affrontements | §2.3, §2.4 | ⬜ |
| V-13 | Destructions et événements environnementaux spectaculaires | §2.3 | ❓ |
| V-14 | Personnalité des affrontements entre factions | §2.4 | ⬜ |
| V-15 | Renforts mieux mis en scène | autres idées | ⬜ |
| V-16 | Combats plus lisibles | autres idées | ⬜ |

## Phase 8 — Cartes (§7)

| ID | Tâche | Statut | Notes |
|---|---|---|---|
| C-01 | Format des scénarios (`.scn`, `.sc2`, `.sc3`, terrain) | ⬜ | |
| C-02 | Cartes 1v1 en 2v2 ou 3v3 : ressources, bases, points stratégiques | ⬜ | |
| C-03 | Nouvelles cartes à partir des ressources existantes | ❓ | Éditeur Cutter (accès anticipé) |
| C-04 | Environnements et éléments de campagne en escarmouche | ⬜ | |
| C-05 | Plus de diversité d'environnements et de configurations | ⬜ | |

## Phase 9 — Nouvelles missions (§9)

Règle du cahier des charges : proposer de nouvelles expériences, pas reproduire les missions d'origine avec d'autres paramètres.

| ID | Mission | Statut |
|---|---|---|
| K-01 | Défendre une base UNSC contre plusieurs vagues Covenant | ⬜ |
| K-02 | Contre-attaque pour détruire un avant-poste ennemi | ⬜ |
| K-03 | Survivre avec une armée limitée jusqu'aux renforts | ⬜ |
| K-04 | Infiltrer une position Covenant avec un groupe restreint | ⬜ |
| K-05 | Affrontement contre un Scarab, mission conçue autour de lui | ⬜ |
| K-06 | Protéger un convoi pendant sa progression | ⬜ |
| K-07 | Détruire plusieurs installations avant la fin d'un compte à rebours | ⬜ |
| K-08 | Prendre une installation stratégique lourdement défendue | ⬜ |
| K-09 | Résister à une invasion avec peu de production et de renforts | ⬜ |
| K-10 | Restaurer les niveaux coupés (abordage du *Proclamation's Tithe*, Relic Approach d'origine) | ❓ |

## Phase 10 — Rétro-ingénierie du moteur (`xgameFinal.exe`)

| ID | Tâche | Cahier | Statut |
|---|---|---|---|
| E-01 | Chargeur de code (DLL proxy) | §11 | ❓ |
| E-02 | Analyse de l'exe (Ghidra) | §11 | ⬜ |
| E-03 | Construction libre, hors emplacements (E3 2007) | §6.1 | ❓ |
| E-04 | Menus d'escarmouche étendus et sous-menus de production | §4, R-08 | ❓ |
| E-05 | Relever les limites du moteur (population, joueurs, objets) | §2.4, §7 | ❓ |

## Interface

| ID | Tâche | Statut |
|---|---|---|
| U-01 | Modifier l'interface Flash (menu d'escarmouche, couleurs, sous-menus) | 🔧 | Ligne ajoutée au menu d'emplacement des deux salons par la DLL (hors ligne : `0xD6030` / `0xD4A2D` ; en ligne : `0xA9BD0` / `0xA7296`). Pastille de couleur via `setPlayerColor` du contrôle d'emplacement (à confirmer visuellement) |
| U-02 | Icônes et portraits des unités ajoutées | ⬜ |
| N-01 | Partie native : `version.dll` relais (MinHook), garde-fous de version, installation facultative et réversible | ✅ | `native/`, `tools/build_native.py`, `docs/natif.md`. Base pour les réglages en jeu (règles de partie, IA) |

## Qualité et diffusion

| ID | Tâche | Statut |
|---|---|---|
| Q-01 | Liste de tests en jeu par module | 🔧 |
| Q-02 | Compatibilité multijoueur | ❓ |
| Q-03 | Identité visuelle et page de présentation | ⬜ |
| Q-04 | Versions publiques | ⬜ |

---

## Tests en jeu à faire

| ID | Vérification | Lié à | Résultat |
|---|---|---|---|
| T-01 | Le jeu charge le mod posé par l'installeur (bouton en 0 de la caserne Covenant, textes en français) | M-03, M-05 | **Prêt à tester** |
| T-02 | `update="true"` : ajout d'une escouade sans remplacer `squads.xml` | M-10 | |
| T-03 | Élites Needler produits dans le sous-menu de la caserne Covenant avec l'Arbiter (coût 125, sortie de la caserne correcte) | R-01 | **Prêt à tester** |
| T-04 | Changement de menu d'un bâtiment par recherche, et retour en arrière | M-11 | Couvert par T-05 |
| T-05 | Sous-menu S1 : « Forces spéciales » transforme **seulement** le bâtiment cliqué ; « Retour » le rétablit ; on peut rouvrir après un aller-retour ; la file de production et les PV sont conservés | R-18 | **Prêt à tester** (caserne Covenant) |
| T-06 | Unité exclusive : chaque leader voit la sienne, et seulement la sienne, dans le bon sous-menu | R-19 | **Prêt à tester** (6 leaders) |
| T-07 | Héros limités à un exemplaire (Alice, Douglas, héros du leader) ; Rhino formable, deux au plus | R-11 | **Prêt à tester** |
| T-08 | Améliorations des troupes spéciales : visibles sur la page des améliorations (case 4 du sous-menu), à la case de leur troupe, dans l'ordre 1 → 2 → 3, effet visible (étoiles de niveau, PV ou dégâts) ; la Horde n'est pas touchée par les améliorations des Grognards | R-20 | **Prêt à tester** |
| T-09 | Règles de partie : ravitaillement de départ, vitesses (construction, production, recherche, génération), population, coûts et unités interdites conformes aux réglages | G-01, G-11 | **Prêt à tester** |
| T-12 | IA : menu d'une IA → lignes « Niveau », « Économie », « Combat » ; en partie, une IA « Cauchemar » ou « Économie ×3 » est nettement plus forte ; `natif.log` (« difficulté … -> 2.00 », « économie ×3.00 (n, n points) » : -1 = réglage non trouvé) | G-09 | **Prêt à tester** |
| T-13 | Modes ANÉANTISSEMENT et ROI DE LA COLLINE visibles dans le choix du mode ; compteur RENFORTS qui baisse à chaque escouade perdue, défaite à 0 ; zone centrale visible, chronos d'équipe qui ne tournent que si une seule équipe l'occupe (vérifier aussi : escouades embarquées dans un Pélican comptées comme perdues ?) | G-10 | **Prêt à tester** |
| T-14 | Rapaces tireurs du Prophète : bouclier visible et dégâts infligés ; nouvelles troupes de leader formables et qui attaquent (Spartan Oméga et Sentinelles sortent bien de la base aérienne ; Milice, Meute, Escarmoucheurs, Phalange sortent de la caserne sans rester bloqués) | R-19 | **Prêt à tester** |
| T-19 | Menu Soutien du QG (3 niveaux, UNSC et Covenant) : ouverture, retour au bon niveau, VERROUILLER dans le sous-menu. **À vérifier** : ouvrir Soutien pendant une amélioration de la base ne doit pas la faire régresser (file de recherche) | R-02 | **Prêt à tester** |
| T-15 | Colline : 1re zone après 3 min (annonce 10 s avant : flèche + icône grise sur la minicarte), zones suivantes ailleurs, pauses sans zone ; icône permanente tant que la zone existe, couleur selon l'état ; points 3 → 2 → 1 par seconde ; barre de score de l'Épreuve de force et scores chiffrés en haut de l'écran ; les IA vont sur la zone dès l'annonce et la reprennent. Usure : les IA attaquent moins souvent mais plus fort | G-10 | **Prêt à tester** |
| T-11 | IA : en partie longue, une IA UNSC forme Alice, Douglas ou le Rhino, une IA Covenant ses troupes de leader ; les menus des bâtiments du joueur n'ont pas changé | A-05 | **Prêt à tester** |
| T-18 | IA (15-20 min, Héroïque, IA UNSC et Covenant) : troupes du mod formées après 5 min ; Élites needler et Essaim par l'ascenseur gravitationnel ; rebelles toujours bordeaux | §5 | ⏳ |
| T-10 | Couleurs : dans le salon, clic sur toi puis sur une IA → « Couleur : … » change à chaque validation (couleurs de la faction seulement) ; pastille visible ; en partie, chaque armée a la bonne couleur ; journal `natif.log` (ligne « joueur N … <- emplacement E ») | G-02 | **Prêt à tester** |
| T-16 | IA tactique : contre une armée surtout aérienne, une IA Héroïque ou plus forme des anti-aériens dès 2 à 3 min (Wolverines, Cyclopes, Vampires…) ; contre des véhicules, des anti-véhicules ; une IA Normale s'adapte elle aussi en moins d'une minute ; en combat, les IA concentrent leurs tirs sur les héros (Spartans, chefs Covenant), puis sur le Scarab et le Vautour | A-02 | **Prêt à tester** |
| T-17 | Véhicules : Éléphant d'assaut (Cutter, dépôt → Forces spéciales → 3) visible, canon qui tire une fois déployé ; Warthog de reconnaissance (dépôt → 2) avec canon Gauss et grenades dès sa sortie ; Wraith de siège (usine lourde → Forces spéciales → 1) qui tire de plus loin ; Rhino désormais visible ; Anders et Forge visibles et animés. Couleurs : à 8 joueurs sans choix, aucune couleur en double ni bordeaux | R-03, R-06, G-02 | **Prêt à tester** |

---

## Découvertes notables

- Seules 48 escouades sur 125 et 58 bâtiments sur 213 sont accessibles en escarmouche.
- **Albatross** (unité coupée) : modèle présent. **Élites Needler** : modèle présent (2 Élites, boucliers).
- Spartans nommés de la campagne et Équipe Oméga, Rhino plasma, Mégatourelle, murs d'énergie, Flood complet.
- **Menus** : 8 emplacements, variantes par leader activées par technologies, emplacements 0 et 4 libres dans le menu de construction (détails : `docs/integration-troupes.md`).
- Le jeu fusionne des fichiers `*_update.xml` (`update="true"`) : piste pour des modules qui n'écrasent rien.
- **Scripts** : `CustomCommandAdd` / `CustomCommandCheck` (boutons de menu par unité, déjà utilisés en escarmouche par les points de capture) et `TechActivate` / `TechDeactivate` (bascules réversibles) rendent possible un vrai sous-menu.
- Chaque mode de jeu déclare un script de monde et un script par joueur dans `gamemodes.xml`.
- **Recherche propre à un bâtiment** : drapeau `UniqueProtoUnitInstance` + effet `TransformUnit` (amélioration de la base). Base du sous-menu bâtiment par bâtiment.
- **Limites d'unités** : catégories de population (`gamedata.xml` `<Pops>`) plafonnées par leader (`leaders.xml`) : héros Covenant `Leader` ×1, `Spartan` ×3.
- **Script propre à un objet** : `<Ability>x.triggerscript</Ability>` ; `BuildingCommand` fait produire un bâtiment précis.
- **Tourelles UNSC** : `unsc_bldg_turretAI_01` peut rechercher `unsc_turret_upgradeAV` puis revenir. Une même unité se transforme donc plusieurs fois par recherche, ce qui valide le mécanisme du sous-menu S1.
- **Lecture directe des .era** : déchiffrement possible bloc par bloc (la graine ne dépend que de l'index du bloc). On lit un fichier sans déchiffrer l'archive entière : 0,6 s pour indexer les 13 732 fichiers du jeu.
- **« Power » n'est pas une ressource dépensée** (`gamedata.xml` : `Deductable="false"`). C'est un seuil de niveau technologique (réacteurs UNSC, temple Covenant).
- **Escouades indisponibles par défaut** : une escouade n'est formable qu'après un effet `Enable` (ProtoSquad) d'une technologie ; le jeu active les siennes dans `unsc_basic` / `cov_basic`. Sans lui, le bouton reste grisé même conditions remplies (corrigé en v0.6.2).
- **Accents** : les fichiers de textes d'origine sont en UTF-8 avec BOM ; sans BOM le jeu les lit en ANSI et tous les accents sont cassés. Le build conserve désormais le BOM.
- **Génération du ravitaillement** : `WorkRate` de l'action `GatherSupplies` dans la tactique des plateformes (2,5) ; le `Rate` de l'objet n'est pas ce qui compte.
- `data/gamedata.xml` vient de `root_update.era` et non de `root.era` : les archives `*_update` sont prioritaires.

---

## Correspondance cahier des charges → tâches

| § | Point du cahier des charges | Tâches |
|---|---|---|
| 1 | Exploiter le moteur, réintégrer le contenu inutilisé, s'inspirer des E3, immersion, personnalisation, nouveaux contenus | Ensemble du plan |
| 2.1 | Musiques des autres Halo, intensité, transitions, effets sonores, variations, identité par faction | S-01 à S-06 |
| 2.2 | Éclairages, ombres, textures, particules, explosions, armes, fumée et débris, dégâts visibles, effets des pouvoirs | V-01, V-02, V-04, V-06, V-08, V-09, V-10 |
| 2.3 | Environnements naturels, végétation, éclairages, interactions, mise en scène, destructions | V-02, V-07, V-11, V-12, V-13, R-17 |
| 2.4 | Grande échelle, animations, réactions, cohérence des engagements, personnalité des factions | V-05, V-12, V-14, A-07, E-05 |
| 3.1 | IA : déplacements, décisions, compositions, adaptation, attaques et défenses, économie, plusieurs adversaires | A-02 à A-04, A-06, A-08, A-09 |
| 3.2 | Comportements : spécialisation, anti-inf, anti-véhicule, anti-air, protection, coordination, menaces prioritaires | A-02, A-03, A-10 à A-12 |
| 4.1 | Couleurs du joueur et de chaque IA, sauvegarde des configurations | G-02, G-08, U-01 |
| 4.2 | Ressources, vitesses, population, coûts, IA, conditions de victoire, disponibilité des unités | G-01, G-09 à G-11, U-01 |
| 5.1 | Unités et troupes inutilisées, Élites Needler | R-01 à R-03, R-06 à R-11, R-16 |
| 5.2 | Bâtiments, objets interactifs, structures constructibles, variantes | R-04, R-12, R-13 |
| 5.3 | Capacités de campagne, mécaniques abandonnées, démos, fonctionnalités supprimées | R-05, R-14, R-15, E-03 |
| 6.1 | Construction des bases, alternatives aux emplacements, nouveaux bâtiments, défenses | G-04, G-07, R-10, E-03 |
| 6.2 | Économie : ressources, coûts, entretien, zones, revenus (optionnel et réglable) | G-05, R-16 |
| 6.3 | Nouvelles unités, variantes, spécialisations, capacités, complémentarité | G-03, G-12, R-08 |
| 6.4 | Équilibrage : statistiques, coûts, rapports de force, commandants, compositions | G-06, G-13, R-09 |
| 7 | Cartes : nouvelles cartes, 1v1 en 2v2/3v3, adaptation, environnements de campagne, diversité | C-01 à C-05 |
| 8 | Domination, Défense, Survie, Conquête, Annihilation, Guerre totale, scénarios personnalisés | J-01 à J-09 |
| 9 | Neuf scénarios de missions | K-01 à K-09 |
| 10 | Démos E3 ; Command & Conquer 3 et Kane's Wrath ; autres jeux Halo | Annexe A ; annexe B ; S-02, V-* |
| 11 | Modularité, trois expériences, contenu existant d'abord, moteur ensuite | Principes, M-01 à M-11, phase 10 |
| — | Autres idées : destruction évolutive ; batailles vivantes (environnement, renforts, lisibilité, animations) | V-04, V-05, V-11, V-15, V-16 |

---

## Annexe A — Démos E3 et contenu coupé

Sources : Halopedia, pages des démos E3 2007 et 2008 et du contenu coupé. À recouper avec l'inventaire : seuls les éléments encore présents dans les fichiers sont restaurables sans créer de modèles.

- **Mécaniques** :
  - placement libre des bâtiments (2007) ; murs modulaires avec tourelles ; tourelles larguées depuis l'orbite ;
  - silo à missiles ; pad de réparation ;
  - bombardement en tapis, soin et réparation (2008) ; détournement de véhicules par les Spartans ;
  - franchissement de ravins par les Warthogs ; générateur de murs Covenant.
- **Unités UNSC coupées** : Albatross (**modèle présent**), Cougar, Falcon, Fox Cannon, Mongoose, Tiger, infanterie prototype, Leviathan.
- **Unités Covenant coupées** : char Brute, Elite Rangers, Gargoyle, Gorgon, Grunts lourds, Hydra, drone de reconnaissance, artillerie aérienne, Chimera, Scarab Protos.
- **Forerunners et neutres** : Sentinelle boss, Hérétiques, pirates Jackals, rebelles (canon EMP, Warthog Gauss), faune.
- **Niveaux** : abordage du *Proclamation's Tithe*, Relic Approach d'origine.
- **Ambiance** : canyons et structures Forerunner, ombres et éclairage dynamiques.

## Annexe B — Références de conception : Command & Conquer 3 et Kane's Wrath (§10)

Ce qu'on en retient, sans rien en reprendre (ni nom, ni contenu) :
- mise en scène des affrontements (V-12, V-15) ;
- variété des unités et des spécialisations, par sous-faction et par leader (R-08, G-03) ;
- richesse des mécaniques stratégiques et des possibilités de jeu (G-05, J-*).
