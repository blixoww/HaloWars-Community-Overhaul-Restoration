# HALO WARS — Community Overhaul & Restoration Project

## Remaster visuel — 0.32.0

Dans l’installateur, choisir **Remaniée** et vérifier la case **Remaster visuel — éclairage et effets** avant d’installer ou de mettre à jour. Les anciennes sélections personnalisées peuvent conserver le module décoché. L’installation est cumulative. Aucune installation de MCC requise.

Pour découvrir le rendu, comparer Blood Gulch et Frozen Valley. Observer l’éclairage au départ, les balises du QG, la construction, la poussière des véhicules et les effets de combat. Les réglages de lumière sont propres à l’escarmouche. Les effets communs concernent aussi la campagne. Rendu et performances à confirmer en jeu.

Dans **Réglages…**, commencer à 100. Pour un rendu plus léger, choisir 55 et décocher les particules prolongées et le balisage. Réinstaller après chaque changement. Pour rétablir les graphismes d’origine tout en conservant les autres modules, décocher le remaster et mettre à jour.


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

Le jeu Steam est détecté automatiquement. Le mod est compilé sur le PC du joueur à partir de son propre jeu : aucun fichier du jeu n'est distribué et rien n'est écrit dans le dossier du jeu.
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
python -m venv .venv; .venv\Scripts\python -m pip install numpy pyinstaller pefile capstone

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
