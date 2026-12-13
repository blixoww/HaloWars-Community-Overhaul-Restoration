# Troupes ajoutables à l'escarmouche (généré par `tools/roster.py`)

Modèle : valeur V = √(PV effectifs × DPS) ; coût = k·V^b, ajusté sur les escouades d'escarmouche d'origine.
Les coûts sont arrondis à 25. La population et le temps de production viennent de l'unité d'origine la plus proche.
**Ce sont des valeurs de départ, à valider en jeu.** Les multiplicateurs par type d'armure ne sont pas encore pris en compte.

- Ajustement toutes factions : coût ≈ 0.29 × V^1.00 (R² = 0.83, 31 escouades)
- Ajustement UNSC : coût ≈ 0.05 × V^1.28 (R² = 0.83, 15 escouades)
- Ajustement Covenant : coût ≈ 0.49 × V^0.92 (R² = 0.86, 16 escouades)

## Référence : escouades d'escarmouche d'origine

| Escouade | Nom | Type | PV | DPS | V | Coût réel | Coût du modèle | Bâtiment |
|---|---|---|---|---|---|---|---|---|
| `cov_air_banshee_01` | BANSHEE | air | 3258 | 90 | 541 | 200 | 150 | `cov_bldg_lightfactory_01` |
| `cov_air_vampire_01` | VAMPIRE | air | 6137 | 60 | 607 | 250 | 175 | `cov_bldg_lightfactory_01` |
| `cov_inf_suicidegrunt_01` | GROGNARDS KAMIKAZES | inf | 2364 | 48 | 337 | 160 | 100 | `cov_bldg_builder_01` |
| `cov_inf_grunt_01` | ESCOUADE GROGNARDS | inf | 2845 | 45 | 356 | 100 | 100 | `cov_bldg_barracks_01` |
| `cov_inf_jackal_01` | RAPACE | inf | 1704 | 84 | 378 | 100 | 125 | `cov_bldg_barracks_01` |
| `cov_inf_brute_01` | BRUTE | inf | 3302 | 164 | 735 | 150 | 225 | `cov_bldg_builder_01` |
| `cov_inf_elitecommando_01` | GARDE D'HONNEUR ÉLITE | inf | 3903 | 144 | 750 | 125 | 225 | `cov_bldg_builder_01` |
| `cov_inf_hunter_01` | CHASSEUR | inf | 4878 | 180 | 937 | 250 | 275 | `cov_bldg_barracks_01` |
| `cov_inf_prophet_01` | PROPHÈTE DU REGRET | inf | 14250 | 200 | 1688 | 400 | 450 | `cov_bldg_temple_01` |
| `cov_inf_arbiter_01` | ARBITER | inf | 17000 | 240 | 2020 | 400 | 550 | `cov_bldg_temple_01` |
| `cov_inf_brutechief_01` | CHEF BRUTE | inf | 20550 | 222 | 2134 | 400 | 575 | `cov_bldg_temple_01` |
| `cov_veh_ghost_01` | GHOST | veh | 1492 | 86 | 357 | 100 | 100 | `cov_bldg_heavyfactory_01` |
| `cov_veh_brutechopper_01` | CHOPPER BRUTE | veh | 3642 | 120 | 661 | 200 | 200 | `cov_bldg_heavyfactory_01` |
| `cov_veh_wraith_01` | APPARITION | veh | 8550 | 60 | 716 | 350 | 200 | `cov_bldg_heavyfactory_01` |
| `cov_veh_locust_01` | LOCUSTE | veh | 4333 | 227 | 991 | 300 | 275 | `cov_bldg_heavyfactory_01` |
| `cov_veh_scarab_01` | SCARAB | veh | 53820 | 1235 | 8151 | 3000 | 1950 | `cov_bldg_builder_01` |
| `unsc_air_hornet_01` | HORNET | air | 4391 | 175 | 877 | 250 | 250 | `unsc_bldg_airpad_01` |
| `unsc_air_hawk_01` | FAUCON | air | 4391 | 175 | 877 | 250 | 250 | `unsc_bldg_airpad_01` |
| `unsc_air_vulture_01` | VAUTOUR | air | 12284 | 450 | 2351 | 900 | 925 | `unsc_bldg_airpad_01` |
| `unsc_inf_marine_01` | MARINES | inf | 2880 | 44 | 356 | 100 | 75 | `unsc_bldg_barracks_01` |
| `unsc_inf_odst_01` | ASCO | inf | 4320 | 66 | 534 | 100 | 150 | `unsc_bldg_barracks_01` |
| `unsc_inf_cyclops_01` | CYCLOPE | inf | 3171 | 94 | 545 | 125 | 150 | `unsc_bldg_command_01` |
| `unsc_inf_flamemarine_01` | LANCE-FLAMMES | inf | 2584 | 156 | 635 | 100 | 175 | `unsc_bldg_barracks_01` |
| `unsc_inf_spartan_01` | SPARTANS | inf | 6740 | 180 | 1101 | 300 | 350 | `unsc_bldg_barracks_01` |
| `unsc_veh_gremlin_01` | GREMLIN | veh | 3450 | 80 | 525 | 200 | 125 | `unsc_bldg_command_01` |
| `unsc_veh_warthog_01` | WARTHOG | veh | 2369 | 150 | 596 | 150 | 150 | `unsc_bldg_command_01` |
| `unsc_veh_elephant_01` | ÉLÉPHANT | veh | 10000 | 60 | 775 | 400 | 225 | `unsc_bldg_command_01` |
| `unsc_veh_wolverine_01` | WOLVERINE | veh | 8323 | 132 | 1046 | 300 | 325 | `unsc_bldg_vehicledepot_01` |
| `unsc_veh_cobra_01` | COBRA | veh | 8550 | 172 | 1213 | 350 | 400 | `unsc_bldg_vehicledepot_01` |
| `unsc_veh_scorpion_01` | SCORPION | veh | 11807 | 136 | 1269 | 500 | 425 | `unsc_bldg_vehicledepot_01` |
| `unsc_veh_grizzly_01` | GRIZZLY | veh | 11807 | 136 | 1269 | 500 | 425 | `unsc_bldg_vehicledepot_01` |

## Candidats — Campagne

| Escouade | Nom | Type | Composition | PV | DPS | V | **Coût proposé** | Pop | Temps | Comparable | Modèle 3D | Origine |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `cpgn_air_hawk_01` | FAUCON | air | 1× unsc_air_hawk_01 | 4391 | 140 | 784 | **225** | 2 | 19 | HORNET (250) | oui | escouade existante |
| `cpgn_unit_gruntcommander_01` | GROGNARD | inf | 1× cpgn_unit_gruntcommander_01 | 190 | 9 | 41 | **25** | 0.5 | 16 | GROGNARDS KAMIKAZES (160) | oui | escouade à créer |
| `cpgn_unit_elitecommander_01` | ÉLITE | inf | 1× cpgn_unit_elitecommander_01 | 836 | 18 | 123 | **25** | 2 | 16 | GROGNARDS KAMIKAZES (160) | oui | escouade à créer |
| `cpgn_npc_arcadiapolice_01` |  | inf | 4× cpgn_npc_arcadiapolice_01 | 1200 | 24 | 170 | **50** | 1 | 16 | GROGNARDS KAMIKAZES (160) | oui | escouade existante |
| `cpgn_inf_jackalsniper_01` | RAPACE | inf | 2× cpgn_inf_jackalsniper_01 | 800 | 170 | 369 | **100** | 0.332 | 8 | RAPACE (100) | oui | escouade existante |
| `cpgn_inf_needlerelite_01` | ÉLITE NEEDLER | inf | 2× cpgn_inf_needlerelite_01 | 2100 | 79 | 408 | **125** | 1 | 8 | RAPACE (100) | oui | escouade existante |
| `cpgn_inf_odst_01` | ASCO | inf | 5× unsc_inf_odst_01, 1× unsc_inf_odstmedic_01 | 4320 | 66 | 534 | **150** | 1 | 8 | ASCO (100) | oui | escouade existante |
| `cpgn_npc_anders_01` | ANDERS | inf | 1× cpgn_npc_anders_01 | 6030 | 80 | 695 | **200** | 1 | 24 | BRUTE (150) | oui | escouade existante |
| `cpgn_npc_anders_02` | Combattez autour de geysers brûlants sur la planète aride Harvest. | inf | 1× cpgn_npc_anders_02 | 6030 | 80 | 695 | **200** | 1 | 24 | BRUTE (150) | oui | escouade à créer |
| `cpgn_npc_forge_01` | SERGENT FORGE | inf | 1× cpgn_npc_forge_01 | 10500 | 250 | 1620 | **475** | 1 | 60 | PROPHÈTE DU REGRET (400) | oui | escouade existante |
| `cpgn_npc_forgeandanders_01` | Forge et Anders | inf | 1× cpgn_npc_forge_01, 1× cpgn_npc_anders_01 | 16530 | 330 | 2336 | **675** | 2 | 60 | CHEF BRUTE (400) | oui | escouade existante |
| `cpgn_inf_spartanrocket_01` | SPARTAN 42 - DOUGLAS | inf | 1× cpgn_inf_spartanrocket_01 | 12000 | 500 | 2449 | **700** | 1 | 60 | CHEF BRUTE (400) | oui | escouade existante |
| `cpgn_inf_spartanomegarocket_01` | ÉQUIPE OMÉGA | inf | 1× cpgn_inf_spartanrocket_01 | 12000 | 500 | 2449 | **700** | 1 | 60 | CHEF BRUTE (400) | oui | escouade existante |
| `cpgn_inf_spartansniper_01` | SPARTAN 92 - JÉRÔME | inf | 1× cpgn_inf_spartansniper_01 | 12000 | 500 | 2449 | **700** | 1 | 60 | CHEF BRUTE (400) | oui | escouade existante |
| `cpgn_inf_spartanomegasniper_01` | ÉQUIPE OMÉGA | inf | 1× cpgn_inf_spartansniper_01 | 12000 | 500 | 2449 | **700** | 1 | 60 | CHEF BRUTE (400) | oui | escouade existante |
| `cpgn_inf_spartanmg_01` | SPARTAN 130 - ALICE | inf | 1× cpgn_inf_spartanmg_01 | 12000 | 600 | 2683 | **775** | 1 | 60 | CHEF BRUTE (400) | oui | escouade existante |
| `cpgn_inf_spartanomegamg_01` | ÉQUIPE OMÉGA | inf | 1× cpgn_inf_spartanmg_01 | 12000 | 600 | 2683 | **775** | 1 | 60 | CHEF BRUTE (400) | oui | escouade existante |
| `cpgn_veh_grizzly_01` | GRIZZLY | veh | 1× unsc_veh_grizzly_01 | 11807 | 136 | 1269 | **375** | 3 | 36 | SCORPION (500) | oui | escouade existante |
| `cpgn_veh_scn06rhino_01` | RHINO PLASMA | veh | 1× cpgn_veh_scn06rhino_01 | 14070 | 175 | 1569 | **450** | 1 | 36 | SCORPION (500) | oui | escouade existante |
| `cpgn_npc_forgewarthog_01` | SERGENT FORGE | veh | 1× cpgn_npc_forgewarthog_01 | 10500 | 575 | 2457 | **700** | 1 | 36 | SCORPION (500) | oui | escouade existante |
| `cpgn_npc_forgewarthogcinematic_01` | WARTHOG | veh | 1× cpgn_npc_forgewarthogcinematic_01 | 10500 | 575 | 2457 | **700** | 1 | 36 | SCORPION (500) | oui | escouade à créer |

## Candidats — Covenant

| Escouade | Nom | Type | Composition | PV | DPS | V | **Coût proposé** | Pop | Temps | Comparable | Modèle 3D | Origine |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `cov_inf_grunthorde_01` | ESCOUADE GROGNARDS | inf | 8× cov_inf_grunt_01 | 4616 | 70 | 570 | **175** | 1.6 | 24 | BRUTE (150) | oui | escouade existante |
| `cov_inf_grunthorde_02` | ESCOUADE GROGNARDS | inf | 10× cov_inf_grunt_01 | 5770 | 88 | 713 | **200** | 2 | 24 | BRUTE (150) | oui | escouade existante |

## Candidats — Flood

| Escouade | Nom | Type | Composition | PV | DPS | V | **Coût proposé** | Pop | Temps | Comparable | Modèle 3D | Origine |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `fld_air_swarm_01` | ESSAIM PARASITE | air | 4× fld_air_swarm_01 | 1800 | 220 | 629 | **175** | 2 | 19 | VAMPIRE (250) | oui | escouade existante |
| `fld_inf_infectedgruntsingle_01` | GROGNARDS INFECTÉS | inf | 1× fld_inf_infectedgrunt_01 | 394 | 8 | 54 | **25** | 0.125 | 16 | GROGNARDS KAMIKAZES (160) | oui | escouade existante |
| `fld_inf_infectedmarinesingle_01` | MARINES INFECTÉS | inf | 1× fld_inf_infectedmarine_01 | 360 | 18 | 80 | **25** | 0.25 | 16 | GROGNARDS KAMIKAZES (160) | oui | escouade existante |
| `fld_inf_infectedjackalsingle_01` | RAPACES INFECTÉS | inf | 1× fld_inf_infectedjackal_01 | 426 | 42 | 134 | **50** | 0.5 | 16 | GROGNARDS KAMIKAZES (160) | oui | escouade existante |
| `fld_inf_flamemarinesingle_01` | LANCE-FLAMMES INFECTÉS | inf | 1× fld_inf_flamemarine_01 | 646 | 40 | 161 | **50** | 0.5 | 16 | GROGNARDS KAMIKAZES (160) | oui | escouade existante |
| `fld_inf_infectedelitesingle_01` | ÉLITE INFECTÉ | inf | 1× fld_inf_infectedelite_01 | 660 | 55 | 191 | **50** | 0.5 | 16 | GROGNARDS KAMIKAZES (160) | oui | escouade existante |
| `fld_inf_infectedbrutesingle_01` | BRUTES INFECTÉS | inf | 1× fld_inf_infectedbrute_01 | 785 | 47 | 192 | **50** | 0.5 | 16 | GROGNARDS KAMIKAZES (160) | oui | escouade existante |
| `fld_inf_infectedjackal_01` | RAPACES INFECTÉS | inf | 2× fld_inf_infectedjackal_01 | 852 | 84 | 268 | **75** | 1 | 16 | GROGNARDS KAMIKAZES (160) | oui | escouade existante |
| `fld_inf_flamemarine_01` | LANCE-FLAMMES INFECTÉS | inf | 2× fld_inf_flamemarine_01 | 1292 | 80 | 321 | **100** | 1 | 16 | GROGNARDS KAMIKAZES (160) | oui | escouade existante |
| `fld_inf_infectedmarine_01` | MARINES INFECTÉS | inf | 4× fld_inf_infectedmarine_01 | 1440 | 72 | 322 | **100** | 1 | 16 | GROGNARDS KAMIKAZES (160) | oui | escouade existante |
| `fld_inf_infectedelite_01` | ÉLITE INFECTÉ | inf | 2× fld_inf_infectedelite_01 | 1320 | 110 | 381 | **100** | 1 | 8 | RAPACE (100) | oui | escouade existante |
| `fld_inf_infectedbrute_01` | BRUTES INFECTÉS | inf | 2× fld_inf_infectedbrute_01 | 1570 | 94 | 384 | **100** | 1 | 8 | RAPACE (100) | oui | escouade existante |
| `fld_inf_infectedgrunt_01` | GROGNARDS INFECTÉS | inf | 8× fld_inf_infectedgrunt_01 | 3152 | 60 | 435 | **125** | 1 | 8 | RAPACE (100) | oui | escouade existante |
| `fld_inf_infectionform_02` | FORMES D'INFECTION | inf | 3× fld_inf_infectionform_01 | 180 | 2400 | 657 | **200** | 0.3 | 8 | LANCE-FLAMMES (100) | oui | escouade existante |
| `fld_inf_infectionform_03` | FORMES D'INFECTION | inf | 3× fld_inf_infectionform_02 | 180 | 2400 | 657 | **200** | 0.3 | 8 | LANCE-FLAMMES (100) | oui | escouade existante |
| `fld_inf_infectionform_01` | FORMES D'INFECTION | inf | 9× fld_inf_infectionform_01 | 540 | 7200 | 1972 | **575** | 0.9 | 60 | ARBITER (400) | oui | escouade existante |
| `fld_inf_rhinodillo_01` | FORME DESTRUCTRICE | veh | 1× fld_inf_rhinodillo_01 | 5000 | 180 | 949 | **275** | 2 | 23 | LOCUSTE (300) | oui | escouade existante |

## Candidats — Neutres

| Escouade | Nom | Type | Composition | PV | DPS | V | **Coût proposé** | Pop | Temps | Comparable | Modèle 3D | Origine |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `creep_inf_rebelgrunt_01` | GROGNARDS REBELLES | inf | 6× creep_inf_grunt_01 | 2166 | 34 | 270 | **75** | 0.75 | 16 | GROGNARDS KAMIKAZES (160) | oui | escouade existante |
| `creep_inf_rebelneedlergrunt_01` | GROGNARDS REBELLES | inf | 6× creep_inf_needlergrunt_01 | 2166 | 34 | 270 | **75** | 0.75 | 16 | GROGNARDS KAMIKAZES (160) | oui | escouade existante |
| `creep_inf_rebelmixedgrunts_01` | GROGNARDS REBELLES | inf | 3× creep_inf_needlergrunt_01, 3× creep_inf_grunt_01 | 2166 | 34 | 270 | **75** | 0.75 | 16 | GROGNARDS KAMIKAZES (160) | oui | escouade existante |
| `creep_rebel_sniper_01` | SNIPERS REBELLES | inf | 2× creep_rebel_sniper_01 | 1320 | 80 | 325 | **100** | 1 | 16 | GROGNARDS KAMIKAZES (160) | oui | escouade existante |
| `creep_inf_jackal_01` | PIRATE RAPACE | inf | 4× creep_inf_jackal_01 | 3408 | 36 | 350 | **100** | 1 | 8 | MARINES (100) | oui | escouade existante |
| `creep_inf_sniperjackal_01` | PIRATE RAPACE | inf | 2× creep_inf_sniperjackal_01 | 1704 | 84 | 378 | **100** | 1 | 8 | RAPACE (100) | oui | escouade existante |
| `creep_rebel_infantry_01` | INFANTERIE REBELLE | inf | 4× creep_rebel_infantry_01 | 2640 | 56 | 384 | **100** | 1 | 8 | RAPACE (100) | oui | escouade existante |
| `creep_inf_needlerjackal_01` | PIRATE RAPACE | inf | 4× creep_inf_needlerjackal_01 | 3408 | 72 | 495 | **150** | 1 | 8 | ASCO (100) | oui | escouade existante |
