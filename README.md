# HALO WARS — Community Overhaul & Restoration Project

## Version cumulative 0.41.0

Dans **Remaniée**, vérifier les cases **Forces spéciales**, **Bâtiments**, **Remaster visuel**, et **Textures HD**. Cliquer sur **Installer / mettre à jour** puis démarrer une nouvelle partie. Les anciennes sélections personnalisées sont conservées.

**Eau, ombres et arbres de la 0.41.0**. Dans Remaster visuel, Vagues modifie les rides de l’eau, Reflets agit sur la brillance des surfaces, Ombres adoucit les contours et Arbres ajoute une oscillation légère des troncs. Les quatre options sont cochées par défaut. Les reflets utilisent le ciel et les matériaux du jeu. L’animation des arbres est expérimentale et indépendante du vent dans les herbes.

Pour comparer, démarrer une partie sur Red River ou Labyrinth pour l’eau et sur Fort Deen pour les arbres. Garder la caméra fixe pendant 20 secondes, puis changer le zoom. Si les ombres scintillent ou si la fluidité baisse, décocher Ombres. En cas de problème sur les arbres, décocher Arbres. Après chaque modification, cliquer sur Installer / mettre à jour avant de relancer le jeu.

**Vent et sous-bois de la 0.40.0**. Dans Remaster visuel, Vent expérimental et Sous-bois sont actifs par défaut. Sous-bois étendu augmente le nombre de variantes équipées et peut coûter en fluidité. Les herbes du terrain utilisent trois nouveaux shaders de sommets compilés à l’installation sur PC. La sélection des arbres et l’ajout de petits décors ne changent pas les collisions.

Pour essayer le vent, observer les herbes de Blood Gulch ou Fort Deen pendant 15 secondes sans déplacer la caméra. Le chargement par le jeu et la mise à jour de son horloge graphique restent à confirmer. Vérifier dans le journal que les trois passes HLSL ont compilé. En cas de problème graphique, décocher Vent expérimental puis mettre à jour. Pour alléger le rendu, désactiver d’abord Sous-bois étendu, puis Sous-bois. Le réglage Intensité à zéro désactive tout le remaster.

**Paysages de la 0.39.0**. Dans Remaster visuel, activer Végétation, Sols naturels et Lumière naturelle. Les trois suivent le réglage Intensité. Dans Textures HD, activer Feuillages pour les arbres et les palmes. Ces options sont actives par défaut. Les matières sont générées depuis les archives Steam du joueur. Prévoir un délai supplémentaire à la compilation. Les changements de sols et de végétation sont partagés avec la campagne, les six profils lumineux concernent les 18 cartes d’escarmouche.

Pour comparer, essayer Blood Gulch puis Fort Deen à deux hauteurs de caméra. En cas de verts trop soutenus, réduire l’intensité du remaster ou décocher Feuillages dans Textures HD. En cas de reflets trop vifs, décocher Lumière naturelle. Réinstaller après modification. Le module Bases vivantes reste retiré.

Les QG de l’IA ciblent chaque niveau de leur faction. Dans le menu des tourelles, la case 0 conserve la défense standard. Côté UNSC, les cases 1 à 3 proposent la mitrailleuse à trois traceurs dorés, le canon à obus unique et la tourelle rebelle à double tir rouge. La case 1 du Covenant propose le Spectre à quatre impulsions de plasma. Les quatre têtes 3D sont générées avec leurs textures et icônes sur les châssis du jeu.

Le module **Bâtiments et défenses** inclut une infirmerie à deux ailes avec ses propres textures 2K et une vignette de construction rendue à partir du même modèle. Ces textures sont générées même si le module Textures HD est décoché. Le rendu et le comportement en partie restent à vérifier.

**Textures HD** ajoute un niveau de détail calculé sur place pour le zoom rapproché. Pour alléger le rendu, limiter les textures à 1 024 pixels. Réinstaller après modification.

### Musiques de MCC dans le jeu

1. Fermer Halo Wars. Vérifier la case **Musique MCC en jeu** puis utiliser **Installer / mettre à jour**. La case est proposée automatiquement si ODST ou Reach est détecté. Pour choisir une autre installation, ouvrir **Lecteur externe / dossier MCC…**, choisir la racine de MCC, puis fermer le lecteur avant de lancer la mise à jour.
2. Prévoir environ 2,5 Go libres sur le volume NTFS du jeu. L’installateur prépare et vérifie une copie de `Sounds.pck` puis conserve la banque originale sous le nom `Sounds.pck.corp-original`. Conserver cette sauvegarde et le journal local `musique.json`.
3. Fermer l’installateur, lancer Halo Wars depuis Steam et **remonter le volume de la musique** si nécessaire. Essayer une nouvelle escarmouche et attendre la fin de l’introduction. Les états de la partie pilotent les extraits. Les menus et les introductions conservent leurs musiques d’origine.
4. Pour revenir à la musique d’origine, décocher la case puis mettre à jour, ou désinstaller avec la 0.37.0. Restaurer la banque avant une vérification des fichiers Steam, un déplacement du jeu ou un retour à un ancien installateur. Le programme conserve la sauvegarde et s’arrête si les empreintes sont inattendues.

Cette intégration cible la banque Steam vérifiée par le projet. Elle nécessite des fichiers locaux ODST ou Reach compatibles, avec Halo 3 en complément. La fonction est indépendante de la DLL des couleurs. L’export manuel ne modifie pas la banque du jeu. Le lecteur externe reste disponible pour écouter des pistes séparément.

En ligne de commande, ajouter `--musique-mcc` ou `--sans-musique` à `--installer`. Sans ces options, l’état de la banque est conservé. Le diagnostic `--diagnostic-wwise --journal test.txt` utilise une copie temporaire (environ 5 Go libres sur le disque temporaire).

### Décors et atmosphère

Les réglages de Textures HD proposent séparément les décors et les modèles Flood et Forerunners. Pour alléger le rendu, commencer par désactiver les décors ou limiter les textures à 1 024 pixels. Le réglage Atmosphère du remaster agit sur les effets de neige, de poussière, de vapeur et d’eau présents dans les niveaux.

## Éclairage et effets

Dans l’installateur, choisir **Remaniée** et vérifier la case **Remaster visuel — éclairage et effets** avant d’installer ou de mettre à jour. Les anciennes sélections personnalisées peuvent conserver le module décoché. L’installation est cumulative. Aucune installation de MCC requise.

Pour découvrir le rendu, comparer Blood Gulch et Frozen Valley. Observer l’éclairage au départ, les balises du QG, la construction, la poussière des véhicules et les effets de combat. Les réglages de lumière sont propres à l’escarmouche. Les effets communs concernent aussi la campagne. Rendu et performances à confirmer en jeu.

Dans **Réglages…**, commencer à 100. Pour un rendu plus léger, choisir 55 et décocher les particules prolongées et le balisage. Réinstaller après chaque changement. Pour rétablir les graphismes d’origine tout en conservant les autres modules, décocher les trois modules visuels et mettre à jour.


Mod pour Halo Wars: Definitive Edition. Cahier des charges : [projet mod Halo Wars.md](projet%20mod%20Halo%20Wars.md).
Avancement et feuille de route : **[PLAN.md](PLAN.md)**. Formats rétro-ingénierés : [docs/formats.md](docs/formats.md). Troupes : [docs/integration-troupes.md](docs/integration-troupes.md).

## Organisation

```
tools/            outillage Python (lecture ERA et XMB, extraction, puis compilation et installation)
  hwtools/        bibliothèque : era.py, xmb.py…
modules/          modules du mod (patchs et contenu original), un dossier par fonctionnalité
editions/         liste de modules de l'édition unique (remaniée)
docs/             notes techniques
_vanilla/         jeu d'origine extrait (généré, non versionné)
_ref/             sources tierces de référence (non versionnées)
build/            mod compilé (généré)
```

## Installer le mod (joueurs)

1. Lancer `HaloWars-CORP-Installateur-<version>.exe` (dossier `dist/`, produit par `construire.bat`).
2. Éventuellement cocher ou décocher des modules (édition unique : Remaniée).
3. Facultatif : **Réglages…** d'un module (troupes spéciales, bâtiments, unités autorisées, conditions de victoire), et **Enregistrer…** / **Charger…** une configuration.
4. Cliquer sur **Installer / mettre à jour**. Pour revenir au jeu d'origine : **Désinstaller**.

**Dans le jeu** (salon d'escarmouche, clic sur un joueur ou une IA) : ligne « Couleur » (couleurs de sa faction) ; chaque validation passe à la couleur suivante. Nouveaux modes de jeu dans le choix du mode : ANÉANTISSEMENT (guerre d'usure : renforts limités, chaque escouade perdue en coûte un) et ROI DE LA COLLINE (zones successives sur la carte, à tenir seul pour marquer des points). La ligne du salon demande la case « Fonctions en jeu », qui ajoute `version.dll` au dossier du jeu (retiré à la désinstallation). Détails : `docs/natif.md`.

**Installation manuelle** : bouton « Exporter (installation manuelle)… » de l'installeur (ou les dossiers prêts de `dist/installation-manuelle/`). Placer le dossier où l'on veut, puis écrire son chemin complet dans `%LOCALAPPDATA%\Halo Wars\ModManifest.txt`. Pour désinstaller, vider ce fichier.

Le jeu Steam est détecté automatiquement. Le mod est compilé sur le PC du joueur à partir de son propre jeu : les options de couleur et de musique peuvent écrire dans le dossier du jeu. La désinstallation automatique les retire ou les restaure.
Le mod va dans `%LOCALAPPDATA%\HaloWars-CORP`. L'ancien contenu de `ModManifest.txt` est rétabli à l'identique à la désinstallation.

## Build automatique (développement)

La partie native se compile avec llvm-mingw (`tools/build_native.py`, variable `HW_LLVM_MINGW` si le compilateur n'est pas trouvé).


Double-cliquer sur **`construire.bat`** : tests unitaires, compilation et validation des trois éditions, puis empaquetage de l'installeur dans `dist/`. La moindre erreur arrête tout.

```powershell
.venv\Scripts\python tools\install.py install etendue   # installer directement (sans .exe)
.venv\Scripts\python tools\install.py status
.venv\Scripts\python tools\install.py uninstall
```

## Commandes

```powershell
# Environnement (une fois)
python -m venv .venv; .venv\Scripts\python -m pip install numpy pyinstaller pefile capstone Pillow==13.0.0 pyvgmstream==0.1.1 sounddevice==0.5.6

# Extraire le jeu d'origine
.venv\Scripts\python tools\extract.py "G:\SteamLibrary\steamapps\common\HaloWarsDE" _vanilla

# Inventaire, puis troupes ajoutables et coûts proposés
.venv\Scripts\python tools\inventory.py _vanilla docs\inventaire.md
.venv\Scripts\python tools\roster.py _vanilla docs\troupes.md

# Compiler une édition (ou une liste de modules) : seuls les fichiers modifiés ou ajoutés sont écrits
.venv\Scripts\python tools\build.py etendue --out build\etendue
.venv\Scripts\python tools\build.py forces-speciales --out build\test --set forces-speciales.cout_horde=250

# Vérifier les références croisées du build (échoue seulement sur les erreurs nouvelles)
.venv\Scripts\python tools\validate.py build\etendue

# Tests du moteur de patch, des modules et du compilateur
.venv\Scripts\python -m unittest discover -s tests -v
```

Un module = `modules/<id>/module.json` + `patches/*.xml` (opérations `Add`, `Set`, `Remove`, `Replace`, avec des chemins XPath insensibles à la casse) + `files/` (fichiers entiers).
Le format est décrit en tête de `tools/hwtools/patch.py` et de `tools/hwtools/modules.py`.

## Crédits

La plupart des troupes du module `forces-speciales` (Warthogs, Pélicans, Falcon, Hawk, Vulture Mjolnir, ODST, Commandos, Mécha, Ghosts, Spectre, Revenant, Prowler, Shadow, Wraiths, Brutes, Élites, Rapaces, Grognards…) et leurs icônes reprennent les définitions, modèles et textures du mod **All The Units** (`tools/import_atu.py`, liste dans `modules/forces-speciales/atu/rapport.txt`). Mention à conserver, et accord de ses auteurs à obtenir avant toute version publique.
