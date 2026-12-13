# Intégration des nouvelles troupes aux menus de production

Cahier des charges : §5.1 (unités inutilisées), §6.3 (nouvelles unités et spécialisations), §6.4 (équilibrage), §11 (modularité).
Données complètes et générées : [troupes.md](troupes.md) (`tools/roster.py`) et [inventaire.md](inventaire.md) (`tools/inventory.py`).

**Conception retenue (décision du 13/12/2026) :**
1. Un **sous-menu « Forces spéciales »** à l'emplacement 0 de chaque bâtiment de production. Il ouvre un menu entièrement nouveau, avec ses troupes et leurs améliorations.
2. **Une nouvelle unité par leader directement dans le menu de la base**, à côté du Warthog (UNSC) ou du Scarab (Covenant).

---

## 1. Fonctionnement des menus (rétro-ingénierie)

- **Menu radial à 8 emplacements** (`Position` 0 à 7), déclarés dans `objects.xml` (`<Command Type="TrainSquad" Position="1">…`).
- **Variantes par leader** : plusieurs commandes sur un même emplacement.
  - La technologie de faction (`unsc_basic`, `cov_basic`) les désactive : `subtype="CommandEnable" amount="0"`.
  - La technologie du leader (`unsc_LeaderForge`…) réactive la sienne : `amount="1"`, sur un bâtiment donné.
- **Disposition actuelle :**

| Bâtiment | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| Base UNSC (QG) | amélioration de la base | Warthog | unité du leader (Cyclope, Gremlin, Éléphant) | Verrouiller | détruire la base | ralliement | améliorations de l'unité du leader | améliorations du Warthog |
| Base Covenant | amélioration de la base | Scarab | unité du leader (Garde d'honneur, Brute, Grognards kamikazes) | Verrouiller | détruire la base | ralliement | améliorations de l'unité du leader | **libre** |
| Casernes, dépôt, usines | **libre** | unité | unité | unité | détruire | amélioration | amélioration | amélioration |
| Base aérienne UNSC | **libre** | Hornet / Faucon | Vautour | **libre** | détruire | **libre** | amélioration | amélioration |

  « Verrouiller » (`TrainLock`) garde les unités formées en garnison dans la base au lieu de les envoyer sur le terrain.

- **Outils de script disponibles pour un sous-menu** (types trouvés dans les triggerscripts du jeu) :
  - `CustomCommandAdd` ajoute un bouton au menu d'*une unité précise*. Paramètres : `Unit`, `IconPosition`, `IconName`, `Cost`, `Timer`, `Limit`, textes, `Queue`, `CloseMenu`, `Persistent`, `Unavailable`, `AllowCancel`.
  - `CustomCommandCheck` détecte un clic sur ce bouton ; `CustomCommandRemove` le retire.
  - `TechActivate` / `TechDeactivate` activent et désactivent une technologie en cours de partie, donc changent les commandes visibles, **dans les deux sens**.
  - `Transform` transforme une unité en un autre type d'objet.
  - Précédent : DE utilise déjà `CustomCommandAdd` en escarmouche pour les menus des points de capture.
- **Point d'accroche** : `gamemodes.xml` attribue à chaque mode un script de monde et un script par joueur (`SkirmishWorld.triggerscript`, `SkirmishPlayer.triggerscript`). Le sous-menu s'y greffe.
- Il n'y a pas de type de commande « sous-menu » dans `objects.xml` : on le construit par script.

## 2. Le sous-menu « Forces spéciales »

### Disposition

| Emplacement | Menu normal | Sous-menu « Forces spéciales » |
|---|---|---|
| 0 | **Forces spéciales ▸** (bouton de script) | **◂ Retour** |
| 1 à 3 | troupes d'origine | troupes spéciales |
| 4 | détruire le bâtiment | détruire le bâtiment |
| 5 à 7 | améliorations d'origine | **améliorations des troupes spéciales** |

Le bouton s'ouvre avec `CloseMenu = false` : le menu reste ouvert et se redessine aussitôt. Ça se comporte comme un sous-menu.

### Deux mises en œuvre, à départager au test T-05

| | Bascule par technologie (recommandée) | Transformation du bâtiment |
|---|---|---|
| Principe | Le clic active une technologie du joueur. Elle masque les commandes normales et affiche les spéciales (`CommandEnable`) ; « Retour » la désactive | Le clic transforme *ce* bâtiment en un jumeau (`…_ops`) qui porte le menu spécial ; « Retour » le retransforme |
| Production | **Commandes natives `TrainSquad`** : file d'attente, population, ralliement et IA fonctionnent normalement | Natives aussi |
| Limite | La bascule vaut pour **tous** les bâtiments de ce type du joueur. Atténuation : retour automatique quand le bâtiment est désélectionné | Risque de perdre la file de production, les PV ou les animations à la transformation |

Si les deux échouent : boutons entièrement scriptés (`CustomCommandAdd` avec `Cost`, `Timer` et `Queue`, puis création de l'escouade par script). Ça marche toujours, mais la production est moins « native » (population et IA à gérer à la main).

### Contenu proposé des sous-menus

Les troupes des sous-menus sont **accessibles à tous les leaders de la faction**. Les héros sont limités à un exemplaire.

| Bâtiment | 1 | 2 | 3 | Améliorations (5 à 7) |
|---|---|---|---|---|
| Caserne UNSC | Spartan Alice-130 (mitrailleuse), 500, limité à 1 | Spartan Douglas-042 (roquettes), 500, limité à 1 | réservé | une chaîne par troupe |
| Dépôt UNSC | Rhino plasma, 450 | réservé (Cougar…) | réservé | |
| Base aérienne UNSC | Pélican (transport), 150 | Albatross (transport lourd, unité coupée), 250 | réservé | |
| Caserne Covenant | Élites Needler, 125 | Horde de Grognards, 200 | Rapaces tireurs d'élite, 100 | |
| Usine légère Covenant | Esprit (transport), 300 | réservé | réservé | |
| Usine lourde Covenant | réservé (char Brute…) | réservé | réservé | |

Les emplacements « réservés » accueilleront le contenu coupé à recréer (phase V-03).

## 3. Une unité par leader dans le menu de la base

L'unité du leader prend **l'emplacement 3 de la base**, sous forme de variante par leader (même mécanisme que l'emplacement 2).
« Verrouiller », qui occupe cet emplacement, est une option secondaire. Deux possibilités :
- **(a)** il passe dans le sous-menu de la base, accessible depuis l'emplacement 0 une fois la base au niveau maximum, quand l'amélioration de base disparaît ;
- **(b)** on le retire.

**Recommandation : (a).**

| Leader | Unité de base proposée | Composition | Coût | Pourquoi ce choix |
|---|---|---|---|---|
| Cutter | **Spartan Jérôme-092** (sniper), limité à 1 | 1 Spartan, 12 000 PV effectifs | 500 | Chef de l'équipe Spartan du *Spirit of Fire*, sous les ordres de Cutter |
| Forge | **Sergent Forge au volant de son Warthog**, limité à 1 | 10 500 PV, 575 DPS | 450 | Son héros, et à sa place à côté des Warthogs |
| Anders | **Professeure Anders**, limitée à 1 | 6 030 PV, 80 DPS | 250 | Héroïne de soutien, scientifique |
| Arbiter | **Élites Needler** | 2 Élites, boucliers, Needlers | 125 | Ton exemple du §5.1 ; thème Élite |
| Chef Brute | **Horde de Grognards** | 10 Grognards | 200 | Puissance du nombre |
| Prophète | **Rapaces tireurs d'élite** | 2 Rapaces | 100 | Soutien à distance |

Les améliorations de ces unités ne tiennent pas dans le menu de la base UNSC (6 et 7 pris). Elles iront à l'**Armurerie**, qui a les emplacements 0 et 3 libres. Côté Covenant, elles iront à l'emplacement 7 de la base, qui est libre.

Les leaders UNSC reçoivent des héros parce que les leaders Covenant ont déjà le leur (Arbiter, Chef Brute, Prophète), entraîné au temple. Ça rétablit la symétrie.

## 4. Coûts

Méthode : voir [troupes.md](troupes.md). La valeur de combat V = √(PV × DPS) est ajustée sur les 31 escouades d'escarmouche (R² = 0,83).
Les héros sont alignés sur les héros Covenant (400) plutôt que sur le modèle, qui les surévalue (700 à 775).
**Tout est à confirmer en jeu.**

## 5. Points à résoudre

1. **Limite d'un exemplaire pour les héros** (R-11) : mécanisme à trouver. Sinon, on la fait par script avec le paramètre `Limit` de `CustomCommandAdd`.
2. **Ressource « Power »** : rôle exact à confirmer.
3. **Icônes et textes** des boutons et des unités (U-02, M-09).
4. **IA** : elle doit pouvoir produire ces troupes, même si elle n'utilise pas les menus (A-05).
5. **Chaînes d'amélioration** des nouvelles troupes : à concevoir (3 niveaux, comme les unités d'origine).

## 6. Neutres, Flood et contenu à recréer

- Rebelles, pirates Jackals, Grunts rebelles : module « Mercenaires », recrutables en contrôlant leur base (§6.2).
- Flood (17 escouades) : faction jouable possible plus tard ; d'abord dans les modes Survie et Défense.
- Contenu coupé sans modèle (Cougar, Mongoose, Tiger, char Brute, Elite Rangers…) : emplacements réservés des sous-menus.
