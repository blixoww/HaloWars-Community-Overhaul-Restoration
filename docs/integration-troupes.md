# Intégration des nouvelles troupes aux menus de production

Cahier des charges : §5.1 (unités inutilisées), §6.3 (nouvelles unités et spécialisations), §6.4 (équilibrage), §11 (modularité).
Données complètes et générées : [troupes.md](troupes.md) (`tools/roster.py`) et [inventaire.md](inventaire.md) (`tools/inventory.py`).

## 1. Fonctionnement des menus (rétro-ingénierie du 13/12/2026)

- **Menu radial à 8 emplacements** (`Position` 0 à 7) sur chaque bâtiment, déclarés dans `objects.xml` :
  ```xml
  <Command Type="TrainSquad" Position="1">unsc_veh_scorpion_01</Command>
  <Command Type="TrainSquad" Position="1">unsc_veh_grizzly_01</Command>   <!-- même emplacement : variante -->
  ```
  Convention du jeu : 1 à 3 pour les unités, 4 pour détruire, 5 à 7 pour les améliorations. Le 0 est libre dans la plupart des bâtiments de production.
- **Variantes par leader** : un emplacement peut porter plusieurs unités, et une seule est visible.
  1. La technologie de faction (`unsc_basic`, `cov_basic`, cachée et attribuée à tous) **désactive** les variantes :
     `<Effect type="Data" amount="0" subtype="CommandEnable" commandType="TrainSquad" CommandData="unsc_veh_grizzly_01">`.
  2. La technologie du leader (`unsc_LeaderForge`, `covenant_LeaderArbiter`…) les **réactive** (`amount="1"`) sur un bâtiment précis (`<Target type="ProtoUnit">`).
  C'est ainsi que Forge a le Cyclope, Cutter l'Éléphant et l'Arbiter ses Grognards kamikazes.
- **Menu de construction** (`unsc_bldg_socket_01`, `cov_bldg_socket_01`) : 6 bâtiments sur les emplacements 1, 2, 3, 5, 6, 7.
  Les **emplacements 0 et 4 sont libres** dans les deux factions.
- **Aucun sous-menu natif** : la liste complète des types de commande (KSoft.Phoenix `BProtoObjectCommandType`) n'en contient pas.
- **Fichiers `*_update.xml`** (`objects_update`, `squads_update`, `techs_update`) : le jeu fusionne des entrées marquées `update="true"`.
  Si ce mécanisme permet d'*ajouter* des unités sans remplacer `objects.xml` en entier, c'est la base idéale pour des modules indépendants (test prioritaire M-10).

## 2. Les « catégories » : cinq techniques

| | Technique | Place gagnée | Risque | Statut |
|---|---|---|---|---|
| **A** | Variantes par leader sur un emplacement existant | Illimitée (une variante visible par leader) | Nul : mécanisme d'origine | Prête |
| **B** | Emplacement libre 0 des bâtiments de production | UNSC : 5 (caserne 0, dépôt 0, base aérienne 0/3/5) ; Covenant : 3 (caserne 0, usine lourde 0, usine légère 0) | Nul | Prête |
| **C** | **Bâtiments-catégories** : nouveaux bâtiments sur les emplacements libres 0 et 4 du menu de construction | 2 bâtiments × 3 unités par faction | Faible : mêmes données que les bâtiments existants ; il faut un modèle (réutilisation de bâtiments de campagne ou recoloration) | À construire |
| **D** | Modes de bâtiment : une recherche gratuite transforme le bâtiment (`TransformProtoUnit`) en variante dotée d'un autre menu | Double le menu d'un bâtiment | Inconnu : la transformation est-elle réversible ? | ❓ test M-11 |
| **E** | Vrai sous-menu dans l'interface Flash (Scaleform) | Illimitée | Élevé : modifier l'interface, voire l'exe | ❓ phases U-01 / E-04 |

**Recommandation :** utiliser A et B tout de suite (données seules), C pour les nouvelles catégories (héros, forces spéciales, unités créées), D si le test réussit, et E à long terme.
C'est aussi ce qui correspond au §6.1 du cahier des charges (« nouveaux bâtiments et nouvelles spécialisations »).

## 3. Proposition d'organisation (à valider)

Méthode de calcul des coûts : voir [troupes.md](troupes.md). La valeur de combat V = √(PV × DPS) est ajustée sur les 31 escouades d'escarmouche d'origine (R² = 0,83).
« Modèle » = coût calculé ; « Proposé » = coût retenu après comparaison avec l'unité d'origine la plus proche.
**Tout est à confirmer en jeu** (tests T-xx du PLAN).

### Covenant

| Emplacement | Leader | Troupe | Composition | PV / DPS | Modèle | **Proposé** | Pop | Justification |
|---|---|---|---|---|---|---|---|---|
| Caserne, 0 | Arbiter | **Élites Needler** (`cpgn_inf_needlerelite_01`) | 2 Élites, bouclier + Needler | 2 100 / 79 | 125 | **125** | 1 | L'exemple de ton §5.1. Thème Élite de l'Arbiter |
| Caserne, 0 | Chef Brute | **Horde de Grognards** (`cov_inf_grunthorde_02`) | 10 Grognards | 5 770 / 88 | 200 | **200** | 2 | Masse d'infanterie, thème du nombre |
| Caserne, 0 | Prophète | **Rapaces tireurs d'élite** (`cpgn_inf_jackalsniper_01`) | 2 Rapaces | 800 / 170 | 100 | **100** | 0,33 | Soutien à distance |
| Usine légère, 0 | Tous | **Esprit** (`cov_air_spirit_01`), transport | 1 | 5 269 / 0 | — | **300** (+3 Power) | 0 | Coût fixé par les développeurs dans `squads.xml`, conservé |

### UNSC

| Emplacement | Leader | Troupe | Composition | PV / DPS | Modèle | **Proposé** | Pop | Justification |
|---|---|---|---|---|---|---|---|---|
| Base aérienne, 3 | Tous | **Pélican** (`unsc_air_pelican_01`), transport | 1 | 6 285 / 0 | — | **150** (+3 Power) | 0 | Coût d'origine des développeurs |
| Base aérienne, 5 | Cutter | **Albatross** (`unsc_air_albatross_01`), transport lourd | escouade à créer | 2 000 / 0 | — | **250** | 0 | Unité coupée restaurée (§5.1). Thème logistique de Cutter. Capacité de transport à vérifier |
| Dépôt, 0 | Anders | **Rhino plasma** (`cpgn_veh_scn06rhino_01`) | 1 | 14 070 / 175 | 450 | **450** | 3 | Prototype à technologie Covenant : thème scientifique d'Anders. Le coût de campagne (300) est trop bas pour l'escarmouche |
| **Nouveau bâtiment « Centre des opérations spéciales »** (construction, 0), emplacement 1 | Cutter / Forge / Anders | **Spartan nommé** : Jérôme-092 (sniper) / Alice-130 (mitrailleuse) / Douglas-042 (roquettes) | 1 | 12 000 / 500 à 600 | 700 à 775 | **500**, limité à 1 | 2 | Le modèle surévalue les héros. Aligné sur les héros Covenant (400) plus une prime de bouclier |
| Centre des opérations spéciales, 2 | Forge / Anders | **Héros du leader** : Sergent Forge / Anders | 1 | 10 500 / 250 ; 6 030 / 80 | 475 ; 200 | **400 ; 250**, limité à 1 | 1 | Symétrie avec les leaders Covenant, qui ont leur héros. Cutter n'a pas de modèle sur le terrain : son emplacement reste à définir |
| Centre des opérations spéciales, 3 | — | Réservé | | | | | | Pour les unités créées plus tard (Cougar, Mongoose…) |

Points à résoudre avant d'implémenter :
1. **Limite d'exemplaires des héros.** Les héros Covenant sont uniques, mais le mécanisme n'apparaît ni dans `squads.xml` ni dans `objects.xml` (piste : leaders.xml ou un code moteur). Tâche R-11.
2. **Ressource « Power ».** Certaines escouades coûtent aussi du Power (Spartan 1, Scorpion 2, Pélican 3). Son rôle exact en jeu est à confirmer avant de l'utiliser.
3. **Icônes et noms.** Les unités de campagne ont un nom ; il faut vérifier qu'elles ont une icône de menu et un texte d'aide (U-02, M-09).
4. **IA.** Chaque troupe ajoutée doit être connue de l'IA d'escarmouche (A-05), sinon seul le joueur l'utilisera.

### Neutres et Flood (non attribués pour l'instant)

- **Rebelles, pirates Jackals, Grunts rebelles** : module « Mercenaires » proposé. Ils seraient recrutables en contrôlant leur base sur la carte, ce qui sert aussi le §6.2 (contrôle de zones stratégiques).
- **Flood** : 17 escouades complètes. En faire une faction jouable demanderait un leader, une interface et une IA : projet distinct, à évaluer plus tard (scénarios Survie et Défense en priorité).

### Contenu coupé sans modèle 3D (création nécessaire, phase V-03)

Cougar, Mongoose, Tiger, Falcon, Fox Cannon, char Brute, Elite Rangers, Gargoyle, Gorgon, Grunts lourds, Hydra.
Ils occuperont les emplacements réservés des bâtiments-catégories.
