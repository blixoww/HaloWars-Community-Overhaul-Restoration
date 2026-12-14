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

Compilation : `python tools/build_native.py` (llvm-mingw, C++17, MinHook en `native/third_party`,
licence BSD). Journal : `%LOCALAPPDATA%\HaloWars-CORP\natif.log`. Choix enregistrés :
`%APPDATA%\HaloWars-CORP\jeu.ini` (`[couleurs] emplacementN=` indice de palette, -1 = d'origine).

## Utilisation

Dans le salon d'escarmouche (hors ligne ou en ligne), clic sur un joueur ou une IA → ligne « Couleur : … »
du menu de l'emplacement (sous « Modifier les paramètres » / « Difficulté »). Chaque validation passe à la couleur suivante de la faction de l'emplacement
(couleurs déjà prises par un autre emplacement sautées), puis revient à « d'origine ». Une pastille de
couleur est demandée sur l'emplacement. Le choix est oublié si la faction de l'emplacement change.

Couleurs par faction (palette d'escarmouche de `playercolors.xml`) :

| Faction | Indices | Noms |
|---|---|---|
| UNSC | 1, 2, 3, 4, 5, 6, 14 | vert olive, orange, bleu acier, rouge brique, anthracite, sable, gris |
| Covenant | 7, 8, 9, 10, 11, 12, 14 | violet, cyan, rouge, vert sombre, or, ivoire, gris |

La palette 13 (bordeaux) est celle du joueur des créatures et des rebelles (journal : `joueur 5 … équipe 3, palette 13`) : elle n'est jamais proposée. Les joueurs hors salon (créatures et rebelles de la carte) gardent la couleur du scénario, jamais modifiée, et elle est réservée.

**Une couleur par joueur** : à la création des joueurs, les couleurs choisies sont appliquées d'abord (la première l'emporte en cas de doublon), puis chaque joueur resté « d'origine » garde sa couleur par défaut si elle est libre et n'est pas la 13 (le jeu la donne au 7e joueur), sinon reçoit la première couleur libre de sa faction (journal : `couleur … déjà prise ou réservée -> …`). Dans le salon, le choix saute les couleurs prises par n'importe quel autre emplacement.

## Réglages de chaque IA

Menu d'un emplacement d'IA : « Niveau », « Économie », « Combat » (actions 109 à 111, après « Couleur », 108).
Enregistrés dans `jeu.ini`, section `[ia]` (`emplacementN_niveau`, `_economie`, `_combat` : rang dans la liste).

- Niveau : à la création des joueurs, `joueur+0x308` (difficulté, écrite en `0x2EE0E5`) reçoit 1,33 / 1,67 / 2.
- Économie, Combat : la création d'une IA (`0x14E220`, arguments IA et numéro de joueur) lit la difficulté
  (`0x14E390`) puis charge sa propre copie de `aidifficultysettings.xml` (`0x150640`) : tableau `ia+0x80`
  (pointeur +8, nombre u16 +0x10), éléments de 0x70 octets (nom en +0, courbe en +0x40 : points
  {entrée, sortie} en flottants, pointeur +0, nombre u16 +8). Après la création, les sorties des courbes
  EconMultiplier, DeathMatchMultiplier (économie), DamageGivenMultiplier (×) et DamageTakenMultiplier (÷)
  de cette IA sont multipliées. Le script de l'IA lit ces courbes et applique lui-même les modificateurs.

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
| `0x381CF0` | création des joueurs d'une partie (« Gaia », « Player %d ») : **13 arguments** (pile lue jusqu'à `[rsp+0x68]`), renvoie un booléen ; appelée par `0x377BE0`. La v0.5.0 n'en relayait que 5 → plantage au lancement d'une escarmouche |
| `0xA7680` | commandes du salon (`changeTeamLeft`, `playerOptions`…) ; `0xA8BF0` = emplacement sélectionné (colonne × 3 + ligne) |
| `0xA9BD0` | menu PARAMÈTRES JOUEUR (écran, membre, emplacement) → bool ; 6 lignes max ; liste `écran+0x808`, nombre `liste+0xD8` ; ligne = `liste->+0x138(n)`, action `+0xA0`, texte `+0x108`, sous-texte `+0x128`, emplacement `+0x120`, puis `0xB2090(écran, ligne, n)` |
| `0xA7296` | choix d'une ligne : `cmp eax, 0xC` (table de sauts 0..12, au-delà ignoré) ; `rbx` = écran, `r14` = ligne ; sortie `0xA7605` |
| `0xA8CC0` | rafraîchissement d'un emplacement ; données `écran+0x1B8+e*0x38` (+2 type, 2 = IA ; +8 nom ; +0x2C équipe ; +0x2F civ, -1 aléatoire) ; contrôle `écran+0xB78+e*0x1D0` (`+0x1F8` setPlayerColor, `+0x208` enablePlayerColor) |
| `0xD6030` | **salon hors ligne** (escarmouche solo) : menu d'un emplacement (écran, emplacement) ; liste `écran+0x7B8` ; ajout `0xDB100(écran, ligne, n, visible)` ; actions 7 à 18 |
| `0xD4A2D` | hors ligne : `add eax, -7 ; cmp eax, 0xB` sur l'action ; `rbx` = ligne, `rsi` = écran + 0x120 ; sortie `0xD4E5F` |
| `0xD5CD0` | hors ligne : rafraîchissement d'un emplacement ; données `écran+0x1C8+e*0x38` (+0 actif, +2 type, +0x2E leader, +0x2F civ) ; contrôle `écran+0xAF0+e*0x1D0` |
| `0x90C50` / `0x6831C0` | chaîne du jeu depuis une chaîne large / libération (allocateur `0x1774910`) |
| `0x472F6D`, `0x3EF0FD` | lecture de la palette à chaque image via l'indice du joueur |

**Attribution des couleurs** : un joueur reçoit `attribution[civ][k]`, où `k` est le nombre de joueurs
**de la même civilisation** créés avant lui. L'emplacement du salon ne compte pas directement. Un
scénario peut imposer un indice explicite (enregistrement de joueur : `+0x28`, drapeau `+0x47`).
Conséquence : le module de données `couleurs` (palette par emplacement) n'est exact que si tous les
joueurs ont la même civilisation. La DLL, elle, agit joueur par joueur après l'attribution.

**Principe de la DLL** : après `0x381CF0`, chaque joueur (escarmouche seulement, catégorie 0) est associé à son
emplacement du salon (par équipe, dans l'ordre ; à défaut dans l'ordre global) ; s'il a un choix valable pour sa
faction, il reçoit cet indice de palette comme le jeu le fait (`joueur+0x2A8`, copie `monde+0xB8+id*20`,
`monde+0x220+id`). La palette elle-même n'est jamais modifiée.

**Garde-fous** : octets de code vérifiés à chaque endroit utilisé ; table virtuelle du contrôle d'emplacement vérifiée avant chaque appel ; la table d'attribution doit contenir les
lignes UNSC et Covenant connues ; l'ordre des octets est déduit de la couleur « ami/ennemi : moi ».
Si quelque chose ne correspond pas (mise à jour du jeu), la fonction se désactive et le journal l'indique.

## Vérifié (2026-12-13)

v0.5.0 : plantage au lancement d'une escarmouche (accès mémoire en `0x381EB4`, arguments manquants), corrigé.
v0.6.0 : la ligne n'apparaissait pas en escarmouche solo (seul le salon en ligne était modifié).
v0.6.1 : salon hors ligne ajouté ; jeu lancé, données et crochets posés (UNSC = civ 1, Covenant = civ 2). Restent à vérifier en jeu (T-10) :
la ligne du menu, la pastille, l'association emplacement ↔ joueur et les couleurs en partie.
