# Partie native (`version.dll`) — PLAN N-01, G-02, U-01

Le moteur ne prévoit aucun paramètre « couleur » dans le salon d'escarmouche : les paramètres d'un
joueur sont figés dans l'exécutable (`PlayerType`, `PlayerTeam`, `PlayerCiv`, `PlayerLeader`,
`PlayerReady`). Choisir sa couleur dans le jeu demande donc du code natif.

## Chargement

`xgameFinal.exe` importe `version.dll`, qui n'est pas une « KnownDLL » : Windows la cherche d'abord
dans le dossier du jeu. Notre `version.dll` relaie ses 17 fonctions vers celle du système
(`native/src/proxy.cpp`) et ne s'active que dans `xgameFinal.exe`. C'est le seul fichier écrit dans
le dossier du jeu. Il est facultatif (case de l'installeur), vérifié par empreinte SHA-256 et retiré
à la désinstallation. Un `version.dll` étranger (autre mod) n'est jamais écrasé.

Compilation : `python tools/build_native.py` (llvm-mingw, C++17, ImGui 1.91.9 et MinHook en
`native/third_party`, licences MIT et BSD). Journal : `%LOCALAPPDATA%\HaloWars-CORP\natif.log`.
Choix enregistrés : `%APPDATA%\HaloWars-CORP\jeu.ini` (`[couleurs] joueurN=#RRGGBB`,
`[general] touche_panneau=` code de touche virtuelle, F10 par défaut).

## Rétro-ingénierie (Steam, horodatage PE 0x592EFDFA, adresses en RVA)

| Adresse | Rôle |
|---|---|
| `0x1F9560` | chargement de `playercolors.xml` |
| `0x1519110` | base de données (variable globale) |
| `+0xB578` | palette `[catégorie : 0 escarmouche, 1 campagne][16][5 DWORD]` ; DWORD = `0xAARRGGBB` ; ordre : objets, cadavre, sélection, minicarte, interface |
| `+0xB7F8` | couleurs ami/ennemi : moi, allié, neutre, ennemi (`+20 × catégorie`) |
| `+0xB898` | attribution `[civilisation][9]` → indice de palette (`<civ>` de playercolors.xml) |
| `0x14FA250` | pointeur vers le monde : `+0x90` joueurs, `+0x98` nombre (u16), `+0x588` catégorie, `+0xB8` copie de couleur par numéro de joueur |
| joueur | `+0x2A8` indice de palette, `+0x2AC` numéro, `+0x2B8` civilisation, `+0x2BC` équipe |
| `0x381CF0` | création des joueurs d'une partie (« Gaia », « Player %d ») : 5 arguments, renvoie un booléen ; appelée par `0x377BE0` |
| `0xA7680` | commandes du salon (`changeTeamLeft`, `playerOptions`…) ; `0xA8BF0` = emplacement sélectionné (colonne × 3 + ligne) |
| `0x472F6D`, `0x3EF0FD` | lecture de la palette à chaque image via l'indice du joueur |

**Attribution des couleurs** : un joueur reçoit `attribution[civ][k]`, où `k` est le nombre de joueurs
**de la même civilisation** créés avant lui. L'emplacement du salon ne compte pas directement. Un
scénario peut imposer un indice explicite (enregistrement de joueur : `+0x28`, drapeau `+0x47`).
Conséquence : le module de données `couleurs` (palette par emplacement) n'est exact que si tous les
joueurs ont la même civilisation. La DLL, elle, agit joueur par joueur après l'attribution.

**Principe de la DLL** : avant `0x381CF0`, palette d'origine restaurée (copie prise au premier appel) ;
après, pour chaque joueur ayant une couleur choisie (escarmouche seulement, catégorie 0) : écriture de
son entrée de palette et de sa copie dans le monde. Pendant une partie, changer une couleur réécrit la
palette globale, lue à chaque image : le changement est immédiat.

**Garde-fous** : octets de code vérifiés aux 4 endroits utilisés ; la table d'attribution doit contenir les
lignes UNSC et Covenant connues ; l'ordre des octets est déduit de la couleur « ami/ennemi : moi ».
Si quelque chose ne correspond pas (mise à jour du jeu), la fonction se désactive et le journal l'indique.

## Vérifié (2026-12-13)

Jeu lancé avec la DLL : chargement, panneau attaché à la fenêtre, palette validée (ARGB), interception
posée. Restent à vérifier en partie (T-10) : correspondance « Joueur N » ↔ emplacement du salon
(hypothèse : numéro de joueur = ordre des emplacements), saisie souris dans le panneau, couleurs appliquées.
