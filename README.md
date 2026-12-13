# HALO WARS — Community Overhaul & Restoration Project

Mod pour Halo Wars: Definitive Edition. Cahier des charges : [projet mod Halo Wars.md](projet%20mod%20Halo%20Wars.md).
Avancement et feuille de route : **[PLAN.md](PLAN.md)**. Formats rétro-ingénierés : [docs/formats.md](docs/formats.md). Troupes : [docs/integration-troupes.md](docs/integration-troupes.md).

## Organisation

```
tools/            outillage Python (lecture ERA et XMB, extraction, puis compilation et installation)
  hwtools/        bibliothèque : era.py, xmb.py…
modules/          modules du mod (patchs et contenu original), un dossier par fonctionnalité
editions/         listes de modules : classique+, étendue, remaniée
docs/             notes techniques
_vanilla/         jeu d'origine extrait (généré, non versionné)
_ref/             sources tierces de référence (non versionnées)
build/            mod compilé (généré)
```

## Commandes

```powershell
# Environnement (une fois)
python -m venv .venv; .venv\Scripts\python -m pip install numpy

# Extraire le jeu d'origine
.venv\Scripts\python tools\extract.py "G:\SteamLibrary\steamapps\common\HaloWarsDE" _vanilla

# Inventaire, puis troupes ajoutables et coûts proposés
.venv\Scripts\python tools\inventory.py _vanilla docs\inventaire.md
.venv\Scripts\python tools\roster.py _vanilla docs\troupes.md
```
