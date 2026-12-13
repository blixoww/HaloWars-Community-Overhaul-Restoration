# Intégration des nouvelles troupes aux menus de production

Cahier des charges : §5.1 (unités inutilisées), §6.3 (nouvelles unités et spécialisations), §6.4 (équilibrage), §11 (modularité).
Données complètes et générées : [troupes.md](troupes.md) (`tools/roster.py`) et [inventaire.md](inventaire.md) (`tools/inventory.py`).

**Conception retenue (décisions du 13/12/2026) :**
1. Un **sous-menu « Forces spéciales »** à l'emplacement 0 de chaque bâtiment de production. Il ouvre un menu entièrement nouveau, avec ses troupes et leurs améliorations.
2. Le sous-menu ne bascule **que le bâtiment cliqué**, pas tous les bâtiments du même type.
3. **Le menu de la base n'est pas modifié.** L'unité propre à chaque leader va dans le sous-menu du bâtiment de production approprié.

---

## 1. Fonctionnement des menus (rétro-ingénierie)

- **Menu radial à 8 emplacements** (`Position` 0 à 7), déclarés dans `objects.xml` (`<Command Type="TrainSquad" Position="1">…`).
  Dans les bâtiments de production, l'emplacement **0 est libre** ; 1 à 3 = unités, 4 = détruire, 5 à 7 = améliorations.
- **Variantes par leader** : plusieurs commandes sur un même emplacement.
  - La technologie de faction (`unsc_basic`, `cov_basic`) les désactive : `subtype="CommandEnable" amount="0"`.
  - La technologie du leader (`unsc_LeaderForge`…) réactive la sienne : `amount="1"`, sur un type de bâtiment donné.
- **Recherche propre à un bâtiment** : l'amélioration de la base (`unsc_base_upgrade1`) porte le drapeau `UniqueProtoUnitInstance`.
  Son effet `<Effect type="TransformUnit">unsc_bldg_command_02</Effect>` transforme **le bâtiment qui l'a recherchée, et lui seul**. Chaque base s'améliore indépendamment.
- **Scripts** (types trouvés dans les triggerscripts du jeu) :
  - `CustomCommandAdd` / `CustomCommandCheck` / `CustomCommandRemove` : boutons sur *une unité précise* (déjà utilisés en escarmouche pour les points de capture) ;
  - `BuildingCommand` : fait former une escouade ou rechercher une technologie par *un bâtiment précis*, avec son coût et sa file d'attente ;
  - `Transform` : transforme une unité ;
  - `TechActivate` / `TechDeactivate` : bascules de technologie, mais elles valent pour **tout le joueur**.
- **Script propre à un objet** : `<Ability>nom.triggerscript</Ability>` dans `objects.xml` (ex. `cov_bldg_CapShade_01`).
  Chaque exemplaire exécute sa copie du script et retrouve « son » unité par les variables externes (`CanRetrieveExternals`).
- **Scripts de mode de jeu** : `gamemodes.xml` déclare un script de monde et un script par joueur (`SkirmishWorld`, `SkirmishPlayer`).

## 2. Le sous-menu « Forces spéciales », bâtiment par bâtiment

### Disposition

| Emplacement | Menu normal | Sous-menu « Forces spéciales » |
|---|---|---|
| 0 | **Forces spéciales ▸** | **◂ Retour** |
| 1 à 3 | troupes d'origine | troupes spéciales |
| 4 | détruire le bâtiment | détruire le bâtiment |
| 5 à 7 | améliorations d'origine | améliorations des troupes spéciales (7 ↔ troupe 1, 6 ↔ troupe 2, 5 ↔ troupe 3, comme dans le jeu) |

### Mise en œuvre, par ordre de préférence

| | Solution | Principe | Atouts | Inconnues (test T-05) |
|---|---|---|---|---|
| **S1** | **Recherche propre au bâtiment + `TransformUnit`** (mécanisme de l'amélioration de base) | Chaque bâtiment de production a un **jumeau** (`cov_bldg_barracks_01` ↔ `cov_bldg_barracks_01_fs`) : mêmes modèle, PV et propriétés, autre menu. « Forces spéciales ▸ » est une recherche gratuite et instantanée, marquée `UniqueProtoUnitInstance`, qui transforme le bâtiment en son jumeau. « ◂ Retour » fait l'inverse | Aucun script ; uniquement des données ; production 100 % d'origine ; un seul bâtiment touché | La recherche peut-elle être refaite après un aller-retour ? La transformation garde-t-elle la file de production et les PV ? |
| **S2** | **Script propre au bâtiment + `Transform`** | Le script du bâtiment ajoute le bouton en 0 (`CustomCommandAdd`) sur *son* unité ; au clic, il la transforme en jumeau, et inversement | Bascule répétable à volonté | Mêmes questions sur la file de production |
| **S3** | **Script propre au bâtiment + boutons + `BuildingCommand`** | Le script affiche des boutons pour les troupes spéciales sur *ce* bâtiment ; au clic, `BuildingCommand` lance la formation d'origine dans ce bâtiment | Pas de transformation du tout | Un bouton de script peut-il prendre la place d'une commande d'origine aux emplacements 1 à 7 ? |

La bascule par technologie de joueur (qui changeait tous les bâtiments) est **abandonnée**.

Précautions pour les jumeaux (S1, S2) :
- tout ce qui vise le bâtiment d'origine doit aussi viser le jumeau : améliorations de PV, variantes des leaders, conditions de niveau technologique, IA. Le validateur (M-04) le vérifiera ;
- le jumeau garde les mêmes `ObjectType`, pour que le jeu et l'IA le comptent comme le même bâtiment.

### Contenu des sous-menus

Chaque leader a **une unité exclusive**, placée dans le bâtiment qui lui correspond. Le reste est accessible à tous les leaders de la faction. Les héros sont limités à un exemplaire.

| Bâtiment | 1 | 2 | 3 |
|---|---|---|---|
| Caserne UNSC | Spartan Alice-130 (mitrailleuse), tous, 500, ×1 | Spartan Douglas-042 (roquettes), tous, 500, ×1 | **Leader** : Spartan Jérôme-092 (Cutter), 500, ×1 ; Professeure Anders (Anders), 250, ×1 |
| Dépôt UNSC | Rhino plasma, tous, 450 | **Leader** : Sergent Forge au volant de son Warthog (Forge), 450, ×1 | réservé (Cougar…) |
| Base aérienne UNSC | Pélican (transport), tous, 150 | Albatross (transport lourd, unité coupée), tous, 250 | réservé |
| Caserne Covenant | **Leader** : Élites Needler (Arbiter), 125 ; Horde de Grognards (Chef Brute), 200 ; Rapaces tireurs d'élite (Prophète), 100 | réservé | réservé |
| Usine légère Covenant | Esprit (transport), tous, 300 | réservé | réservé |
| Usine lourde Covenant | réservé (char Brute…) | réservé | réservé |

Les emplacements « réservés » accueilleront le contenu coupé à recréer (phase V-03) et les futures spécialisations (§6.3).

### Mise en œuvre (module `forces-speciales` v0.2)

- **Tout est décrit dans `modules/forces-speciales/conception.json`** : bâtiments, emplacements, variantes de leader, escouades, coûts, textes. `tools/gen_forces_speciales.py` en tire les patches ; le build automatique le relance à chaque fois.
- **Implémenté :** tout le tableau ci-dessus, sauf l'Albatross et l'usine lourde Covenant. L'Albatross n'a pas d'escouade dans le jeu et sera recréé (R-07). L'usine lourde n'a encore aucun contenu ; pas de sous-menu vide.
- **La campagne n'est jamais modifiée.** Chaque troupe est une **copie** `corp_…` de l'escouade d'origine, avec son coût, son temps de production, sa sortie du bâtiment et ses textes. Les héros ont aussi une copie de leur unité, avec leur propre catégorie de population.
- **Héros (R-11)** : catégories `CorpHeros` (héros du leader : Jérôme, Anders ou Forge), `CorpAlice` et `CorpDouglas`, plafonnées à 1 chez Cutter, Forge et Anders. Le Rhino garde sa catégorie `Rhino`, plafonnée à 2.
- **Améliorations (R-20)** : 3 niveaux par troupe, décrits dans `conception.json` (noms, effets, coûts). Ils sont placés à l'emplacement 8 moins celui de la troupe, comme dans le jeu : troupe en 1 → améliorations en 7. Chaque troupe a sa propre copie d'unité, donc ses améliorations ne touchent qu'elle.
- **Identifiants réservés** : objets 9901 et plus, escouades 4401 et plus, technologies 2201 et plus, textes 60001 et plus.
- **Icônes** : les données du jeu ont des icônes génériques (même le Spartan normal). L'interface de DE associe donc les icônes ailleurs, à retrouver (U-02).

## 3. Coûts

Méthode : voir [troupes.md](troupes.md). La valeur de combat V = √(PV × DPS) est ajustée sur les 31 escouades d'escarmouche (R² = 0,83).
Les héros sont alignés sur les héros Covenant (400) plutôt que sur le modèle, qui les surévalue (700 à 775).
**Tout est à confirmer en jeu.**

## 4. Points à résoudre

1. **Limite d'un exemplaire pour les héros** (R-11) : **mécanisme trouvé**, ce sont les catégories de population.
   - `gamedata.xml` déclare les catégories (`<Pops>` : Unit, Temple, Leader, Spartan, Rhino). Chaque unité a une `<Pop Type="…">` et chaque leader un plafond (`leaders.xml`) : `<Pop Type="Leader" Max="1">` pour l'Arbiter, `<Pop Type="Spartan" Max="3">` pour Cutter.
   - Proposition : une catégorie par héros (`HerosJerome`, `HerosAlice`, `HerosDouglas`, `HerosForge`, `HerosAnders`), avec un plafond de 1 chez les leaders concernés.
   - À noter :
     - les Spartans nommés comptent aujourd'hui dans la catégorie `Spartan` (3 au plus, partagés avec les Spartans normaux) ;
     - le Rhino a sa propre catégorie `Rhino`, sans plafond chez les leaders d'escarmouche : il faudra en ajouter un, sinon il ne pourra probablement pas être formé.
   - Test T-07.
2. **Ressource « Power »** : rôle exact à confirmer.
3. **Icônes et textes** des boutons et des unités (U-02, M-09).
4. **IA** : elle n'ouvrira pas les sous-menus. Elle formera ces troupes directement, par `BuildingCommand` ou par ses propres règles (A-05).
5. **Chaînes d'amélioration** des nouvelles troupes : à concevoir (3 niveaux, comme les unités d'origine) (R-20).

## 5. Neutres, Flood et contenu à recréer

- Rebelles, pirates Jackals, Grunts rebelles : module « Mercenaires », recrutables en contrôlant leur base (§6.2).
- Flood (17 escouades) : faction jouable possible plus tard ; d'abord dans les modes Survie et Défense.
- Contenu coupé sans modèle (Cougar, Mongoose, Tiger, char Brute, Elite Rangers…) : emplacements réservés des sous-menus.
