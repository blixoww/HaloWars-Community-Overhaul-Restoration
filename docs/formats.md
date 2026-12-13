# Formats de fichiers de Halo Wars: Definitive Edition

Notes de rétro-ingénierie. Référence principale : KSoft.Phoenix (KornnerStudios, MIT), cloné dans `_ref/`.

## .era — archives de ressources

- Le fichier entier est chiffré par **PhxTEA** : blocs de 64 octets (8 × u64 gros-boutistes), trois passes TEA à 16 tours.
  Il est combiné à un flux xorshift qui dépend de l'index du bloc, donc les blocs sont indépendants (déchiffrement vectorisé).
  - Clé ERA : SHA-1 de la phrase `3zDdptN*rV=qOkRbE*NAuWM6`, soit `BC3EB6B4D0471DDB 8299E6431912BE73 4601515D43D26DF5`.
  - IV : `0x15EF0AF334248FE2`. Graine du bloc *i* : `i + (IV >> 10)` sur 32 bits (0 devient 1).
  - Un reliquat de moins de 64 octets reste en clair.
- Une fois déchiffré, c'est un conteneur **ECF**, en gros-boutiste :
  - en-tête de 0x20 octets : signature `DABA7737`, taille d'en-tête (0x1E00 pour une ERA), Adler-32, taille totale, nombre d'entrées, drapeaux, id `17FDBA9C`, taille des données en plus de chaque entrée (0x20) ;
  - à l'offset `taille d'en-tête` : entrées de 0x38 octets.
    - Partie ECF : id u64, offset u32, taille i32, Adler-32 u32, drapeaux u8 (compression), alignement u8, drapeaux de ressource u16.
    - Partie ERA : FILETIME u64, taille décompressée i32, Tiger-128 des données compressées, offset du nom u24, 1 octet de bourrage.
  - L'entrée 0 est la table des noms : chaînes ASCII terminées par zéro.
- Compression : 0 stocké, 1 zlib, 2 « flux compressé ». Le drapeau de ressource bit 2 force le mode 2.
  - Flux compressé : en-tête de 0x24 octets (signature `CC34EEAD`, Adler de l'en-tête, mode, taille brute u64, taille compressée u64, deux Adler).
  - Mode 0 : les données suivent d'un bloc.
  - Mode 1 : morceaux `[u16 taille][u16 ~taille][données]`, terminés par un morceau de taille 0, puis la signature `A5D91776`.

## .xmb — XML binaire

- Conteneur ECF (id `E43ABC00`) avec un bloc `A9C96500` en flux compressé, qui contient un XmbFile.
- XmbFile sur PC : **petit-boutiste, pointeurs 64 bits**, signature `71439800`.
  - En-tête : signature, 4 octets de bourrage, nombre d'éléments, bourrage, pointeur vers les éléments (u64), taille du pool, bourrage, pointeur vers le pool (u64), 8 octets de bourrage.
  - Élément (48 octets) : racine i32, nom, texte, bourrage, nombre d'attributs, bourrage, pointeur vers les attributs, nombre d'enfants, bourrage, pointeur vers les enfants.
- Variante (u32) :
  - bits 24 à 27 : type (Null, Single24, Single, Int24, Int, FixedPoint, Double, Bool, ANSI, Unicode, Vector) ;
  - bits 28 et 29 : longueur du vecteur moins 1 ;
  - bits 30 et 31 : drapeaux (non signé, indirect) ;
  - bits 0 à 23 : valeur, ou offset dans le pool.
  - Les chaînes de 3 caractères ou moins sont stockées directement dans la valeur.
  - Single24 : signe 1 bit, exposant 6 bits (biais 31), mantisse 17 bits.
  - FixedPoint : signe et grandeur sur 24 bits, × 0.0001.
- Le jeu accepte un `.xml` libre à la place du `.xmb` d'origine.

## À documenter

`.ugx` (maillages), `.uax` (animations), `.scn` / `.sc2` / `.sc3` (scénarios), `.gfx` (Scaleform), `.pck` / `.bnk` (Wwise), `.ddx` (textures), `.pfx` (particules), `.lgt` (éclairages).
