# HALO WARS — Community Overhaul & Restoration Project
### Plan directeur et suivi d'avancement

Ce document est la **source de vérité** de l'avancement. Il est tenu à jour à chaque session.
Le **cahier des charges** est [projet mod Halo Wars.md](projet%20mod%20Halo%20Wars.md), à la racine du projet. Les décisions de l'utilisateur ci-dessous priment sur lui.

**Statuts :** ✅ fait · 🧪 fait, à tester en jeu · 🔧 en cours · ⬜ à faire · ❓ faisabilité à établir · ⛔ abandonné ou clos

**Version actuelle — 0.41.0** · Remaniée · forces-speciales 0.13.1 · batiments 0.8.1 · conditions-victoire 0.6.1 · regles-partie 0.2.0 · remaster 0.5.0 · textures-hd 0.3.0 · version.dll (couleurs).

---

## Point de reprise — v0.41.0 🧪

**V-02 • Ombres.** Le nouveau shader pixel `modules/remaster/ombres.hlsl` filtre les deux moments de profondeur de la passe directionnelle VSM sur cinq échantillons. Le poids décroît aux ruptures de profondeur pour limiter les fuites de lumière. Le shader de feuillage compare quatre voisins en plus du centre sur la même cascade, uniquement si Vent et Ombres sont actifs. Les autres passes restent inchangées. Sur une ressource FXB inconnue, l’installateur garde le fichier d’origine. Direct3D 11 WARP a accepté les quatre programmes. Le test de déplacement du feuillage aux deux instants de la 0.40.0 donne encore les mêmes positions dans les trois passes de sommets.

**V-02 et V-08 • Eau.** `tools/hwtools/eau.py` superpose trois trains d’ondes périodiques aux normales BC5 de chaque trame des quatre séquences XPR de 30 images. Les variations sont adaptées à l’océan, aux lacs et à la rivière. Six surfaces reçoivent un réglage de la puissance spéculaire, de la netteté, de la réflectivité et de la réponse angulaire de Fresnel dans leurs matériaux UGX. Le shader paramétrique partagé avec les autres modèles reste intact. Les reflets utilisent l’environnement existant. Aucun calcul de miroir dynamique des unités. Les masques de rive, la transparence et les collisions restent inchangés.

**V-05 et V-07 • Arbres.** `tools/hwtools/arbres.py` produit 23 animations Idle pour les pins, palmiers et arbres des marais à partir d’une piste UAX locale vérifiée. Le tronc entier pivote autour de la racine, sans translation ni articulation individuelle des branches. Les courbes durent entre 4,6 et 6,56 secondes. L’animation est indépendante de gAnimTime et compatible avec les deux densités de sous-bois. Vérifier si le moteur lit les animations des décors statiques et si les accessoires de pied suivent correctement.

**Contrôles 0.41.0.** 70 tests réussis, aucune nouvelle référence cassée. Options vérifiées isolément à 50 % sur les archives Steam. L’exécutable a exporté 734 fichiers du remaster, dont 728 identiques à la compilation cumulative et six textures qui concordent après application du traitement HD.

**Réglages**. Vagues, Reflets, Ombres et Arbres sont actifs par défaut et indépendants. Intensité à zéro coupe le remaster. Les changements de ressources partagées peuvent aussi être visibles en campagne. Les musiques et le retrait des gardes sont préservés. Rendu réel, activation du filtre VSM et coût en partie à confirmer par T-36 et T-37.

## Historique — v0.40.0 🧪

**V-02, V-03, V-05 et V-07 • Feuillage animé.** Le module Remaster visuel compile le fichier `modules/remaster/feuillage.hlsl` en trois programmes de sommets Direct3D 11 (éclairage par sommet, normales pour éclairage par pixel et ombres). Deux oscillations déphasées traversent les touffes selon leur position. Les tiges plient avec la hauteur, la normale suit la courbure et la base à hauteur zéro reste fixe. L’éclairage par sommet ajoute une légère transmission à contre-jour. Le vent concerne les plantes du terrain, pas les arbres UGX. Onze tables XTT d’escarmouche mentionnent des ensembles de feuillages, dont Blood Gulch, Fort Deen et Labyrinth.

**Compatibilité PC.** `tools/hwtools/vent.py` vérifie l’empreinte de la ressource Steam, compile en Shader Model 5 avec D3DCompiler 47 et compare les signatures avant remplacement. Les cinq programmes pixel et les autres données FXB sont conservés. Une version inconnue ou une compilation impossible laisse les shaders d’origine en place et inscrit un diagnostic. Les options Vent et Sous-bois sont indépendantes de la végétation statique de la 0.39.0. Intensité à zéro coupe tout le remaster. En cas d’anomalie, décocher Vent et mettre à jour.

**Densité.** `tools/hwtools/sous_bois.py` ajoute un accessoire décoratif par variante sélectionnée sur la racine du modèle. Six modèles du jeu couvrent herbes, touffes, buissons, végétation de marais, galets et basalte. Les ressources nécessaires sont lues localement. Aucun ajout d’objet de simulation, de collision ni de fichier de scénario. Les visuels partagés peuvent aussi affecter la campagne. Les tables SC2 reliées aux visuels par objects.xml donnent 1 546 placements potentiels sur 13 cartes pour 17 variantes par défaut, 3 582 pour 36 variantes avec Sous-bois étendu. Il s’agit du cumul des cartes, pas d’un nombre de modèles affichés simultanément. Le mode étendu est désactivé par défaut.

**Vérifications.** 66 tests automatisés réussis et aucune nouvelle référence cassée. Export de 688 fichiers depuis l’exécutable sur les archives Steam. Les 682 fichiers identiques et les six textures retraitées par Textures HD dans l’édition complète ont été vérifiés. Essai hors jeu sur Direct3D 11 WARP avec capture des positions de dix sommets. Pour les trois programmes, avec le temps fourni à 0 puis 0,95, la pointe de hauteur 2,25 se déplace de 0,09747 en X et 0,09180 en Z. La racine demeure fixe. Le jeu doit encore confirmer le chargement du fichier FXB depuis le mod et la progression de gAnimTime à l’offset 584 du tampon b4. La variable était déclarée mais inutilisée dans les passes d’origine. Ne pas considérer le vent validé en jeu avant T-34. Le module Bases vivantes reste retiré et les musiques sont conservées.

## Historique — v0.39.0 🧪

**V-02, V-07 et V-08 • Végétation et matières.** Remaniée conserve le retrait de Bases vivantes en 0.38.0. Les musiques ont été entendues en jeu par Valentin. Les réglages audio, les banques et les fichiers natifs restent inchangés dans ce lot.

- **Végétation** modifie les silhouettes de neuf ensembles de plantes. La déformation augmente avec la hauteur, évase les touffes et incline les pointes selon la variété. Les normales et les limites sont recalculées. Les UV, les racines, la transparence et le nombre de sommets sont conservés. Les couleurs BC7 des feuilles sont ajustées sans toucher aux masques d’opacité. Le terrain garde ses emplacements d’origine. Aucun nouvel obstacle ou objet de simulation.
- **Sols naturels** travaille 61 matières en 1 024 pixels. Les prairies, les sols humides, la roche et la terre, la neige et les zones Flood ont des réponses différentes. Les variations périodiques de couleur suivent les mêmes coordonnées sur les différents niveaux de détail. Les canaux de relief BC5 et de réflexion BC1 sont traités lorsqu’ils sont présents et compatibles. Les dimensions, les formats et les sélecteurs de compression restent identiques. Les couches de terrain restent compatibles entre elles.
- **Lumière naturelle** ajuste sur 18 cartes la largeur des reflets, les ombres du terrain, le rebond de lumière, l’occlusion ambiante et la diffusion des hautes lumières. Six profils climatiques s’appuient sur les paramètres GLS des shaders existants. Aucun shader compilé remplacé, aucune injection graphique. Le réglage Intensité pilote ces trois options du Remaster. À zéro, le module ne produit aucun fichier.
- **Feuillages** dans Textures HD agit séparément sur les textures compatibles des arbres, palmes et touffes. La couleur est calculée après l’agrandissement éventuel. Le réglage reste indépendant du remaster et de la résolution maximale. Les textures et plantes partagées peuvent également changer en campagne.

**Contrôles.** 64 tests automatisés réussis et aucune nouvelle référence cassée. Les 649 fichiers du remaster exportés par l’exécutable et 28 textures de décors recalculées depuis Steam concordent avec la compilation. Les sols comprennent 61 diffuses, 59 cartes de normales et 40 cartes spéculaires (145,4 Mio sur disque). Les 18 tables de terrain XTT référencent chacune des matières traitées. T-33 reste à vérifier en jeu, notamment l’utilisation effective des surcharges de feuillage, l’échelle, la lisibilité et la répétition des motifs. Prochaine étape après comparaison en partie, étudier la densité locale et le mouvement des végétaux sans modifier les trajets.

## Historique — v0.38.0 et v0.37.0 🧪

**0.38.0** — Module **Bases vivantes retiré** à la demande de l’utilisateur (19/12) : plus de Marines ni de drones décoratifs devant les QG, plus d’effets d’activité sur les bâtiments (`tools/hwtools/vie.py` supprimé). Le paragraphe « Vie des bases » ci-dessous est caduc ; T-32 clos.

**0.37.1** — Noms en jeu sans tiret long : « CASERNE (FORCES SPÉCIALES) », « MÉGATOURELLE (LONGUE PORTÉE) »… Test des tourelles aligné sur leurs modèles propres. Retour de l’utilisateur (19/12) : musique MCC en jeu OK, Mégatourelle défend bien la base.

**R-04, G-04 et V-03 • Défenses.** Les trois variantes UNSC reprenaient la même séquence de mitrailleuse malgré les tactiques de campagne distinctes. Les quatre variantes ont maintenant leur propre tête 3D, leur propre visuel de chantier, une tactique privée et un projectile distinct (DBID 10111 à 10114). La case 0, les tourelles ordinaires et la Mégatourelle restent inchangées.

| Variante | Tête et tir programmé | AttackRate | Vitesse | Son emprunté au jeu |
| --- | --- | ---: | ---: | --- |
| Mitrailleuse lourde | Trois tubes, trois traceurs dorés | 0,32 | 145 | Tourelle UNSC |
| Canon lourd | Tube à frein de bouche, un obus orange à effet de zone | 3 | 105 | Scorpion |
| Rebelle | Deux tubes décalés sur un bâti asymétrique, deux tirs rouges | 0,95 | 90 | Gauss du Warthog |
| Spectre | Deux mâchoires articulées, quatre impulsions cyan et violettes | 0,72 | 80 | Shade |

Les valeurs décrivent les fichiers du jeu. Le nombre de départs correspond aux événements Attack par animation. Mesurer la cadence et les dégâts réels en partie. Les DPS déclarés, les catégories de dégâts et les priorités de cible proviennent des armes de campagne. Les tirs partent du point de lancement du squelette existant, y compris pour les tubes multiples.

`tools/hwtools/arsenal.py` produit les volumes, leurs UV, les textures de couleur, de réflexion et de relief, puis la vignette du menu et du portrait. Le socle, les articulations, les mouvements UAX et la construction restent ceux de chaque faction. Les trois niveaux d’amélioration conservent la même tête et la même séquence par variante. `tools/hwtools/tourelles.py` synchronise les événements de tir, le son et l’éclair. La géométrie est générée localement à l’installation.

**V-05, V-14 et V-15 • Vie des bases.** L’activité autour des bâtiments de la [démo E3 2007](https://www.halopedia.org/Halo_Wars_E3_2007_Demo#Base_building) inspire les équipes de garde. Les trois niveaux du QG UNSC accueillent un Marine debout et un autre accroupi qui fait des signes. Deux drones stationnent au QG Covenant. Ce sont des modèles animés sans unité, population ni collision supplémentaire. Le réglage de densité réduit l’équipe à un membre. Les modèles, textures et animations nécessaires aux drones sont lus dans les archives de campagne du joueur puis inclus en escarmouche. La texture HD est conservée si elle est disponible. Des effets temporaires suivent les animations existantes de sortie, recherche et amélioration sur 19 visuels de bâtiments. Les options Personnel et Activité sont indépendantes.

**Vérifications.** 62 tests automatisés réussis, aucune nouvelle référence cassée. Export de contrôle de l’exécutable sur les modules Bâtiments et Bases vivantes, 120 fichiers. Les 60 fichiers comparés (visuels, matériaux, maillages, icônes, effets et tactiques) sont identiques à ceux de la compilation cumulative. Les huit visuels de tourelles et projectiles ont leurs dépendances en escarmouche, y compris avec la station de soin désactivée. Les modes sans personnel et à densité réduite ont été vérifiés sur les archives Steam des deux camps. T-21 et T-32 restent à faire en jeu, notamment pour l’échelle, les trajectoires, la visibilité en brouillard de guerre et la charge en 3 contre 3. Prochaine étape après ces essais, ajuster les positions et le rythme puis étudier les exercices devant les casernes et les mouvements de véhicules. Les équipes actuelles restent à leur poste.

## Historique — v0.36.0 🧪

**S-01 à S-03 • Musique en jeu.** La banque Steam `music.bnk` version 113 contient une hiérarchie HIRC qui relie `play_in_game` aux états de `data/soundinfo.xml`. Le jeu gère le passage du calme aux trois variantes de bataille. Le mod reconstruit localement les données PCM stéréo 48 kHz de 34 paires de médias, dix pour l’état standard et huit pour chacune des variantes. Les durées, points d’entrée, transitions et identifiants restent inchangés. Certaines séquences de bataille A sont référencées par un autre état de la même banque. Des missions utilisant ces mêmes médias peuvent aussi changer de musique. Les menus et les voix ne sont pas ciblés.

Les deux couches d’une paire reçoivent le même mix à gain limité. Les contrastes entre couches d’origine sont perdus. Les extraits courts peuvent couper une phrase musicale. Vérifier en partie les niveaux, les enchaînements et la répétition des passages. La sélection privilégie ODST, avec des extraits de Reach et Halo 3 selon les jeux présents. Le nom Skyline n’est pas confirmé. La lecture intégrée n’utilise ni capteur sonore ni lecteur externe.

**Installation**. Case « Musique MCC en jeu », remplacement atomique de `Sounds.pck` après validation et sauvegarde via lien NTFS. Le journal enregistre les deux empreintes SHA-256. Décocher puis mettre à jour ou désinstaller pour restaurer. Le dossier d’export manuel exclut la banque. Le code refuse les formats et contenus musicaux inconnus. Prévoir un retour à la banque d’origine avant changement de version Steam.

**V-07 et V-08 • Décors et atmosphère.** Les [galeries du site Halo Wars archivées par Halopedia](https://www.halopedia.org/Archive%3AHalowars.com/Galleries) donnent des références pour les environnements et les captures de 2008. Autre piste technique pour les particules, la [présentation de Bungie à la GDC sur les effets de Reach](https://www.gdcvault.com/play/1014348/halo-reach-effects). Les données utilisées sont celles de la copie locale. Les variations de vitesse, de taille et d’opacité distinguent les flocons, les brumes, les cascades et les poussières. Les cartes conservent leurs propres émetteurs et leur densité. Pas de changement de relief ni d’ajout de végétation.

**Vérifications locales.** 60 tests réussis, édition de 1 303 fichiers et aucune nouvelle référence cassée selon le validateur. Le diagnostic du .exe a reconstruit, réinstallé et restauré une copie temporaire de Sounds.pck. Les octets hors des 68 plages ciblées restent identiques. La restauration restitue le SHA-256 initial. Les 376 textures HD (100 précédentes, 255 décors et 21 Flood ou Forerunners) conservent leurs niveaux d’origine octet pour octet, pour 341,2 Mio supplémentaires au total. Vingt fichiers d’effets d’environnement modifiés. Le jeu réel est resté intact.

**Contrôle en jeu à faire.** Fermer le lecteur, remettre la musique du jeu à un niveau audible, lancer une partie via Steam, écouter après l’introduction puis lors d’une attaque soutenue et au retour au calme. Comparer les décors de Frozen Valley et d’Arcadia à plusieurs niveaux de zoom. Relever les éventuelles saccades et vérifier la lisibilité des unités.

## Historique — v0.35.0 🧪

**Infirmerie M-07 • R-04, R-15 et V-03.** La géométrie de la station est définie dans `tools/hwtools/poste.py`. Deux ailes vitrées, un sas central, une voie d’accès et un poste de veille. La circulation lisible des bases E3, les abris militaires de Reach et les vitres colorées d’ODST ont guidé le dessin. Il s’agit d’une création originale. Le socle logique, le squelette, l’animation du chantier et la physique proviennent toujours de la plateforme du jeu. Les sections rigides 78 et 94 reçoivent chacune les 960 sommets et 504 triangles du poste. Les autres triangles sont neutralisés. Les états de dégâts ne présentent donc plus de destruction progressive du maillage. Contrôler les transitions en jeu.

La peinture, les reflets et le masque de couleur sont générés en 2K, avec une normale neutre. Le portrait et la roue utilisent `art/ui/flash/shared/textures/corp/poste_medical.ddx`, projection du même atlas et du même maillage. Le soin et les deux spécialisations gardent leurs réglages. Le rendu de la vignette est statique.

**Audio • S-02 et S-03.** Bouton « Jouer + musique MCC » ou option `--jouer-mcc`. Lancement par Steam si nécessaire. Sur cette installation le catalogue contient 20 flux dont 11 d’ODST. Les titres abrégés viennent des noms internes. Le lecteur démarre par Original Rain, puis BIA au premier combat si ces flux sont présents. Les deux génériques restent en lecture manuelle. Les extraits sont lus directement depuis MCC.

Le lecteur interroge le niveau de la session Windows du jeu sur la sortie multimédia par défaut via `niveau.dll`, chargée uniquement par le lecteur. Aucun échantillon du son du jeu n’est enregistré. La détection utilise huit pics en trois secondes, un seuil réglable de 18 % par défaut, un retour après 18 secondes sans salve et un fondu croisé de deux secondes. Les voix, menus et cinématiques peuvent déclencher un changement. Sans session détectée, le mode automatique revient au calme et les commandes manuelles restent accessibles. Le lecteur ne reçoit pas les événements du moteur. Il doit rester ouvert. Baisser uniquement la musique d’origine.

**Vérifications.** 52 tests réussis. Édition de 1 007 fichiers, aucune nouvelle référence cassée. Export du .exe identique pour les sept fichiers du modèle et de la roue. Diagnostic de 20 flux (56 min 50 s au total). Sonde vérifiée sur un flux de test silencieux et en absence de jeu. Test du bouton sans démarrer Steam. Diagnostic silencieux avec de vrais flux MCC et des niveaux simulés. À tester en jeu avec la station, la roue et les deux spécialisations, puis une partie calme suivie d’une bataille. Vérifier le réglage de seuil, les transitions, la sortie du jeu et les changements de périphérique.

## Historique — v0.34.0 🧪

**Station médicale UNSC — R-04, R-13, R-15 et V-08**. La 0.33.0 utilisait encore la silhouette de l’armurerie. Le principe du pad de réparation des démos (annexe A) inspire cette adaptation. Le modèle référencé par repairpad_01.vis est absent de la copie locale. Le module Bâtiments utilise donc la plateforme logistique basse, avec son bras, son chantier et ses pièces destructibles. Le survol de livraison, le revenu, les catégories de ravitaillement et l’annonce de construction logistique ont été retirés. Coûts, rayon, soins et spécialisations restent inchangés.

**Matériaux**. Lors de la compilation, tools/hwtools/infirmerie.py crée une variante UGX locale et trois textures originales 2K (peinture, reflets, dalle). Les normales et couleurs de joueur restent celles du modèle. La station et ses spécialisations utilisent les mêmes marquages. Aucune réécriture des matériaux de la plateforme standard. Le module Textures HD est indépendant.

**Vérifications**. 48 tests réussis, édition cumulative de 1 005 fichiers, aucune nouvelle référence cassée. Export du module seul depuis le .exe vérifié. Les cinq fichiers du dossier art/corp/soin sont identiques à ceux de l’édition complète. Aperçu 3D hors moteur, avec matériaux secondaires simplifiés et pose statique. Des marquages peuvent se répéter aux bords des dalles.

**À tester en partie**. Construire côte à côte armurerie, station et plateforme de ravitaillement. Vérifier la montée depuis le socle, le chargement du modèle, la croix vue du dessus, les couleurs des joueurs, les mouvements du bras sans livraison, le revenu inchangé et le soin après chaque spécialisation. Examiner les dégâts, la démolition et la reconstruction.

## Historique — v0.33.0 🧪

**Remaniée est cumulative.** Les sélections personnalisées sont conservées. Vérifier les cases Forces spéciales, Bâtiments, Remaster visuel et Textures HD. Démarrer une nouvelle escarmouche après mise à jour.

- **Production des QG** — Les deux technologies de commandes cachées étaient activées ensemble. Chaque IA déverrouille désormais celle de son chef. La formation directe et les recherches ciblent le modèle exact du bâtiment possédé à chaque niveau, en plus du contrôle de civilisation. Les listes et menus compilés séparent les factions. Le cas du Warthog signalé en partie reste à reproduire après correction.
- **R-04 et G-04** — Les modèles 3D référencés par les deux visuels de la mission 11 manquent dans les archives locales. Les quatre variantes reprennent le chantier et la silhouette de la tourelle de leur faction, avec leurs tactiques propres. La station de soin et ses deux spécialisations reprennent le socle, le décalage et la rotation de l’armurerie. Le symbole médical provient de l’effet de réparation et apparaît sur le modèle achevé.
- **V-08** — Sur cette extraction, 100 textures opaques DXT1 sur 126 candidates reçoivent un niveau rapproché doublé par interpolation Lanczos et accentuation légère. Les niveaux originaux sont conservés octet pour octet. Surcoût disque de 87,8 Mio pour les nouveaux niveaux. Plafond réglable à 1 024 ou 2 048 pixels. Il reste à évaluer le gain au zoom maximal et la consommation vidéo.
- **Bases vivantes** — 22 visuels de bâtiments finis et cinq effets. Vapeur, balises et étincelles côté UNSC, flux et prismes côté Covenant. Les effets suivent les points du modèle. La densité et chaque faction se règlent séparément. Personnel animé et refonte de la disposition des socles restent à étudier.
- **S-02** — Bouton « Musiques MCC… » de l’installateur. Lecture locale indépendante avec fondus, pause, volume et enchaînement. 15 flux décodés sur cette copie Steam de Halo 3, ODST et Reach, environ 48 min 32 s. Les noms courts peuvent désigner des extraits. Aucun fichier musical distribué. Halo 2, Halo 4, identification de Skyline et musique adaptative restent ouverts.

**Vérifications locales** — 47 tests réussis, aucune nouvelle référence cassée selon le validateur (15 déjà absentes du jeu de base). Les 1 001 fichiers compilés depuis les sources extraites sont identiques à ceux produits depuis les archives Steam et par l’export du .exe. Diagnostic silencieux réussi sur les 15 pistes. Les essais ne couvrent ni la sortie sonore ni le moteur en partie.

**Contrôle en jeu à faire**

1. Jouer contre une IA de l’autre faction puis inverser les rôles. Vérifier le menu normal, les deux pages de Forces spéciales et les unités produites aux trois niveaux. Attendre la première production IA, réglée par défaut à cinq minutes. Contrôler notamment le Warthog standard et le transport.
2. Construire, sélectionner et recycler les quatre variantes. Observer leur sortie et leur animation. Vérifier la station du début du chantier à la fin, les deux spécialisations et le soin d’une unité alliée.
3. Comparer les deux factions en vue rapprochée et en bataille chargée. En cas de ralentissement, désactiver la seconde animation puis réduire le plafond HD. Vérifier la lecture MCC, la pause et le changement de piste avec le jeu ouvert.

## Historique — v0.32.0, première passe du remaster 🧪

**Édition Remaniée** — Le module `remaster` est inclus par défaut. En cas de sélection personnalisée antérieure, vérifier la case « Remaster visuel — éclairage et effets ». Aucun changement de statistiques, de scripts de partie ou de son dans ce lot. Les réglages de cartes ne concernent que l’escarmouche. Les particules et dégâts partagés sont aussi visibles en campagne si le moteur charge les fichiers modifiés.

- **V-02** — 18 fichiers GLS adaptés en six ambiances. Ambre (Blood Gulch, Beasley's Plateau, Labyrinth), givre (Frozen Valley, Glacial Ravine, Terminal Moraine, Tundra), aurore (Fort Deen, Pirth Outskirts, Beacon Hill), canopée (Baron, Crevice, Release, Exile), crépuscule (Red River, The Docks), acier (Repository, Chasms). Teintes, relief, inclinaison solaire, éclairages locaux, brume et flou de profondeur ajustés. Deux sources fixes ambre et bleue orientées selon chaque position de départ, sans ombre supplémentaire. Les points ne suivent pas le QG. Contrôler leur placement. LGT binaires inchangés.
- **V-01, V-09, V-10** — 425 effets d’origine ajustés selon le rôle des émetteurs. Impacts et pouvoirs (183), bases et construction (87), véhicules (56), incendies (53), énergie (46). Dans 30 effets, un second anneau atténué apparaît après 0,16 s. Huit effets de balises reçoivent un halo. Ni cadence ni plafond des émetteurs existants ne sont augmentés. Les durées prolongées et les couches supplémentaires peuvent augmenter la charge graphique.
- **V-04** — Variante de fumée légère reconstruite localement, fixée au point de l’incendie du stade suivant. Sept modèles concernés (Warthog, Gremlin, Rhino, Ghost, Wraith, Banshee, Vampire). Seuils et disparition après réparation à vérifier.
- **Réglages** — Intensité de 0 à 100. À 0, aucun fichier du module. Pour alléger, essayer 55, désactiver le balisage et les particules prolongées. Chaque famille est désactivable. Les ressources sont produites chez le joueur par `tools/hwtools/remaster.py`. Aucun fichier graphique du jeu dans le dépôt.
- **Contrôles** — 42 tests réussis, aucune nouvelle référence cassée selon le validateur. Reconstruction depuis les archives Steam identique sur les 900 fichiers. Par rapport aux quatre modules précédents, 451 fichiers graphiques ajoutés et 449 fichiers inchangés. Présence du module et de son code vérifiée dans l’installateur. Profil allégé compilé. Aucun test de rendu ou de performance en jeu à ce stade.
- **Suite** — T-21 à T-31 en fin de série. Vérifier la priorité des fichiers libres sur les ressources compilées et les éclairages précalculés avant d’étendre le rendu. Poursuivre S-01/S-02, E-03, les textures et les décors animés. Pas de ray tracing.

### Préparation audiovisuelle en v0.31.0

Cette étape ajoute un outil de diagnostic et précise le périmètre. Aucun changement de rendu ou de musique dans le jeu.

- **S-01 / S-02 en cours** — `.venv\Scripts\python.exe tools/audio_inventory.py --search skyline` lit les index locaux sans extraire de média. Résultats et limites en annexe C.
- **Suite audio** — Identifier les événements musicaux de Halo Wars, relier les segments musicaux d’ODST aux scènes et valider à l’écoute un premier extrait. Tester une transition réversible, puis mesurer les coupures, les répétitions et le volume par rapport aux dialogues.
- **Suite visuelle** — Prototype sur une carte témoin (annexe C). E-03 reste prévu pour les murs et la pose libre. Les essais T-21 à T-27 restent à faire.

### Lot précédent — v0.31.0

**R-13 🧪** — Chaque bâtiment ajouté sur un emplacement ordinaire propose deux recherches exclusives en cases 1 et 2. La recherche transforme uniquement l’exemplaire sélectionné (`UniqueProtoUnitInstance` et `TransformUnit`). La variante conserve la démolition en case 4. Le choix reste acquis jusqu’à démolition ou destruction. Valeurs provisoires, sans automatisation pour l’IA.

| Bâtiment | Case 1 | Case 2 |
|---|---|---|
| Station de soin | Soins intensifs, débit de 100 à 150 (200, 25 s) | Soins étendus, rayon de 30 à 45 (200, 25 s) |
| Mégatourelle | Longue portée, vision et portée de 95 à 120 (350, 35 s) | Impact étendu, rayon de 8 à 12 (350, 35 s) |
| Générateur blindé | Bastion, de 10 000 à 15 000 PV pour le bâtiment seul (250, 30 s) | Poste de veille, vision de 55 à 100 (150, 20 s) |

- L’option `specialisations` du module Bâtiments affiche les recherches par défaut. Les variantes partagent le modèle du bâtiment de départ. Leurs noms, descriptions et icônes de recherche distinguent les choix.
- **Vérifié** — 33 tests réussis, aucune nouvelle référence cassée. Les quatre modules et la DLL sont dans l’installateur. Les quatre tourelles, les trois bâtiments et les six recherches figurent dans la compilation et l’export manuel. Installation directe de la 0.31.0 possible. Vérifier les réglages repris de la dernière installation.
- **Suite** — Étude des murs d’énergie et de la pose libre (E-03). Essais T-21 à T-27 groupés en fin de série. Aucun essai en jeu réalisé pour ce lot.

### Lot précédent — v0.30.0

- **G-04 / R-13, lot 3 🧪** — Générateur blindé Covenant en case 4 des emplacements ordinaires. Valeurs provisoires de 450 ravitaillements, niveau 2, 45 s et 10 000 PV. Activation et coût indépendants. Modèle et icône du générateur standard (case 3, 5 000 PV). Pas d’ajout à la liste de construction de l’IA.
- La variante garde le bouclier de base existant. Seul le générateur est blindé. Sa tactique distincte fixe `DeflectTimeout` à 20 au lieu de 30. L’effet exact du délai et le cumul restent à mesurer (T-24).
- **Vérifié** — 32 tests réussis, dont les huit combinaisons d’activation des trois bâtiments. Le générateur et le bouclier d’origine sont inchangés. Validation sans nouvelle référence cassée. Les huit cases Covenant sont distinctes dans la compilation et l’export manuel. Installateur local généré.

### Lot précédent — v0.29.0

- **R-04 / G-04, lot 2 🧪** — Case 0 des emplacements de bâtiment ordinaires. Station de soin UNSC (350, niveau 2, 35 s) et Mégatourelle Covenant (800, niveau 3, 60 s). Coûts provisoires et activation indépendante dans l’installeur. Les mini-bases et les listes de construction de l’IA restent inchangées pour ce lot.
- La station reprend le soin de zone de l’aiguille Forerunner, sans renfort. La Mégatourelle utilise une attaque automatique au sol avec le projectile du Wraith. Le pouvoir manuel de campagne `CovUnitMegaTurret` n’a pas de définition dans `data/powers.xml`. Les tactiques du mod sont isolées dans des fichiers distincts.
- **Vérifié** — 32 tests réussis, dont les quatre combinaisons d’activation. Aucune nouvelle référence cassée selon le validateur. Objets sources et générateur de bouclier d’origine inchangés dans l’édition compilée. Installateur et export manuel générés localement. Aucune validation en partie à ce stade.

## Décisions de l'utilisateur (périmètre arrêté)

Ces points sont tranchés : ne pas les reproposer sans demande explicite.

| Sujet | Décision | Date |
|---|---|---|
| Direction audiovisuelle | Remaster modulaire, musiques et éléments des autres Halo, sans ray tracing. Voir annexe C. | 16/12/2026 |
| Éditions | Une seule édition, la **Remaniée** (Classique+ et Étendue retirées) | 14/12/2026 |
| Troupes et véhicules | **Liste close** : les 42 troupes actuelles (dont celles reprises d'All The Units). Aucune nouvelle troupe, variante d'infanterie ou de véhicule | 16/12/2026 |
| Troupes à garder | Élites Needler (Arbiter) et Horde de Grognards (Chef Brute), case 1 de la caserne Covenant ; Spartans Alice, Douglas et Jérôme à la caserne UNSC | 15/12/2026 |
| Troupes retirées | Police d'Arcadia, Warthog Spartan, Warthogs de reconnaissance et de transport (première version), Spartan Oméga, Badger | 15/12/2026 |
| Modes de jeu | **Liste close** : ANÉANTISSEMENT et ROI DE LA COLLINE. Aucun autre mode (Domination, Survie, Conquête, Guerre totale… abandonnés). Mode « Défense » refusé | 16/12/2026 |
| IA | **Gardées** : l'IA des deux modes ajoutés, et la formation + l'amélioration des troupes du mod par l'IA. **Retirées** : IA tactique (contre-unités, cibles prioritaires, attaques, cible commune entre alliés, repli des héros) | 16/12/2026 |
| Difficulté, économie, combat | **Retirés** : niveaux d'IA au-delà de Légendaire, réglages « Économie » et « Combat » par IA, réglages de ravitaillement, vitesses, population et coûts, réglages « Points de vie » et « Dégâts » des troupes du mod | 16/12/2026 |
| Bases vivantes | **Retiré** : personnel décoratif (Marines, drones) devant les QG et effets d'activité des bâtiments. Ne pas reproposer | 19/12/2026 |
| Réglages | Dans les menus du jeu quand c'est possible, sinon dans les réglages des modules de l'installeur. Aucun message de débogage en jeu | — |

---

## Principes d'architecture

1. **Aucun fichier de Microsoft dans le mod.** Le mod est distribué sous forme de patchs et de contenu original. L'installeur le reconstruit sur la machine du joueur à partir de *sa* copie du jeu.
2. **Modulaire (§11).** Une fonctionnalité = un module (`modules/<id>/`), qui modifie les XML par opérations de patch. Chaque module se désactive à part ; ses options sont des réglages de l'installeur.
3. **Une édition, la Remaniée** (`editions/remaniee.json`), personnalisable par les cases des modules.
4. **Priorité au contenu existant et à la compréhension du moteur (§11)** ; le moteur n'est modifié (DLL native) que pour ce que les données ne permettent pas.
5. Chargement officiel du jeu via `%LOCALAPPDATA%\Halo Wars\ModManifest.txt` ; outillage maison en Python porté de sources ouvertes (KSoft.Phoenix, MIT).

---

## Phase 0 — Fondations : outillage et connaissance du jeu

| ID | Tâche | Statut | Notes |
|---|---|---|---|
| F-01 | Structure du projet, dépôt git, environnement Python | ✅ | |
| F-02 | Lecteur `.era` (déchiffrement PhxTEA, ECF, flux compressés) | ✅ | `tools/hwtools/era.py` |
| F-03 | Convertisseur XMB → XML | ✅ | `tools/hwtools/xmb.py` : PC (64 bits) et Xbox 360 (32 bits) |
| F-04 | Extraction complète du jeu vers `_vanilla/` | ✅ | `tools/extract.py` : 13 732 fichiers |
| F-05 | Inventaire des données (objets, escouades, technologies, leaders) | ✅ | `tools/inventory.py` → `docs/inventaire.md` |
| F-06 | Inventaire du contenu inutilisé | 🔧 | Unités et bâtiments faits. Reste : capacités et pouvoirs (utile à R-05, G-12) |
| F-07 | Documentation des formats | 🔧 | ERA, XMB, triggerscripts faits (`docs/formats.md`, `docs/triggers-catalogue.md`) ; reste UGX, UAX, SCN, gfx, Wwise, DDX, PFX, LGT selon les besoins des phases 6 à 8 |
| F-08 | XML → XMB et reconstruction `.era` | ⬜ | Seulement si les fichiers libres ne suffisent pas |
| F-09 | Mode développeur : lancement avec le mod, journaux, plantages | ⬜ | `natif.log` de la DLL existe déjà |
| F-10 | Évaluer les outils communautaires (Cutter, Wwise-Unpacker, JPEXS…) | ⬜ | Utile aux phases 6 à 8 |
| F-11 | Prise en compte des fichiers `*_update.xml` du jeu dans les outils | ⬜ | |

## Phase 1 — Système de mod et installation (§11)

| ID | Tâche | Statut | Notes |
|---|---|---|---|
| M-01 | Format de module `module.json` (dépendances, incompatibilités, éditions, réglages) | ✅ | `tools/hwtools/modules.py`, `editions/remaniee.json` |
| M-02 | Moteur de patch XML | ✅ | `tools/hwtools/patch.py` : Add/Set/Remove/Replace/Copy, casse ignorée, réglages `{{x}}`, conditions `si=`, fichiers créés depuis un fichier du jeu (`<Patch source=…>`) |
| M-03 | Compilateur : jeu d'origine + modules → `build/` | ✅ | `tools/build.py` ; n'écrit que les fichiers modifiés ou ajoutés |
| M-04 | Validateur de références croisées | 🔧 | `tools/validate.py` : commandes, escouades, effets de tech, chaînes. Reste : icônes, tactiques, pouvoirs, capacités |
| M-05 | Installeur (Steam), compilation locale, ModManifest | ✅ Steam | `dist/HaloWars-CORP-Installateur-<version>.exe` (fenêtre + ligne de commande). Compilé depuis les .era du joueur ; mod dans `%LOCALAPPDATA%\HaloWars-CORP` ; fichiers graphiques absents de l'escarmouche recopiés depuis les archives du joueur (`copies.txt`). Microsoft Store : ⬜ |
| M-05b | Build automatique (`construire.bat`) : tests, génération des modules, compilation, validation, empaquetage | ✅ | `tools/package.py` |
| M-05c | Installation manuelle (dossier + chemin dans ModManifest) | ✅ | Bouton « Exporter (installation manuelle)… », `tools/install.py export` |
| M-06 | Choix des modules et de leurs réglages | ✅ | Cases par module, « Réglages… » (cases, nombres bornés) |
| M-07 | Désinstallation propre | ✅ | ModManifest rétabli à l'octet près ; dossier du mod et `version.dll` supprimés |
| M-08 | Mise à jour automatique | ⬜ | Réinstaller une nouvelle version garde le ModManifest d'origine |
| M-09 | Textes localisés (FR et EN au minimum) | ✅ | `modules/<id>/textes.json` injecté dans les 13 langues (repli sur l'anglais) ; identifiants 60000 et plus |
| M-10 | Test : `update="true"` permet-il d'ajouter une entrée sans remplacer le fichier ? | ⛔ | Inutile : le moteur de patch suffit |
| M-11 | Un bâtiment peut-il changer de menu par recherche, et revenir ? | ✅ | `TransformUnit` + `UniqueProtoUnitInstance` ; base des sous-menus (R-18) |
| M-12 | Greffer la logique du mod aux scripts des modes de jeu | ✅ | Scripts dérivés de ceux de l'escarmouche + déclencheurs générés (G-10) |

## Phase 2 — Contenu : troupes, bâtiments, capacités (§5)

Troupes et véhicules : **liste close** (voir décisions). Liste complète et coûts : [docs/troupes.md](docs/troupes.md).

| ID | Tâche | Cahier | Statut | Notes |
|---|---|---|---|---|
| R-01 | Élites Needler en escarmouche | §5.1 | 🧪 | Caserne Covenant, case 1, exclusif à l'Arbiter, 125. T-03 |
| R-02 | Variantes d'infanterie UNSC et Covenant | §5.1 | ✅ clos | Couvert par R-21 ; plus de nouvelles variantes |
| R-03 | Unités exclusives aux missions | §5.1 | ✅ clos | Spartans Alice, Douglas, Jérôme (caserne UNSC, tous leaders, un exemplaire chacun) ; le reste couvert par R-21 |
| R-06 | Variantes de véhicules | §5.1 | ✅ clos | Couvert par R-21 (Warthogs LCE, Gauss, lance-missiles, Scorpion lourd, Wraiths…) ; plus de nouvelles variantes |
| R-07 | Unités prévues mais absentes du jeu final | §5.1 | ✅ clos | **Albatros** (base aérienne, case 3) : modèle du jeu, tactiques du Hornet, roquettes + mitrailleuse, répare les unités alliées. Problème connu : disparaît par moments (P-01) |
| R-08 | Intégration aux menus : sous-menu « Forces spéciales » propre à chaque bâtiment, base inchangée | §5.1, §6.3 | ✅ | Mise en œuvre : R-18 |
| R-09 | Coûts équilibrés des troupes ajoutées | §6.4 | 🔧 | Statistiques d'All The Units (≈ moitié pour les premières reprises) ; modèle √(PV × DPS) pour vérifier. À affiner après les tests en jeu, avec G-06 |
| R-11 | Limiter un héros à un exemplaire | §5.1 | 🧪 | Catégories de population `CorpHeros`, `CorpAlice`, `CorpDouglas` plafonnées à 1 chez les leaders UNSC. T-07 |
| R-18 | Sous-menu « Forces spéciales » bâtiment par bâtiment | §5.1, §6.3 | 🧪 | 8 bâtiments : caserne, dépôt, base aérienne UNSC ; caserne, usines légère et lourde Covenant ; menu **Soutien** des QG des deux factions (3 niveaux). 6 troupes par sous-menu (cases 1-3, 5-7), case 4 = page des améliorations, 0 = retour. Généré depuis `modules/forces-speciales/conception.json` (`tools/gen_forces_speciales.py`). T-05, T-19 |
| R-19 | Unités exclusives par leader | §5.1, §6.3 | 🧪 | Élites Needler (Arbiter) et Horde de Grognards (Chef Brute) ; toutes les autres troupes sont communes à la faction. T-06 |
| R-20 | Chaînes d'amélioration (3 niveaux) des troupes ajoutées | §6.3 | 🧪 | Une unité propre par troupe : ses améliorations ne touchent qu'elle. Données au départ en match à mort. T-08 |
| R-21 | Troupes reprises du mod All The Units | §5.1 | 🧪 | `tools/import_atu.py` reprend objets, escouades, tactiques, modèles, animations, effets et textures absents du jeu (sans jamais remplacer un fichier du jeu). Icônes personnalisées (`hud_menu`), **cercles de sélection au sol** repris de l'unité d'origine (`hud_decal`, v0.27.0). Tests automatiques : sortie du bâtiment, sélection, tir, modèles et pièces attachées. T-12, T-20 |
| R-04 | Bâtiments de campagne, structures constructibles | §5.2 | 🔧 | **Lot 1, tourelles (v0.28.0, module `batiments`, `tools/gen_batiments.py`)** : choix sur les emplacements de tourelles de la base (cases 1-3 de leur menu, la tourelle du jeu reste en 0). UNSC : Mitrailleuse lourde (anti-infanterie, 250), Canon lourd (anti-véhicule, 300), Tourelle rebelle (légère, 125, 15 s) ; Covenant : Tourelle Spectre (plasma, 200). Copies de la tourelle du jeu de la faction (emplacement, obstruction, barre de vie, améliorations « tourelles » de la base) avec têtes et séquences de tir propres en 0.37.0. Les armes dérivent de celles de campagne. L'IA les construit (une de chaque après sa tourelle standard, listes de construction). T-21. **Ordre retenu par l'utilisateur (16/12/2026)** : tourelles, puis bâtiments de base (cases 0 et 4 du menu de construction : Mégatourelle Covenant, station de soin, bouclier…), puis améliorations (R-13), puis murs d'énergie / pose libre (E-03) |
| R-05 | Capacités exclusives à la campagne | §5.3 | ⬜ | Après l'inventaire des capacités (F-06) |
| R-10 | Bâtiments-catégories (emplacements 0 et 4 du menu de construction) | §6.1 | ⬜ | Accès directs en case 0 des deux factions et en case 4 Covenant. Sous-menus à étudier si les cases disponibles ne suffisent plus. |
| R-12 | Objets et éléments interactifs de la campagne | §5.2 | ⬜ | |
| R-13 | Variantes de bâtiments et d'améliorations | §5.2 | 🧪 | Générateur blindé et six spécialisations locales (T-24 à T-27). |
| R-14 | Mécaniques abandonnées ou inutilisées présentes dans les fichiers | §5.3 | ❓ | |
| R-15 | Fonctionnalités des démos E3 2007 et 2008 | §5.3, §10 | ❓ | Annexe A (hors unités) |
| R-16 | Module « Mercenaires » (rebelles recrutables) | §5.1, §6.2 | ⛔ | Nouvelles troupes : hors périmètre |
| R-17 | Faune et créatures neutres | §2.3 | ❓ | Ambiance seulement, pas de troupes jouables |

## Phase 3 — Gameplay et escarmouche (§4, §6)

| ID | Tâche | Cahier | Statut | Notes |
|---|---|---|---|---|
| G-01 | Réglages de ressources, vitesses, population, coûts | §4.2 | ⛔ | Retiré à la demande de l'utilisateur (v0.26.0) |
| G-02 | Couleur de l'armée du joueur et de chaque IA | §4.1 | 🧪 | Ligne « Couleur : … » du menu de chaque emplacement du salon (DLL native, `docs/natif.md`) ; couleurs de la faction seulement, jamais deux fois la même, bordeaux réservé aux rebelles. T-10 |
| G-03 | Nouvelles unités, variantes et spécialisations | §6.3 | ⛔ | Liste de troupes close |
| G-04 | Nouveaux bâtiments, spécialisations, défenses de base | §6.1 | 🔧 | Tourelles (lot 1), station de soin et Mégatourelle (lot 2, T-22 et T-23), générateur blindé (lot 3, T-24), spécialisations (R-13). Suite dans le point de reprise. |
| G-05 | Économie : nouvelles ressources, entretien, revenus | §6.2 | ⛔ | Pas de modification de l'économie (décision du 16/12/2026) |
| G-06 | Équilibrage : statistiques, coûts, rapports de force | §6.4 | ⬜ | Des troupes du mod, d'après les tests en jeu (avec R-09) ; pas de réglage global de combat |
| G-07 | Assouplir les restrictions de construction | §6.1 | ❓ | Voir E-03 |
| G-08 | Sauvegarder les configurations personnalisées | §4.1 | ✅ | « Enregistrer… » / « Charger… » de l'installeur |
| G-09 | Difficulté et comportement de l'IA réglables | §4.2 | ⛔ | Retiré à la demande de l'utilisateur (v0.26.0) |
| G-10 | Conditions de victoire : modes ANÉANTISSEMENT et ROI DE LA COLLINE | §4.2, §8 | 🧪 | Module `conditions-victoire`, choisis dans le salon comme Standard. **Anéantissement** : renforts limités (60), chaque escouade militaire perdue en coûte un, à zéro défaite. **Roi de la colline** : zones successives autour du centre de la carte, annoncées 10 s avant, 90 s actives puis 30 s de pause ; l'équipe seule dans la zone marque 3, 2 puis 1 pt/s ; victoire à 400 ; score en direct. **IA** : va prendre ou tenir la zone ; en Anéantissement, attaque moins vite. Généré par `tools/gen_modes.py`. T-13, T-15 |
| G-11 | Disponibilité de certaines unités réglable | §4.2 | 🧪 | Scarab, Spartans, Vautour, héros Covenant (`regles-partie`) et chaque troupe du mod (`forces-speciales`). T-09. Capacités et pouvoirs des leaders : ⬜ |
| G-12 | Nouvelles capacités et améliorations | §6.3 | ⬜ | Pour les unités existantes |
| G-13 | Rééquilibrer les capacités des commandants | §6.4 | ⬜ | |

## Phase 4 — Modes de jeu (§8)

**Liste close** : les deux modes de G-10. Aucun autre mode.

| ID | Tâche | Statut | Notes |
|---|---|---|---|
| J-01 | Structure des triggerscripts et des modes existants | ✅ | Catalogue de 637 signatures : `tools/trigger_catalog.py` → `docs/triggers-catalogue.md` |
| J-02 | Générateur de triggerscripts en Python | ✅ | `tools/hwtools/triggers.py` (`Bloc`) |
| J-03 à J-09 | Domination, Survie, Conquête, Annihilation, Guerre totale, scénarios personnalisés | ⛔ | Abandonnés (décision du 16/12/2026) |

## Phase 5 — Intelligence artificielle (§3)

Périmètre arrêté : l'IA joue les deux modes ajoutés et forme / améliore les troupes du mod. Le reste de la phase est clos.

| ID | Tâche | Statut | Notes |
|---|---|---|---|
| A-01 | Cartographier l'IA | ✅ | Le jeu charge `SkirmishAI_raw_.triggerscript` (variables nommées : MyPlayer 69…) ; `skirmishai.triggerscript` n'est pas utilisé. Listes `aidata/*trainlists.ai`, `techupgrades.ai` |
| A-05 | L'IA utilise les troupes ajoutées | 🧪 | Commandes cachées sur les bâtiments de base, rendues à l'IA par `corp_ia_unsc` / `corp_ia_cov` ; lignes dans ses listes de production ; production directe dans son script (réglages `ia_production`, `ia_debut` 300 s, `ia_intervalle` 30 s). Elle vérifie sa faction (v0.27.0 : une IA UNSC formait des Brutes, `MainBaseBuilding` étant commun aux deux QG) et recherche les améliorations des troupes qu'elle possède (une au plus par passage). T-11, T-18 |
| A-02, A-03, A-11, A-12 | Contre-unités, attaques, protection, menaces prioritaires | ⛔ | Module `ia-tactique` retiré (v0.26.0) |
| A-04, A-06 à A-10, A-13 | Économie, déplacements, compositions, plusieurs adversaires, spécialisation, banc d'essai | ⛔ | Clos (décision du 16/12/2026) |

## Phase 6 — Audio (§2.1)

| ID | Tâche | Statut | Notes |
|---|---|---|---|
| S-01 | Lire et reconstruire les banques Wwise (`.pck` / `.bnk`) | 🔧 | 0.36.0 • Reconstruction PCM ciblée dans AKPK et lecture des états musicaux. Autres formats à étudier. |
| S-02 | Musiques locales de MCC | 🔧 | Lecture en jeu confirmée par Valentin. Intégration Wwise 0.36.0 pour ODST, Reach et Halo 3. Halo 2, Halo 4 et Skyline à poursuivre. |
| S-03 | Musique selon l'intensité, transitions préparation / engagement / combat majeur | 🔧 | États du moteur en 0.36.0, niveau combat majeur distinct à étudier. |
| S-04 | Enrichir les sons des armes, véhicules, unités, explosions et bâtiments | ⬜ | |
| S-05 | Plus de variations sonores | ⬜ | |
| S-06 | Identité sonore propre à chaque faction | ⬜ | |

## Phase 7 — Visuel, immersion, dynamisme (§2.2 à §2.4)

| ID | Tâche | Cahier | Statut |
|---|---|---|---|
| V-01 | Explosions, impacts, fumée, poussière, débris, effets énergétiques (`.pfx`) | §2.2 | 🔧 |
| V-02 | Éclairages et ombres (`.lgt`, réglages de rendu) | §2.2, §2.3 | 🔧 |
| V-03 | Pipeline de modèles 3D (UGX et UAX ↔ Blender) | §5 | 🔧 Station et quatre têtes de tourelles générées dans des UGX existants, dont des pièces articulées. Blender et UAX restent ouverts. |
| V-04 | Dégâts visibles et destruction évolutive | §2.2 | 🔧 |
| V-05 | Animations plus variées, réactions aux impacts | §2.4 | 🔧 Gardes et activité des bâtiments (0.37.0) retirés en 0.38.0. Balancement des arbres en 0.41.0, impacts à poursuivre. |
| V-06 | Post-traitement optionnel (ReShade) | §2.2 | ⬜ |
| V-07 | Environnements plus naturels, végétation plus dense | §2.3 | 🔧 Atmosphère en 0.36.0, silhouettes et matières en 0.39.0. Sous-bois et vent expérimental en 0.40.0. Arbres animés en 0.41.0. Voir T-34 à T-37. |
| V-08 | Textures améliorées | §2.2 | 🧪 |
| V-09 | Effets des armes : plasma, projectiles, explosions Covenant | §2.2 | 🔧 |
| V-10 | Effets des capacités spéciales et des pouvoirs des commandants | §2.2 | 🔧 |
| V-11 | Interactions avec l'environnement | §2.3 | ❓ |
| V-12 | Sentiment de bataille à grande échelle | §2.3, §2.4 | ⬜ |
| V-13 | Destructions et événements environnementaux | §2.3 | ❓ |
| V-14 | Personnalité des affrontements entre factions | §2.4 | 🔧 Tirs des tourelles en 0.37.0 (équipes de garde retirées en 0.38.0). |
| V-15 | Renforts mieux mis en scène | autres idées | ⬜ Effets de sortie des QG retirés en 0.38.0 avec Bases vivantes. |
| V-16 | Combats plus lisibles | autres idées | ⬜ |

## Phase 8 — Cartes (§7)

| ID | Tâche | Statut | Notes |
|---|---|---|---|
| C-01 | Format des scénarios (`.scn`, `.sc2`, `.sc3`, terrain) | ⬜ | Lecture des `.scn` déjà faite pour la colline |
| C-02 | Cartes 1v1 en 2v2 ou 3v3 | ⬜ | |
| C-03 | Nouvelles cartes à partir des ressources existantes | ❓ | Éditeur Cutter |
| C-04 | Environnements et éléments de campagne en escarmouche | ⬜ | |
| C-05 | Plus de diversité d'environnements et de configurations | ⬜ | |

## Phase 9 — Nouvelles missions (§9)

Règle du cahier : de nouvelles expériences, pas les missions d'origine avec d'autres paramètres. Les missions utilisent les troupes existantes.

| ID | Mission | Statut |
|---|---|---|
| K-01 | Défendre une base UNSC contre plusieurs vagues Covenant | ⬜ |
| K-02 | Contre-attaque pour détruire un avant-poste ennemi | ⬜ |
| K-03 | Survivre avec une armée limitée jusqu'aux renforts | ⬜ |
| K-04 | Infiltrer une position Covenant avec un groupe restreint | ⬜ |
| K-05 | Affrontement contre un Scarab | ⬜ |
| K-06 | Protéger un convoi | ⬜ |
| K-07 | Détruire plusieurs installations avant un compte à rebours | ⬜ |
| K-08 | Prendre une installation stratégique lourdement défendue | ⬜ |
| K-09 | Résister à une invasion avec peu de production | ⬜ |
| K-10 | Restaurer les niveaux coupés (*Proclamation's Tithe*, Relic Approach) | ❓ |

## Phase 10 — Moteur (`xgameFinal.exe`) et interface

| ID | Tâche | Statut | Notes |
|---|---|---|---|
| N-01 | Partie native : `version.dll` relais (MinHook), garde-fous de version, installation facultative et réversible | ✅ | `native/`, `tools/build_native.py`, `docs/natif.md` |
| U-01 | Interface du salon (ligne « Couleur », pastille) | 🧪 | Menu d'emplacement des salons hors ligne et en ligne |
| U-02 | Icônes et portraits des unités ajoutées | ✅ | Images d'All The Units ou de la troupe d'origine |
| E-02 | Analyse de l'exe (Ghidra) | 🔧 | Au fil des besoins (adresses dans `docs/natif.md`) |
| E-03 | Construction libre, hors emplacements (E3 2007) | ❓ | |
| E-05 | Relever les limites du moteur (population, joueurs, objets) | ❓ | |

## Qualité et diffusion

| ID | Tâche | Statut | Notes |
|---|---|---|---|
| Q-01 | Tests automatiques et liste de tests en jeu | 🔧 | 42 tests automatiques (`tests/`) ; tests en jeu ci-dessous |
| Q-02 | Compatibilité multijoueur | ❓ | |
| Q-03 | Identité visuelle et page de présentation | ⬜ | |
| Q-04 | Versions publiques | ⬜ | |

---

## Problèmes connus

| ID | Problème | Statut |
|---|---|---|
| P-01 | L'Albatros disparaît par moments (selon l'angle de caméra ?) : boîte englobante du modèle saine, cause non identifiée | 🔧 à décrire par l'utilisateur (quand, où) |
| P-02 | Conducteur du Warthog de transport et quelques pièces d'armure Brute absents (modèles absents d'All The Units) | ⬜ |

## Tests en jeu à faire

| ID | Vérification | Lié à | Résultat |
|---|---|---|---|
| T-01 | Le jeu charge le mod (textes en français, sous-menus présents) | M-05 | Prêt à tester |
| T-03 | Élites Needler formés depuis la caserne Covenant avec l'Arbiter, sortie correcte | R-01 | Prêt à tester |
| T-05 | « Forces spéciales » transforme seulement le bâtiment cliqué ; « Retour » le rétablit ; file de production et PV conservés | R-18 | Prêt à tester |
| T-06 | Élites Needler seulement avec l'Arbiter, Horde seulement avec le Chef Brute | R-19 | Prêt à tester |
| T-07 | Alice, Douglas et Jérôme : un exemplaire chacun au plus | R-11 | Prêt à tester |
| T-08 | Améliorations des troupes : page des améliorations (case 4), ordre 1 → 2 → 3, effet visible, propres à chaque troupe | R-20 | Prêt à tester |
| T-09 | Scarab, Spartans, Vautour ou héros Covenant décochés → absents des menus | G-11 | Prêt à tester |
| T-10 | Couleurs : « Couleur : … » change à chaque validation, pastille visible, bonne couleur en partie, aucun doublon | G-02 | Prêt à tester |
| T-11 | En partie longue, les IA forment des troupes du mod de leur faction seulement (plus de Brutes chez l'UNSC) | A-05 | Prêt à tester |
| T-12 | Chaque troupe du mod sort de son bâtiment, se sélectionne, se déplace en groupe et attaque | R-21 | Prêt à tester |
| T-13 | Modes visibles dans le choix du mode ; compteur RENFORTS qui baisse, défaite à 0 | G-10 | Prêt à tester |
| T-15 | Colline : zones annoncées puis actives, pauses, points 3 → 2 → 1, score en direct ; les IA vont sur la zone | G-10 | Prêt à tester |
| T-18 | IA (15-20 min, Héroïque) : troupes du mod formées après 5 min, puis améliorées | A-05 | Prêt à tester |
| T-19 | Menu Soutien du QG (3 niveaux, deux factions) : ouverture, retour au bon niveau ; une amélioration de la base en cours ne régresse pas | R-18 | Prêt à tester |
| T-20 | Cercles de sélection : même cercle au sol que la troupe du jeu équivalente | R-21 | Prêt à tester |
| T-21 | Tourelles : sur un emplacement de tourelle, cases 1-3 (UNSC) ou 1 (Covenant) ; construction, modèle visible, tir (mitrailleuse contre l'infanterie, canon contre les véhicules), améliorations de tourelle de la base appliquées ; une IA en construit. Comparer les quatre salves du tableau 0.37.0 avant et après amélioration, puis vérifier la tourelle standard | R-04 | Prêt à tester |
| T-22 | Station UNSC en case 0 au niveau 2. Vérifier coût, icône, modèle, sélection, soin des alliés blessés à proximité, absence de soin ennemi, démolition et réutilisation de la case. | R-04 | Prêt à tester |
| T-23 | Mégatourelle Covenant en case 0 au niveau 3. Vérifier coût, modèle, tirs automatiques répétés sur cibles terrestres, exclusion des aéronefs, absence de dégâts alliés, interaction avec le bouclier et démolition. | R-04 | Prêt à tester |
| T-24 | Comparer le générateur standard (case 3) et le blindé (case 4, niveau 2) sur deux bases identiques. Vérifier les PV, mesurer le retour du bouclier après rupture, puis tester les deux ensemble et démolir le blindé. Vérifier que le standard continue de fonctionner. | R-13 | Prêt à tester |
| T-25 | Construire deux stations. Lancer Soins intensifs sur une seule, vérifier coût, temps, PV, maintien du second menu et disparition des deux recherches sur la première. Tester Soins étendus sur la seconde et comparer débit et rayon. | R-13 | Prêt à tester |
| T-26 | Comparer les deux Mégatourelles spécialisées sur des ennemis groupés puis lointains. Vérifier l’exclusivité même en essayant de mettre les deux recherches en file. Démolir et reconstruire pour retrouver les choix. | R-13 | Prêt à tester |
| T-27 | Comparer Bastion et Poste de veille (PV, brouillard de guerre, maintien du bouclier pendant la transformation). Tester aussi le réglage de désactivation des recherches et la conservation de la démolition. | R-13 | Prêt à tester |
| T-28 | Comparer Blood Gulch, Frozen Valley et Exile à caméra identique, module actif puis désactivé. Examiner les ombres, les couleurs des joueurs, le relief et le balisage des départs. | V-02 | Prêt à tester |
| T-29 | Observer la construction des deux factions, les balises, la poussière des Warthogs, le plasma, les impacts lourds et le faisceau du Scarab. Vérifier que les cercles restent visibles. | V-01, V-09, V-10 | Prêt à tester |
| T-30 | Endommager puis réparer un Warthog et un Ghost. Vérifier la fumée avant les flammes et sa disparition après réparation, destruction et changement de partie. | V-04 | Prêt à tester |
| T-31 | Comparer grande bataille en 3v3 avec les réglages par défaut, allégés puis désactivés. Relever fluidité, scintillement et stabilité. Vérifier aussi les effets partagés en campagne. | V-16 | Prêt à tester |
| T-32 | Inspecter chaque niveau du QG, les sorties et les recherches des deux camps. Vérifier les gardes à pleine densité puis en mode allégé, les animations, le contact au sol, la disparition à la destruction et le retour au repos. | V-05, V-14, V-15 | ⛔ Bases vivantes retiré (0.38.0) |
| T-33 | Comparer à caméra et zoom identiques Blood Gulch (prairies), Fort Deen (zones humides), Frozen Valley (neige) et Exile (Flood). Observer les ombres, les reflets en mouvement, les bords de touffes et les transitions au dézoom. Vérifier la lisibilité des unités et la fluidité en 3v3. | V-02, V-07, V-08 | Prêt à tester |
| T-34 | Sur Blood Gulch et Fort Deen, caméra fixe au zoom maximal, vérifier la progression du vent pendant 15 secondes, les racines, les ombres et le brouillard de guerre. Comparer après désactivation du vent et mise à jour. | V-02, V-05, V-07 | Prêt à tester |
| T-35 | Comparer les pieds des arbres de Fort Deen, Repository et Frozen Valley sans sous-bois, en mode standard puis étendu. Vérifier collisions visuelles, disparition au dézoom, fluidité et lisibilité des combats. | V-07 | Prêt à tester |
| T-36 | Observer la rivière sur Red River et les deux lacs de Labyrinth, en caméra fixe puis en rotation. Vérifier le raccord des vagues, les berges et les reflets. Comparer après avoir décoché Vagues puis Reflets séparément. | V-02, V-08 | Prêt à tester |
| T-37 | Sur Blood Gulch, Fort Deen et The Docks, observer les arbres au moins 20 secondes en caméra fixe. Vérifier le pied des troncs, le raccord de boucle, les changements de niveau de détail et le mouvement des ombres. Comparer les contours et la fluidité avec Ombres désactivé. | V-02, V-05, V-07 | Prêt à tester |

---

## Découvertes notables

- Seules 48 escouades sur 125 et 58 bâtiments sur 213 sont accessibles en escarmouche.
- **Script de l'IA** : le jeu charge `SkirmishAI_raw_.triggerscript` (nom dans xgameFinal.exe, RVA 0x14E772) ; `skirmishai.triggerscript` (compilé) n'est pas utilisé.
- **Type d'objet** : un `ObjectType` de déclencheur accepte un type abstrait (`MainBaseBuilding`, commun aux QG des deux factions) ou le nom d'un objet.
- **Cercle de sélection au sol** : par unité dans `art/ui/flash/hud/hud_decal/hud_decal.xml` et `hud_decal_cov.xml` (owner = objet) ; les entrées « unitselection » de `hud_menu` ne concernent que le panneau.
- **Recherche propre à un bâtiment** : `UniqueProtoUnitInstance` + `TransformUnit` ; base des sous-menus.
- **Limites d'unités** : catégories de population (`gamedata.xml` `<Pops>`) plafonnées par leader (`leaders.xml`).
- **Escouades indisponibles par défaut** : formables seulement après un effet `Enable` (ProtoSquad) d'une technologie (`unsc_basic` / `cov_basic`).
- **Sortie des bâtiments** : un bâtiment UNSC fait sortir l'unité par l'animation `anim0` de sa naissance ; sans elle, naissance directe au point de sortie.
- **« Power » n'est pas une ressource dépensée** (`Deductable="false"`) : c'est un seuil de niveau technologique.
- **Accents** : les fichiers de textes d'origine sont en UTF-8 avec BOM ; sans BOM, le jeu les lit en ANSI.
- `data/gamedata.xml` vient de `root_update.era` : les archives `*_update` sont prioritaires.
- **Lecture directe des .era** : déchiffrement bloc par bloc ; 0,6 s pour indexer les 13 732 fichiers.

---

## Correspondance cahier des charges → tâches

| § | Point du cahier des charges | Tâches |
|---|---|---|
| 2.1 | Musiques, intensité, effets sonores, identité par faction | S-01 à S-06 |
| 2.2 – 2.4 | Rendu, effets, environnements, mise en scène, animations | V-01 à V-16, R-17, E-05 |
| 3 | IA | A-01, A-05 ; le reste clos par décision de l'utilisateur |
| 4.1 | Couleurs du joueur et des IA, configurations | G-02, G-08, U-01 |
| 4.2 | Conditions de victoire, disponibilité des unités (ressources, vitesses, difficulté : retirés) | G-10, G-11 |
| 5 | Contenu inutilisé : unités (liste close), bâtiments, capacités, démos | R-01 à R-21 |
| 6 | Bases, économie (close), unités et capacités, équilibrage | G-04, G-06, G-07, G-12, G-13, R-09 |
| 7 | Cartes | C-01 à C-05 |
| 8 | Modes de jeu | G-10 (liste close) |
| 9 | Nouvelles missions | K-01 à K-10 |
| 10 | Démos E3 ; Command & Conquer 3 et Kane's Wrath ; autres Halo | Annexes A, B et C ; S-02 |
| 11 | Modularité, contenu existant d'abord, moteur ensuite | Principes, M-01 à M-12, N-01, E-* |

---

## Annexe A — Démos E3 et contenu coupé

Sources : Halopedia (démos E3 2007 et 2008, contenu coupé). Les unités sont hors périmètre (liste close) ; restent utiles :
- **Mécaniques** : placement libre des bâtiments (2007) ; murs modulaires avec tourelles ; tourelles larguées depuis l'orbite ; silo à missiles ; pad de réparation ; bombardement en tapis, soin et réparation (2008) ; générateur de murs Covenant.
- **Niveaux** : abordage du *Proclamation's Tithe*, Relic Approach d'origine.
- **Ambiance** : canyons et structures Forerunner, ombres et éclairage dynamiques.

## Annexe B — Références de conception : Command & Conquer 3 et Kane's Wrath (§10)

Ce qu'on en retient, sans rien en reprendre (ni nom, ni contenu) : mise en scène des affrontements (V-12, V-15) ; richesse des mécaniques de base et des capacités (G-04, G-12).

## Annexe C — Remaster graphique et sonore

### Direction et références

Conserver la lisibilité à la caméra stratégique, les couleurs des joueurs et les silhouettes des factions. Utiliser les ressources de la copie locale du joueur et des créations originales. Aucun fichier Microsoft dans le dépôt ou l’installateur. MCC reste facultative. Sans épisode installé ou si le format est inconnu, conserver le contenu de Halo Wars. Ne pas élargir la liste des troupes ni les modes.

- [E3 2007](https://www.youtube.com/watch?v=DceRcyVRYSE) — Base habitée et voies de circulation (2 min 02), contraste des phares et du tunnel (6 min 01), épaves et fumées (7 min 03), lumière du Scarab (9 min 03). [Galerie](https://www.halopedia.org/Halo_Wars_E3_2007_Demo#Base_building) et [E3 2008](https://www.halopedia.org/Halo_Wars_E3_2008_Demo) pour comparer les bases et les menus.
- Halo 2 et 3 pour les ambiances Covenant et les paysages, ODST pour les lumières urbaines et la musique, Reach pour les installations militaires, Halo 4 pour les effets Forerunner. Étudier sons, éléments de décor et effets compatibles, avec une sélection indépendante des musiques.
- Command & Conquer 3 et Kane’s Wrath pour la mise en scène des affrontements (annexe B).

### Modules envisagés et validation

1. **Effets visuels et dégâts** (V-01, V-04, V-09 à V-16). Prototype sur une seule carte. Comparer poussière, fumée, étincelles, plasma, boucliers, traces d’impact et épaves. Étudier des états de dégâts à 75, 50 et 25 % des PV selon les possibilités du moteur.
2. **Éclairage, textures HD et post-traitement** (V-02, V-06, V-08). Étudier phares, balisage, ombres et lumières locales. Prioriser les textures visibles à hauteur de jeu, préserver reliefs, transparence et niveaux de détail. ReShade facultatif et réversible. Ray tracing exclu.
3. **Environnements, bases vivantes et animations** (R-17, V-03, V-05, V-07, V-11 à V-15). Végétation, météo, faune, appareils stationnés (personnel décoratif refusé le 19/12/2026), logistique et renforts. Vérifier les collisions et les sorties des bâtiments. Les formats binaires et la destruction physique restent à étudier.
4. **Musique et effets sonores** (S-01 à S-06). Préparation, engagement et bataille majeure avec transitions et retour au calme. Conserver les alertes et les voix. Éviter les répétitions et différencier les factions.
5. Intégrer les options à l’édition Remaniée. Comparer des captures avant/après à caméra identique, la fluidité et la mémoire vidéo en bataille dense. Prévoir plusieurs niveaux de qualité et vérifier le retour au rendu d’origine.

### Inventaire local du 16/12/2026

- Halo Wars DE — `Sounds.pck` contient 433 entrées de banques (83 identifiants distincts) et 42 385 entrées média. Les bornes des entrées ont été contrôlées. Ces nombres incluent les variantes linguistiques et ne représentent pas un nombre de morceaux.
- Halo 3, ODST et Reach — sept fichiers FSB5 par épisode. Dans ODST, aucun des 16 431 noms de `sfx.fsb` ne contient « skyline ». Examiner les noms internes et les segments avant de conclure.
- Halo 2 — 17 PCK sans signature AKPK. Halo 4 — 14 PCK AKPK et 8 autres PCK. L’extension seule ne suffit pas pour choisir le lecteur.
- Graphismes — 1 055 PFX, 2 726 VIS et 139 DMG avec en-tête XML, 4 592 DDX avec signature DDS. Vérifier la prise en charge en jeu des modifications. Les 101 LGT restent à documenter.
