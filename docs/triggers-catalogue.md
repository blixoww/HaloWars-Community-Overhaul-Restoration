# Catalogue des triggerscripts (généré par `tools/trigger_catalog.py`)

154 conditions et 483 effets distincts (type + version), relevés dans 125 fichiers. Données complètes : `docs/triggers-catalogue.json`.

## Conditions

| Type | v | DBID | Usages | Paramètres (SigID : nom ← types) |
|---|---|---|---|---|
| AICanGetDifficultySetting | 1 | 920 | 17 | • 1 : PlayerID ← Player<br>• 2 : SettingName ← String<br>• 3 : Default (opt.) ← String<br>→ 4 : Value (opt.) ← Float |
| AITopicGetTickets | 1 | 1059 | 1 | • 1 : TopicID ← Integer<br>→ 2 : TicketCount ← Integer |
| AITopicIsActive | 1 | 600 | 4 | • 1 : AITopicID ← Integer |
| ASYNCPlayerSelectingSquad | 1 | 280 | 2 | • 1 : Player ← Player<br>• 2 : Squad ← Squad |
| ASYNCPlayerSelectingUnit | 2 | 20 | 1 | • 1 : Player ← Player<br>• 2 : SelectingUnit ← Unit |
| ASYNCUnitsOnScreenSelected | 1 | 1053 | 1 | • 1 : Player ← Player<br>• 2 : SearchRadius (opt.) ← Float<br>• 3 : Location (opt.) ← Vector<br>• 4 : IgnoreTypes (opt.) ← ObjectTypeList |
| BidState | 1 | 586 | 10 | • 1 : BidID ← Integer<br>• 2 : BidState ← BidState |
| BuildingCommandDone | 1 | 596 | 285 | • 1 : BuildingCommandState ← BuildingCommandState<br>→ 2 : Squad (opt.) ← Squad<br>→ 3 : SquadList (opt.) ← SquadList |
| CanGetCentroid | 1 | 621 | 1 | • 1 : SquadList ← SquadList<br>→ 2 : Centroid ← Vector |
| CanGetCoopPlayer | 1 | 991 | 1 | • 1 : TestPlayer ← Player<br>→ 2 : CoopPlayer ← Player |
| CanGetCorpseUnits | 1 | 844 | 28 | • 1 : Location (opt.) ← Vector<br>• 2 : Radius (opt.) ← Float<br>→ 3 : CorpseUnits (opt.) ← UnitList<br>→ 4 : NumCorpseUnits (opt.) ← Integer |
| CanGetCTFMissionTarget | 1 | 1081 | 1 | • 1 : AIPlayer ← Player<br>→ 2 : MissionTargetID ← Integer |
| CanGetDesignSpheres | 1 | 974 | 5 | • 1 : Type (opt.) ← String<br>→ 2 : CenterPointList ← VectorList<br>→ 3 : RadiusList ← FloatList |
| CanGetGreatestThreat | 1 | 743 | 2 | • 1 : TargetSquad ← Squad<br>→ 2 : ThreatSquad ← Squad |
| CanGetHoverPoint | 1 | 990 | 24 | • 1 : Player ← Player<br>→ 2 : HoverPoint ← Vector |
| CanGetOneDesignLine | 1 | 865 | 108 | • 1 : DesignLineList ← DesignLineList<br>• 2 : ListPosition ← ListPosition<br>→ 3 : FoundDesignLine (opt.) ← DesignLine |
| CanGetOneFloat | 1 | 885 | 42 | • 1 : FloatList ← FloatList<br>• 2 : ListPosition ← ListPosition<br>→ 3 : FoundFloat (opt.) ← Float |
| CanGetOneInteger | 1 | 552 | 323 | • 1 : IntegerList ← IntegerList<br>• 2 : ListPosition ← ListPosition<br>→ 3 : FoundInteger ← Integer |
| CanGetOneLocation | 1 | 565 | 93 | • 1 : LocationList ← VectorList<br>• 2 : ListPosition ← ListPosition<br>→ 3 : FoundLocation ← Vector |
| CanGetOneObject | 1 | 835 | 56 | • 1 : ObjectList ← ObjectList<br>• 2 : ListPosition ← ListPosition<br>→ 3 : FoundObject ← Object |
| CanGetOnePlayer | 1 | 434 | 30 | • 1 : PlayerList ← PlayerList<br>• 2 : ListPosition ← ListPosition<br>→ 3 : FoundPlayer ← Player |
| CanGetOneProtoObject | 1 | 485 | 16 | • 1 : ProtoObjectList ← ProtoObjectList<br>• 2 : ListPosition ← ListPosition<br>→ 4 : ProtoObject ← ProtoObject |
| CanGetOneProtoSquad | 1 | 486 | 403 | • 1 : ProtoSquadList ← ProtoSquadList<br>• 2 : ListPosition ← ListPosition<br>→ 3 : ProtoSquad ← ProtoSquad |
| CanGetOneSocketUnit | 1 | 909 | 57 | • 1 : ParentBuilding ← Unit<br>• 2 : BuildingSocketIndex (opt.) ← Integer<br>• 3 : TurretSocketIndex (opt.) ← Integer<br>→ 4 : BuildingSocket (opt.) ← Unit<br>→ 5 : TurretSocket (opt.) ← Unit |
| CanGetOneSquad | 1 | 357 | 1102 | • 1 : SquadList ← SquadList<br>• 2 : ListPosition ← ListPosition<br>→ 3 : FoundSquad ← Squad |
| CanGetOneTeam | 1 | 435 | 4 | • 1 : TeamList ← TeamList<br>• 2 : ListPosition ← ListPosition<br>→ 3 : FoundTeam ← Team |
| CanGetOneTech | 1 | 488 | 28 | • 1 : TechList ← TechList<br>• 2 : ListPosition ← ListPosition<br>→ 3 : Tech ← Tech |
| CanGetOneUnit | 1 | 356 | 371 | • 1 : UnitList ← UnitList<br>• 2 : ListPosition ← ListPosition<br>→ 3 : FoundUnit ← Unit |
| CanGetRandomLocation | 1 | 956 | 70 | • 1 : OrigLocation ← Vector<br>• 2 : InnerRadius (opt.) ← Float<br>• 3 : OuterRadius ← Float<br>• 4 : TestObstructions (opt.) ← Bool<br>• 5 : TestPathing (opt.) ← Bool<br>• 6 : TestProtoObject (opt.) ← ProtoObject<br>• 7 : TestProtoSquad (opt.) ← ProtoSquad<br>→ 8 : RandomLocation ← Vector |
| CanGetSocketParentBuilding | 1 | 954 | 7 | • 1 : SocketUnit ← Unit<br>→ 2 : ParentBuilding ← Unit |
| CanGetSocketPlugUnit | 1 | 986 | 9 | • 1 : SocketUnit ← Unit<br>→ 2 : PlugUnit (opt.) ← Unit |
| CanGetSocketUnits | 2 | 908 | 90 | • 1 : ParentBuilding ← Unit<br>→ 2 : BuildingSockets (opt.) ← UnitList<br>→ 3 : TurretSockets (opt.) ← UnitList<br>• 4 : EmptySocketsOnly (opt.) ← Bool |
| CanGetSquads | 6 | 4 | 10 | • 1 : FilterLocation (opt.) ← Vector<br>• 2 : FilterDistance (opt.) ← Float<br>• 3 : FilterPlayer (opt.) ← Player<br>• 6 : FilterProtoSquad (opt.) ← ProtoSquad<br>→ 7 : FoundSquadCount (opt.) ← Integer<br>→ 9 : FoundSquads (opt.) ← SquadList<br>• 10 : FilterSquadList (opt.) ← SquadList<br>• 11 : FilterObjectType (opt.) ← ObjectType<br>• 12 : FilterPlayerList (opt.) ← PlayerList |
| CanGetSquads | 7 | 4 | 3 | • 1 : FilterLocation (opt.) ← Vector<br>• 2 : FilterRadius (opt.) ← Float<br>• 3 : FilterPlayer (opt.) ← Player<br>• 6 : FilterProtoSquad (opt.) ← ProtoSquad<br>→ 7 : FoundSquadCount (opt.) ← Integer<br>→ 9 : FoundSquads (opt.) ← SquadList<br>• 10 : FilterSquadList (opt.) ← SquadList<br>• 11 : FilterObjectType (opt.) ← ObjectType<br>• 12 : FilterPlayerList (opt.) ← PlayerList<br>• 13 : FilterBoxExtent1 (opt.) ← Vector<br>• 14 : FilterBoxExtent2 (opt.) ← Vector |
| CanGetSquads | 8 | 4 | 29 | • 1 : FilterLocation (opt.) ← Vector<br>• 2 : FilterRadius (opt.) ← Float<br>• 3 : FilterPlayer (opt.) ← Player<br>• 6 : FilterProtoSquad (opt.) ← ProtoSquad<br>→ 7 : FoundSquadCount (opt.) ← Integer<br>→ 9 : FoundSquads (opt.) ← SquadList<br>• 10 : FilterSquadList (opt.) ← SquadList<br>• 11 : FilterObjectType (opt.) ← ObjectType<br>• 12 : FilterPlayerList (opt.) ← PlayerList<br>• 15 : FilterBoxForward (opt.) ← Vector<br>• 16 : FilterBoxHalfX (opt.) ← Float<br>• 17 : FilterBoxHalfY (opt.) ← Float<br>• 18 : FilterBoxHalfZ (opt.) ← Float |
| CanGetSquads | 9 | 4 | 1176 | • 1 : FilterLocation (opt.) ← Vector<br>• 2 : FilterRadius (opt.) ← Float<br>• 3 : FilterPlayer (opt.) ← Player<br>• 6 : FilterProtoSquad (opt.) ← ProtoSquad<br>→ 7 : FoundSquadCount (opt.) ← Integer<br>→ 9 : FoundSquads (opt.) ← SquadList<br>• 10 : FilterSquadList (opt.) ← SquadList<br>• 11 : FilterObjectType (opt.) ← ObjectType<br>• 12 : FilterPlayerList (opt.) ← PlayerList<br>• 15 : FilterBoxForward (opt.) ← Vector<br>• 16 : FilterBoxHalfX (opt.) ← Float<br>• 17 : FilterBoxHalfY (opt.) ← Float<br>• 18 : FilterBoxHalfZ (opt.) ← Float<br>• 19 : IgnoreAirUnits (opt.) ← Bool |
| CanGetUnitLaunchLocation | 1 | 714 | 2 | • 1 : AttackingUnit ← Unit<br>→ 2 : LaunchLocation ← Vector |
| CanGetUnits | 5 | 2 | 33 | • 1 : FilterLocation (opt.) ← Vector<br>• 2 : FilterDistance (opt.) ← Float<br>• 3 : FilterPlayer (opt.) ← Player<br>• 4 : FilterObjectType (opt.) ← ObjectType<br>→ 6 : FoundUnitCount (opt.) ← Integer<br>→ 8 : FoundUnits (opt.) ← UnitList<br>• 9 : FilterUnitList (opt.) ← UnitList<br>• 10 : FilterPlayerList (opt.) ← PlayerList |
| CanGetUnits | 6 | 2 | 491 | • 1 : FilterLocation (opt.) ← Vector<br>• 2 : FilterDistance (opt.) ← Float<br>• 3 : FilterPlayer (opt.) ← Player<br>• 4 : FilterObjectType (opt.) ← ObjectType<br>→ 6 : FoundUnitCount (opt.) ← Integer<br>→ 8 : FoundUnits (opt.) ← UnitList<br>• 9 : FilterUnitList (opt.) ← UnitList<br>• 10 : FilterPlayerList (opt.) ← PlayerList<br>• 11 : FilterBoxForward (opt.) ← Vector<br>• 13 : FilterBoxHalfX (opt.) ← Float<br>• 14 : FilterBoxHalfY (opt.) ← Float<br>• 15 : FilterBoxHalfZ (opt.) ← Float |
| CanGetUnitsAlongRay | 2 | 558 | 4 | • 1 : Start ← Vector<br>• 2 : End ← Vector<br>• 3 : Radius (opt.) ← Float<br>→ 4 : ResultUnitList (opt.) ← UnitList<br>• 5 : Sort (opt.) ← Bool<br>• 6 : ReverseSort (opt.) ← Bool<br>• 7 : DebugColor (opt.) ← Color |
| CanPayCost | 1 | 15 | 9 | • 1 : Player ← Player<br>• 2 : ResourceAmount ← Cost |
| CanRemoveOneFloat | 1 | 975 | 3 | • 1 : FloatList ← FloatList<br>• 2 : ListPosition ← ListPosition<br>→ 3 : RemovedFloat ← Float |
| CanRemoveOneInteger | 1 | 563 | 19 | • 1 : IntegerList ← IntegerList<br>• 2 : ListPosition ← ListPosition<br>→ 3 : RemovedInteger ← Integer |
| CanRemoveOneLocation | 1 | 566 | 5 | • 1 : LocationList ← VectorList<br>• 2 : ListPosition ← ListPosition<br>→ 3 : RemovedLocation ← Vector |
| CanRemoveOneProtoObject | 1 | 583 | 1 | • 1 : ProtoObjectList ← ProtoObjectList<br>• 2 : ListPosition ← ListPosition<br>→ 3 : RemovedProtoObject ← ProtoObject |
| CanRemoveOneProtoSquad | 1 | 584 | 1 | • 1 : ProtoSquadList ← ProtoSquadList<br>• 2 : ListPosition ← ListPosition<br>→ 3 : RemovedProtoSquad ← ProtoSquad |
| CanRemoveOneTech | 1 | 585 | 1 | • 1 : TechList ← TechList<br>• 2 : ListPosition ← ListPosition<br>→ 3 : RemovedTech ← Tech |
| CanRetrieveExternalFloat | 1 | 977 | 10 | → 1 : Float ← Float |
| CanRetrieveExternalLocation | 1 | 440 | 24 | → 1 : Location ← Vector |
| CanRetrieveExternalLocationList | 2 | 441 | 6 | → 2 : VectorList ← VectorList |
| CanRetrieveExternals | 2 | 192 | 72 | → 1 : ExternPlayer (opt.) ← Player<br>→ 2 : ExternPower (opt.) ← Power<br>→ 3 : ExternSquad (opt.) ← Squad<br>→ 4 : ExternUnit (opt.) ← Unit<br>→ 5 : ExternCost (opt.) ← Cost<br>→ 6 : ExternUnitList (opt.) ← UnitList<br>→ 7 : ExternSquadList (opt.) ← SquadList |
| CanUsePower | 1 | 27 | 23 | • 1 : Player ← Player<br>• 2 : Power ← Power |
| ChatCompleted | 2 | 905 | 523 | • 2 : Delay (opt.) ← Time |
| CheckAndSetFalse | 1 | 1056 | 41 | → 2 : Bool ← Bool |
| CheckDifficulty | 2 | 972 | 506 | • 1 : Player ← Player<br>• 2 : Difficulty ← Difficulty<br>• 3 : Operator ← Operator |
| CheckDiplomacy | 1 | 362 | 2 | • 1 : Unit (opt.) ← Unit<br>• 2 : UnitList (opt.) ← UnitList<br>• 3 : Squad (opt.) ← Squad<br>• 4 : SquadList (opt.) ← SquadList<br>• 5 : Diplomacy ← Diplomacy<br>• 6 : ComparePlayer (opt.) ← Player<br>• 7 : CompareTeam (opt.) ← Team |
| CheckModeChange | 1 | 386 | 27 | • 1 : Squad ← Squad<br>→ 2 : IsNormal (opt.) ← Bool<br>→ 3 : Result (opt.) ← Bool |
| CheckPlacement | 4 | 82 | 4 | • 1 : Player ← Player<br>• 2 : Location ← Vector<br>• 3 : PlacementProtoObject (opt.) ← ProtoObject<br>• 4 : CheckObstruction (opt.) ← Bool<br>• 5 : LOSType (opt.) ← LOSType<br>• 6 : SearchScale (opt.) ← Integer<br>→ 7 : Suggestion (opt.) ← Vector<br>• 8 : LOSCenterOnly (opt.) ← Bool |
| CheckPlacement | 6 | 82 | 7 | • 1 : Player ← Player<br>• 2 : Location ← Vector<br>• 3 : PlacementProtoObject (opt.) ← ProtoObject<br>• 4 : CheckObstruction (opt.) ← Bool<br>• 5 : LOSType (opt.) ← LOSType<br>• 6 : SearchScale (opt.) ← Integer<br>→ 7 : Suggestion (opt.) ← Vector<br>• 8 : LOSCenterOnly (opt.) ← Bool<br>• 9 : PlacementProtoSquad (opt.) ← ProtoSquad<br>• 10 : CheckUnitObstructions (opt.) ← Bool<br>• 11 : CheckSquadObstructions (opt.) ← Bool |
| CheckPop | 1 | 763 | 46 | • 1 : ProtoSquad ← ProtoSquad<br>• 2 : CheckBids (opt.) ← Bool<br>• 3 : BonusLimit (opt.) ← Integer<br>→ 4 : NumCanTrain (opt.) ← Integer<br>• 5 : Player ← Player |
| CheckResourcesTotals | 1 | 340 | 25 | • 1 : Player ← Player<br>• 2 : Compare ← Cost |
| CinematicCompleted | 1 | 906 | 59 |  |
| CompareAIMissionState | 1 | 547 | 94 | • 1 : MissionID ← Integer<br>• 2 : MissionState ← MissionState |
| CompareAIMissionType | 1 | 546 | 2 | • 1 : MissionID ← Integer<br>• 2 : MissionType ← MissionType |
| CompareBool | 1 | 114 | 3095 | • 1 : FirstBool ← Bool<br>• 2 : CompareType ← Operator<br>• 3 : SecondBool ← Bool |
| CompareCiv | 1 | 240 | 14 | • 1 : FirstCiv ← Civ<br>• 2 : CompareType ← Operator<br>• 3 : SecondCiv ← Civ |
| CompareCount | 1 | 14 | 346 | • 1 : FirstCount ← Integer<br>• 2 : CompareType ← Operator<br>• 3 : SecondCount ← Integer |
| CompareDesignLine | 1 | 866 | 16 | • 1 : FirstDesignLine ← DesignLine<br>• 2 : CompareTyper ← Operator<br>• 3 : SecondDesignLine ← DesignLine |
| CompareFloat | 1 | 453 | 1042 | • 1 : FirstFloat ← Float<br>• 2 : CompareType ← Operator<br>• 3 : SecondFloat ← Float |
| CompareHitpoints | 1 | 182 | 12 | • 1 : FirstHitpoints ← Float<br>• 2 : CompareType ← Operator<br>• 3 : SecondHitpoints ← Float |
| CompareInteger | 1 | 14 | 1999 | • 1 : FirstCount ← Integer<br>• 2 : CompareType ← Operator<br>• 3 : SecondCount ← Integer |
| CompareLeader | 1 | 476 | 17 | • 1 : FirstLeader ← Leader<br>• 2 : CompareType ← Operator<br>• 3 : SecondLeader ← Leader |
| CompareLocStringID | 1 | 825 | 1 | • 1 : FirstLocString ← LocStringID<br>• 2 : Operator ← Operator<br>• 3 : SecondLocString ← LocStringID |
| ComparePercent | 1 | 175 | 153 | • 1 : FirstPercent ← Float<br>• 2 : CompareType ← Operator<br>• 3 : SecondPercent ← Float |
| ComparePlayers | 1 | 428 | 72 | • 1 : FirstPlayer ← Player<br>• 2 : Operator ← Operator<br>• 3 : SecondPlayer ← Player |
| ComparePlayerSquadCount | 1 | 606 | 3 | • 1 : Player ← Player<br>• 2 : ProtoSquad (opt.) ← ProtoSquad<br>• 3 : CompareType ← Operator<br>• 4 : CompareCount ← Integer<br>• 5 : IncludeTraining (opt.) ← Bool |
| ComparePlayerUnitCount | 2 | 436 | 1 | • 1 : Player ← Player<br>• 2 : ObjectType (opt.) ← ObjectType<br>• 3 : CompareType ← Operator<br>• 4 : CompareCount ← Integer<br>• 5 : IncludeTraining (opt.) ← Bool |
| ComparePopulation | 1 | 352 | 8 | • 1 : Player ← Player<br>• 2 : PopBucket ← PopBucket<br>• 3 : CompareType ← Operator<br>• 4 : Amount ← Integer |
| CompareProtoObject | 1 | 575 | 193 | • 1 : FirstProtoObject ← ProtoObject<br>• 2 : CompareType ← Operator<br>• 3 : SecondProtoObject ← ProtoObject |
| CompareProtoSquad | 1 | 513 | 120 | • 1 : FirstProtoSquad ← ProtoSquad<br>• 2 : CompareType ← Operator<br>• 3 : SecondProtoSquad ← ProtoSquad |
| CompareString | 1 | 171 | 10 | • 1 : FirstString ← String<br>• 2 : CompareType ← Operator<br>• 3 : SecondString ← String |
| CompareTeams | 1 | 429 | 5 | • 1 : FirstTeam ← Team<br>• 2 : Operator ← Operator<br>• 3 : SecondTeam ← Team |
| CompareTech | 1 | 576 | 22 | • 1 : FirstTech ← Tech<br>• 2 : CompareType ← Operator<br>• 3 : SecondTech ← Tech |
| CompareTime | 1 | 170 | 186 | • 1 : FirstTime ← Time<br>• 2 : CompareType ← Operator<br>• 3 : SecondTime ← Time |
| CompareUnit | 1 | 1028 | 2 | • 1 : FirstUnit ← Unit<br>• 2 : CompareType ← Operator<br>• 3 : SecondUnit ← Unit |
| CompareVector | 1 | 752 | 205 | • 1 : VectorA ← Vector<br>• 2 : VectorB ← Vector<br>• 3 : Epsilion (opt.) ← Float |
| ConceptGetCommand | 1 | 930 | 10 | • 1 : Player ← Player<br>• 2 : Concept ← Concept<br>→ 3 : Command ← Integer |
| ConceptGetStateChange | 1 | 931 | 9 | • 1 : Player ← Player<br>• 2 : Concept ← Concept<br>→ 3 : State ← Integer |
| ContainsGarrisoned | 3 | 136 | 5 | • 1 : ContainerUnit ← Unit<br>• 2 : PlayerFilter (opt.) ← Player<br>• 3 : ObjectTypeFilter (opt.) ← ObjectType |
| CustomCommandCheck | 1 | 635 | 60 | • 1 : CommandID ← Integer<br>→ 2 : Count (opt.) ← Integer |
| EventTriggered | 1 | 813 | 237 | • 1 : EventID ← Integer |
| FadeCompleted | 1 | 913 | 2 |  |
| GameTime | 1 | 266 | 11 | • 1 : CompareType ← Operator<br>• 2 : CompareTime ← Time |
| GameTimeReached | 1 | 268 | 769 | • 1 : TestTime ← Time<br>→ 2 : TimeRemaining (opt.) ← Time |
| GetTableRow | 1 | 762 | 7 | • 1 : TableID ← Integer<br>• 2 : RowID ← Integer<br>• 3 : UserClassType ← UserClassType<br>→ 5 : Building ← ObjectType/ProtoSquad/Tech<br>→ 6 : BuildCount ← Integer/ObjectType<br>→ 7 : Priority ← Integer |
| HasGarrisoned | 2 | 602 | 18 | • 1 : Squad ← Squad<br>→ 2 : NumGarrisoned (opt.) ← Integer |
| IsAlive | 3 | 80 | 439 | • 3 : TestUnit (opt.) ← Unit<br>• 4 : TestUnitList (opt.) ← UnitList<br>• 5 : TestSquad (opt.) ← Squad<br>• 6 : TestSquadList (opt.) ← SquadList |
| IsAttached | 1 | 604 | 10 | • 1 : TestSquad ← Squad |
| IsAttacking | 3 | 709 | 18 | • 1 : TestSquad (opt.) ← Squad<br>→ 2 : TargetedUnit (opt.) ← Unit<br>→ 3 : TargetedSquad (opt.) ← Squad<br>• 4 : TestSquads (opt.) ← SquadList<br>→ 5 : TargetedUnits (opt.) ← UnitList<br>→ 6 : TargetedSquads (opt.) ← SquadList |
| IsBuilt | 1 | 414 | 61 | • 1 : Unit (opt.) ← Unit<br>• 2 : Squad (opt.) ← Squad |
| IsCapturing | 1 | 723 | 1 | • 1 : Unit (opt.) ← Unit<br>• 2 : Squad (opt.) ← Squad |
| IsConfigDefined | 1 | 629 | 71 | • 1 : ConfigName ← String |
| IsCoop | 1 | 627 | 152 |  |
| IsDead | 3 | 81 | 858 | • 3 : TestUnit (opt.) ← Unit<br>• 4 : TestUnitList (opt.) ← UnitList<br>• 5 : TestSquad (opt.) ← Squad<br>• 6 : TestSquadList (opt.) ← SquadList |
| IsEmptySocketUnit | 1 | 942 | 9 | • 1 : SocketUnit ← Unit |
| IsForbidden | 1 | 944 | 7 | • 1 : Player ← Player<br>• 2 : ProtoSquad (opt.) ← ProtoSquad<br>• 3 : ProtoObject (opt.) ← ProtoObject<br>• 4 : Tech (opt.) ← Tech |
| IsGarrisoned | 2 | 603 | 24 | • 1 : Squad (opt.) ← Squad<br>• 2 : SquadList (opt.) ← SquadList |
| IsGathering | 1 | 722 | 1 | • 1 : Unit (opt.) ← Unit<br>• 2 : Squad (opt.) ← Squad |
| IsHitched | 1 | 800 | 2 | • 2 : Squad ← Squad<br>→ 3 : HitchedToSquad (opt.) ← Squad |
| IsIdle | 1 | 264 | 170 | • 1 : Unit (opt.) ← Unit<br>• 2 : Squad (opt.) ← Squad<br>→ 3 : IdleDuration (opt.) ← Time |
| IsMap | 1 | 1087 | 1 | • 1 : MapName ← String |
| IsMoving | 1 | 416 | 25 | • 1 : Unit (opt.) ← Unit<br>• 2 : Squad (opt.) ← Squad |
| IsObjectType | 2 | 649 | 50 | • 1 : Squad (opt.) ← Squad<br>• 2 : ObjectType ← ObjectType<br>• 3 : Unit (opt.) ← Unit<br>• 4 : Object (opt.) ← Object<br>• 5 : ProtoObject (opt.) ← ProtoObject |
| IsOwnedBy | 3 | 29 | 14 | • 2 : Player ← Player<br>• 4 : TestUnit (opt.) ← Unit<br>• 5 : TestUnitList (opt.) ← UnitList<br>• 6 : TestSquad (opt.) ← Squad<br>• 7 : TestSquadList (opt.) ← SquadList |
| IsOwnedBy | 4 | 29 | 67 | • 2 : Player (opt.) ← Player<br>• 4 : TestUnit (opt.) ← Unit<br>• 5 : TestUnitList (opt.) ← UnitList<br>• 6 : TestSquad (opt.) ← Squad<br>• 7 : TestSquadList (opt.) ← SquadList<br>• 8 : Team (opt.) ← Team |
| IsProtoObject | 2 | 30 | 4 | • 2 : ProtoObject ← ProtoObject<br>• 3 : Unit ← Unit |
| IsSelectable | 1 | 899 | 1 | • 1 : Unit (opt.) ← Unit<br>• 2 : UnitList (opt.) ← UnitList<br>• 3 : Squad (opt.) ← Squad<br>• 4 : SquadList (opt.) ← SquadList<br>• 5 : Object (opt.) ← Object<br>• 6 : ObjectList (opt.) ← ObjectList |
| IsUnderAttack | 1 | 461 | 3 | • 1 : Squad ← Squad<br>• 2 : Interval ← Time |
| IsUnderAttack | 2 | 461 | 44 | • 1 : Squad (opt.) ← Squad<br>• 2 : Interval ← Time<br>• 3 : SquadList (opt.) ← SquadList |
| MarkerSquadsInArea | 1 | 980 | 7 | • 1 : SquadList ← SquadList<br>• 2 : Point ← Vector<br>• 3 : Radius ← Float<br>→ 4 : ResultsList (opt.) ← SquadList |
| NextKBBase | 1 | 444 | 2 | • 1 : Iterator ← Iterator<br>→ 2 : NextKBBase ← KBBase |
| NextLocation | 1 | 292 | 69 | • 1 : LocationIterator ← Iterator<br>→ 2 : NextLocation ← Vector |
| NextPlayer | 1 | 118 | 52 | • 1 : PlayerIterator ← Iterator<br>→ 2 : NextPlayer ← Player |
| NextProtoSquad | 1 | 495 | 1 | • 1 : Iterator ← Iterator<br>→ 2 : ProtoSquad ← ProtoSquad |
| NextSquad | 1 | 141 | 187 | • 1 : SquadIterator ← Iterator<br>→ 2 : NextSquad ← Squad |
| NextTeam | 1 | 119 | 2 | • 1 : TeamIterator ← Iterator<br>→ 2 : NextTeam ← Team |
| NextUnit | 1 | 140 | 108 | • 1 : UnitIterator ← Iterator<br>→ 2 : NextUnit ← Unit |
| PlayerInState | 2 | 131 | 53 | • 1 : Player ← Player<br>• 3 : PlayerState ← PlayerState |
| PlayerIsComputerAI | 1 | 740 | 14 | • 1 : Player ← Player |
| PlayerIsHuman | 1 | 426 | 13 | • 1 : Player ← Player |
| PlayerUsingLeader | 1 | 477 | 40 | • 1 : Player ← Player<br>• 2 : Leader ← Leader |
| ProtoObjectListContains | 1 | 577 | 11 | • 1 : ProtoObjectList ← ProtoObjectList<br>• 2 : ProtoObject ← ProtoObject |
| ProtoSquadListContains | 1 | 578 | 4 | • 1 : ProtoSquadList ← ProtoSquadList<br>• 2 : ProtoSquad ← ProtoSquad |
| RefCountSquad | 1 | 315 | 9 | • 1 : Squad (opt.) ← Squad<br>• 2 : SquadList (opt.) ← SquadList<br>• 3 : RefCountType ← RefCountType<br>• 4 : CompareType (opt.) ← Operator<br>• 5 : CompareCount (opt.) ← Integer<br>→ 6 : MaxCount (opt.) ← Integer |
| RefCountUnit | 1 | 314 | 12 | • 1 : Unit (opt.) ← Unit<br>• 2 : UnitList (opt.) ← UnitList<br>• 3 : Squad (opt.) ← Squad<br>• 4 : SquadList (opt.) ← SquadList<br>• 5 : RefCountType ← RefCountType<br>→ 6 : MaxCount (opt.) ← Integer<br>• 7 : CompareType (opt.) ← Operator<br>• 8 : CompareCount (opt.) ← Integer |
| SquadLocationDistance | 1 | 238 | 56 | • 1 : Squad ← Squad<br>• 2 : Location ← Vector<br>• 3 : CompareType ← Operator<br>• 4 : CompareDistance ← Float |
| TechListContains | 2 | 579 | 2 | • 1 : TechList ← TechList<br>• 2 : Tech ← Tech |
| TechStatus | 2 | 5 | 18 | • 1 : Player ← Player<br>• 2 : Tech ← Tech<br>• 3 : TechStatus ← TechStatus<br>• 4 : UniqueUnit (opt.) ← Unit |
| TimerIsDone | 1 | 661 | 24 | • 1 : TimerID ← Integer<br>→ 2 : CurrentTime (opt.) ← Time |
| TriggerActiveTime | 1 | 7 | 3316 | • 1 : CompareType ← Operator<br>• 2 : CompareTime ← Time |
| UIButtonPressed | 2 | 527 | 6 | • 1 : UIButton ← UIButton<br>→ 2 : X (opt.) ← Float<br>→ 3 : Y (opt.) ← Float<br>→ 4 : Analog (opt.) ← Float<br>→ 5 : ActionModifier (opt.) ← Bool<br>→ 6 : SpeedModifier (opt.) ← Bool |
| UILocationCancel | 1 | 17 | 14 | • 1 : UILocation ← UILocation |
| UILocationMinigameCancel | 1 | 895 | 1 | • 1 : UILocationMinigame ← UILocationMinigame |
| UILocationMinigameOK | 1 | 894 | 1 | • 1 : UILocationMinigame ← UILocationMinigame<br>→ 2 : ResultLocation ← Vector<br>→ 3 : ResultQuality ← Float |
| UILocationMinigameUILockError | 1 | 896 | 1 | • 1 : UILocationMinigame ← UILocationMinigame |
| UILocationMinigameWaiting | 1 | 893 | 1 | • 1 : UILocationMinigame ← UILocationMinigame |
| UILocationOK | 1 | 16 | 14 | • 1 : UILocation ← UILocation<br>→ 2 : ResultLocation ← Vector |
| UILocationUILockError | 1 | 327 | 14 | • 1 : UILocation ← UILocation |
| UILocationWaiting | 1 | 331 | 14 | • 1 : UILocation ← UILocation |
| UISquadListCancel | 1 | 641 | 2 | • 1 : UISquadList ← UISquadList |
| UISquadListOK | 1 | 640 | 2 | • 1 : UISquadList ← UISquadList<br>→ 2 : ResultSquadList ← SquadList |
| UISquadListUILockError | 1 | 642 | 2 | • 1 : UISquadList ← UISquadList |
| UISquadListWaiting | 1 | 643 | 2 | • 1 : UISquadList ← UISquadList |
| UnitUnitDistance | 2 | 8 | 8 | • 1 : FirstUnit ← Unit<br>• 2 : SecondUnit ← Unit<br>• 3 : CompareType ← Operator<br>• 4 : CompareDistance ← Float |

## Effects

| Type | v | DBID | Usages | Paramètres (SigID : nom ← types) |
|---|---|---|---|---|
| AddXP | 1 | 852 | 2 | • 1 : Squad (opt.) ← Squad<br>• 2 : SquadList (opt.) ← SquadList<br>• 3 : XP ← Float |
| AIAddTeleporterZone | 1 | 1031 | 8 | • 1 : TeleporterUnit ← Unit<br>• 2 : BoxExtent1 (opt.) ← Vector<br>• 3 : BoxExtent2 (opt.) ← Vector<br>• 4 : SpherePos (opt.) ← Vector<br>• 5 : SpereRad (opt.) ← Float |
| AIAnalyzeKBSquadList | 1 | 673 | 11 | • 1 : KBSquadList ← KBSquadList<br>→ 2 : AISquadAnalysis ← AISquadAnalysis |
| AIAnalyzeOffenseAToB | 1 | 669 | 10 | • 1 : AnalysisA ← AISquadAnalysis<br>• 2 : AnalysisB ← AISquadAnalysis<br>→ 3 : OffenseAToB ← Float |
| AIAnalyzeProtoSquadList | 1 | 674 | 44 | • 1 : ProtoSquadList ← ProtoSquadList<br>• 2 : Player ← Player<br>→ 3 : AISquadAnalysis ← AISquadAnalysis |
| AIAnalyzeSquadList | 1 | 668 | 90 | • 1 : SquadList ← SquadList<br>→ 2 : AISquadAnalysis ← AISquadAnalysis |
| AIBindLog | 3 | 720 | 1 | • 3 : Player ← Player<br>• 4 : TraceOn (opt.) ← Bool<br>• 5 : GroupToLog (opt.) ← Group |
| AICalculateOffenseRatioAToB | 1 | 914 | 14 | • 1 : AnalysisA ← AISquadAnalysis<br>• 2 : AnalysisB ← AISquadAnalysis<br>→ 3 : RatioAToB ← Float |
| AIClearOpportunityRequests | 1 | 881 | 1 | • 1 : PlayerID ← Player |
| AICreateAreaTarget | 1 | 1004 | 203 | • 1 : PlayerID ← Player<br>• 2 : Position ← Vector<br>• 3 : Radius ← Float<br>• 4 : AllowScoring (opt.) ← Bool<br>• 5 : DestroyOnNoRefs (opt.) ← Bool<br>→ 6 : MissionTargetID (opt.) ← Integer |
| AICreateTargetWrapper | 1 | 1008 | 210 | • 1 : MissionID ← Integer<br>• 2 : TargetID ← Integer<br>→ 3 : WrapperID ← Integer |
| AIDeleteCTFMission | 1 | 1085 | 2 | • 1 : Player ← Player |
| AIFactoidSubmit | 1 | 993 | 87 | • 1 : FromPlayer ← Player<br>• 2 : EventName ← String<br>• 3 : Priority (opt.) ← Integer<br>• 4 : Deadline ← Time<br>• 5 : Destination (opt.) ← Vector<br>• 6 : Source (opt.) ← Vector<br>• 7 : ShowArrow (opt.) ← Bool<br>• 8 : ToPlayerList ← PlayerList |
| AIGetAlertData | 2 | 761 | 2 | • 1 : AlertID ← Integer<br>→ 2 : Location (opt.) ← Vector<br>→ 3 : FlaringPlayerID (opt.) ← Player<br>→ 4 : CreatedTime (opt.) ← Time<br>→ 5 : ExpiresTime (opt.) ← Time<br>→ 6 : WasUnitClicked (opt.) ← Bool<br>→ 7 : ClickedUnit (opt.) ← Unit |
| AIGetAttackAlerts | 1 | 759 | 1 | • 1 : PlayerID ← Player<br>→ 2 : AlertIDs (opt.) ← IntegerList<br>→ 3 : AlertCount (opt.) ← Integer |
| AIGetFlareAlerts | 1 | 758 | 1 | • 1 : PlayerID ← Player<br>→ 2 : AlertIDs (opt.) ← IntegerList<br>→ 3 : AlertCount (opt.) ← Integer |
| AIGetLastAttackAlert | 1 | 764 | 1 | • 1 : PlayerID ← Player<br>→ 2 : AlertID ← Integer |
| AIGetLastFlareAlert | 1 | 760 | 1 | • 1 : PlayerID ← Player<br>→ 2 : AlertID ← Integer |
| AIGetMemory | 1 | 957 | 1 | → 1 : DidPlayerWinLastGame (opt.) ← Bool<br>• 2 : Player ← Player<br>→ 3 : AvgAIResourcesPerGame (opt.) ← Cost<br>→ 4 : NumGamesPlayedVsAI (opt.) ← Integer<br>→ 5 : NumGamesAIWonVSPlayer (opt.) ← Integer<br>→ 6 : TimePlayerFirstAttackedAI (opt.) ← Time<br>→ 7 : TimeAIFirstAttackedPlayer (opt.) ← Time<br>→ 8 : PreviousStratsUsedVsPlayer (opt.) ← IntegerList |
| AIGetMissions | 1 | 605 | 165 | • 1 : PlayerID ← Player<br>• 2 : MissionType (opt.) ← MissionType<br>→ 3 : MissionIDs (opt.) ← IntegerList<br>→ 4 : MissionCount (opt.) ← Integer |
| AIGetMissionTargets | 3 | 551 | 3 | • 1 : Player ← Player<br>→ 2 : MissionTargetIDs ← IntegerList<br>• 3 : MissionTargetType (opt.) ← MissionTargetType<br>• 4 : MissionType (opt.) ← MissionType<br>• 5 : IgnoreNonScoringTargets (opt.) ← Bool |
| AIGetMissionTargets | 4 | 551 | 8 | • 1 : Player ← Player<br>→ 2 : MissionTargetIDs ← IntegerList<br>• 3 : MissionTargetType (opt.) ← MissionTargetType<br>• 4 : MissionType (opt.) ← MissionType<br>• 5 : IgnoreNonScoringTargets (opt.) ← Bool<br>• 6 : IgnoreGaiaBases (opt.) ← Bool |
| AIGetTerminalMissions | 1 | 880 | 1 | • 1 : PlayerID ← Player<br>→ 2 : MissionIDs (opt.) ← IntegerList<br>→ 3 : MissionCount (opt.) ← Integer |
| AIMissionAddSquads | 1 | 555 | 365 | • 1 : AIMissionID ← Integer<br>• 2 : AddSquad (opt.) ← Squad<br>• 3 : AddSquadList (opt.) ← SquadList |
| AIMissionCancel | 1 | 550 | 623 | • 1 : MissionID ← Integer |
| AIMissionCreate | 1 | 1005 | 208 | • 1 : PlayerID ← Player<br>→ 2 : MissionID ← Integer<br>→ 3 : TopicID (opt.) ← Integer |
| AIMissionGetLaunchScores | 1 | 610 | 2 | • 1 : MissionID ← Integer<br>→ 2 : ScoreTotal (opt.) ← Float<br>→ 3 : ScoreInstance (opt.) ← Float<br>→ 4 : ScoreClass (opt.) ← Float<br>→ 5 : ScoreAfford (opt.) ← Float<br>→ 6 : ScorePermission (opt.) ← Float |
| AIMissionGetTarget | 1 | 619 | 65 | • 1 : MissionID ← Integer<br>→ 2 : TargetID ← Integer |
| AIMissionGetValidSquads | 2 | 557 | 653 | • 1 : AIMissionID ← Integer<br>→ 2 : ValidSquads (opt.) ← SquadList<br>→ 3 : ValidSquadCount (opt.) ← Integer |
| AIMissionRemoveSquads | 1 | 556 | 947 | • 1 : AIMissionID ← Integer<br>• 2 : RemoveSquad (opt.) ← Squad<br>• 3 : RemoveSquadList (opt.) ← SquadList |
| AIMissionSetFlags | 1 | 1051 | 1 | • 1 : MissionID ← Integer<br>• 2 : EnableOdstDrop (opt.) ← Bool |
| AIMissionSetMoveAttack | 1 | 982 | 207 | • 1 : Player ← Player<br>• 2 : Mission ← Integer<br>• 3 : MoveAttack ← Bool |
| AIMissionSetTargetInfo | 1 | 1086 | 1 | • 1 : MissionID ← Integer<br>• 2 : Target ← Integer |
| AIMissionTargetGetLocation | 1 | 757 | 63 | • 1 : TargetID ← Integer<br>→ 2 : Location (opt.) ← Vector<br>→ 3 : Radius (opt.) ← Float |
| AIMissionTargetGetScores | 1 | 561 | 5 | • 1 : MissionTargetID ← Integer<br>→ 2 : ScoreTotal (opt.) ← Float<br>→ 3 : ScoreInstance (opt.) ← Float<br>→ 4 : ScoreClass (opt.) ← Float<br>→ 5 : ScoreAfford (opt.) ← Float<br>→ 6 : ScorePermission (opt.) ← Float |
| AIQueryMissionTargets | 1 | 897 | 1 | • 1 : Player ← Player<br>• 2 : Location (opt.) ← Vector<br>• 3 : Radius (opt.) ← Float<br>• 4 : MissionTargetType (opt.) ← MissionTargetType<br>→ 5 : Passed (opt.) ← IntegerList<br>→ 6 : Failed (opt.) ← IntegerList |
| AIRegisterHook | 1 | 855 | 3 | • 1 : Entity (opt.) ← Entity<br>• 2 : Squad (opt.) ← Squad<br>• 3 : Hook Type (opt.) ← String<br>• 4 : Subtype (opt.) ← String |
| AIRemoveFromMissions | 1 | 612 | 13 | • 1 : SquadList ← SquadList |
| AISAGetComponent | 1 | 672 | 1114 | • 1 : AISquadAnalysis ← AISquadAnalysis<br>• 2 : AISquadAnalysisComponent ← AISquadAnalysisComponent<br>→ 3 : Component ← Float |
| AIScoreMissionTargets | 1 | 544 | 11 | • 1 : Player ← Player<br>• 2 : MissionTargetIDs ← IntegerList |
| AISetAssetMultipliers | 1 | 878 | 6 | • 1 : MissionID (opt.) ← Integer<br>• 2 : ObjectType1 (opt.) ← ObjectType<br>• 3 : cValue1 (opt.) ← Float<br>• 4 : ObjectType2 (opt.) ← ObjectType<br>• 5 : cValue2 (opt.) ← Float<br>• 6 : ObjectType3 (opt.) ← ObjectType<br>• 7 : cValue3 (opt.) ← Float<br>• 9 : Player ← Player<br>• 10 : Clear (opt.) ← Bool |
| AISetBiases | 2 | 770 | 5 | • 1 : Offense (opt.) ← Float<br>• 2 : Nodes (opt.) ← Float<br>• 3 : MainBases (opt.) ← Float<br>• 4 : HatedEnemy (opt.) ← Player<br>• 5 : OKToAttack (opt.) ← Bool<br>• 6 : OKToDefend (opt.) ← Bool<br>• 7 : ResetToDefaults (opt.) ← Bool<br>• 8 : Player ← Player |
| AISetFocus | 2 | 711 | 8 | • 1 : Player ← Player<br>• 2 : Position (opt.) ← Vector<br>• 3 : Unit (opt.) ← Unit<br>• 4 : Squad (opt.) ← Squad |
| AISetPlayerAssetModifier | 1 | 1035 | 10 | • 1 : ModifyPlayer (opt.) ← Player<br>• 2 : ModifyPlayerList (opt.) ← PlayerList<br>• 3 : Modifier ← Float<br>• 4 : Player ← Player |
| AISetPlayerBuildSpeedModifiers | 1 | 1066 | 1 | • 1 : PlayerID ← Player<br>• 2 : BuildSpeedMultiplier ← Float |
| AISetPlayerDamageModifiers | 1 | 1038 | 1 | • 1 : Player ← Player<br>• 2 : DamageMultiplier ← Float<br>• 3 : DamageTakenMultiplier ← Float |
| AISetPlayerMultipliers | 1 | 1050 | 1 | • 1 : Player ← Player<br>• 2 : MissionID (opt.) ← Integer<br>• 3 : Clear (opt.) ← Bool<br>• 4 : PlayerID1 (opt.) ← Player<br>• 5 : cValue1 (opt.) ← Float<br>• 6 : PlayerID2 (opt.) ← Player<br>• 7 : cValue2 (opt.) ← Float<br>• 8 : PlayerID3 (opt.) ← Player<br>• 9 : cValue3 (opt.) ← Float |
| AISetScoringParms | 1 | 564 | 11 | • 1 : Player ← Player<br>• 2 : Location (opt.) ← Vector<br>• 3 : SquadList (opt.) ← SquadList |
| AISortMissionTargets | 1 | 545 | 11 | • 1 : Player ← Player<br>• 2 : SortTargetIDs ← IntegerList |
| AITopicCreate | 1 | 589 | 6 | • 1 : Player ← Player<br>• 2 : TopicName ← String<br>• 3 : TopicBool ← Bool<br>• 4 : MinTickets ← Integer<br>• 5 : MaxTickets ← Integer<br>• 6 : TicketInterval ← Time<br>• 7 : CommitmentTime ← Time<br>• 8 : ServiceInterval ← Time<br>→ 9 : AITopicID ← Integer |
| AITopicLotto | 1 | 625 | 12 | • 1 : PlayerID ← Player |
| AITopicModifyTickets | 1 | 591 | 7 | • 1 : AITopicID ← Integer<br>• 2 : MinTickets (opt.) ← Integer<br>• 3 : MaxTickets (opt.) ← Integer<br>• 4 : TicketInterval (opt.) ← Time |
| AITopicPriorityRequest | 1 | 783 | 3 | • 1 : AITopicID ← Integer |
| AIWrapperModifyFlags | 1 | 1012 | 210 | • 1 : WrapperID ← Integer<br>• 2 : FlagAllowRetreat (opt.) ← Bool<br>• 3 : FlagAllowSkip (opt.) ← Bool<br>• 4 : FlagRequireSecure (opt.) ← Bool<br>• 5 : FlagGatherCrates (opt.) ← Bool |
| AIWrapperModifyParms | 1 | 1013 | 210 | • 1 : WrapperID ← Integer<br>• 2 : TargetID (opt.) ← Integer<br>• 3 : MinRetreatRatio (opt.) ← Float<br>• 4 : MinRalliedPercent (opt.) ← Float<br>• 5 : MinSecureTime (opt.) ← Time |
| AIWrapperModifyRadius | 1 | 1011 | 210 | • 1 : WrapperID ← Integer<br>• 2 : LeashDist (opt.) ← Float<br>• 3 : SecureDist (opt.) ← Float<br>• 4 : RallyDist (opt.) ← Float<br>• 5 : SearchWorkDist (opt.) ← Float<br>• 6 : HotZoneDist (opt.) ← Float |
| AsFloat | 3 | 358 | 75 | • 1 : Int (opt.) ← Integer<br>→ 4 : Float ← Float |
| AsInt | 1 | 498 | 21 | • 1 : Float (opt.) ← Float<br>• 2 : Hitpoints (opt.) ← Float<br>• 3 : Distance (opt.) ← Float<br>→ 4 : Int ← Integer |
| AsString | 2 | 181 | 6 | • 1 : Int (opt.) ← Integer<br>• 2 : Float (opt.) ← Float<br>• 3 : Percent (opt.) ← Float<br>→ 4 : String ← String<br>• 5 : Time (opt.) ← Time<br>• 6 : Hour (opt.) ← Bool<br>• 7 : Minute (opt.) ← Bool<br>• 8 : Second (opt.) ← Bool<br>• 9 : Decimal (opt.) ← Bool |
| AsTime | 1 | 716 | 14 | • 1 : Integer (opt.) ← Integer<br>• 2 : Float (opt.) ← Float<br>→ 3 : Time ← Time |
| AttachmentAddObject | 1 | 363 | 7 | • 1 : ReceivingUnit (opt.) ← Unit<br>• 2 : AddObject (opt.) ← Object<br>• 3 : AddObjectList (opt.) ← ObjectList<br>• 4 : ReceivingSquad (opt.) ← Squad |
| AttachmentAddType | 5 | 74 | 54 | • 2 : AddProtoObject ← ProtoObject<br>• 3 : ReceivingUnitList (opt.) ← UnitList<br>• 4 : ReceivingSquadList (opt.) ← SquadList<br>• 5 : ReceivingUnit (opt.) ← Unit<br>• 6 : ReceivingSquad (opt.) ← Squad |
| AttachmentRemoveAll | 3 | 75 | 1 | • 2 : UnitList (opt.) ← UnitList<br>• 3 : SquadList (opt.) ← SquadList<br>• 4 : Unit (opt.) ← Unit<br>• 5 : Squad (opt.) ← Squad |
| AttachmentRemoveType | 3 | 83 | 20 | • 2 : AttachmentType ← ProtoObject<br>• 3 : UnitList (opt.) ← UnitList<br>• 4 : SquadList (opt.) ← SquadList<br>• 5 : Unit (opt.) ← Unit<br>• 6 : Squad (opt.) ← Squad |
| BidAddToMissions | 1 | 960 | 2 | • 1 : Bid (opt.) ← Integer<br>• 2 : BidList (opt.) ← IntegerList<br>• 3 : Mission (opt.) ← Integer<br>• 4 : MissionList (opt.) ← IntegerList |
| BidCreateBuilding | 3 | 370 | 7 | • 1 : Player ← Player<br>→ 2 : BidID ← Integer<br>• 3 : ProtoObjectID ← ProtoObject<br>• 4 : Priority ← Float<br>• 5 : Builder (opt.) ← Unit<br>• 6 : TargetLoc (opt.) ← Vector |
| BidCreatePower | 1 | 958 | 8 | • 1 : PlayerID ← Player<br>• 2 : ProtoPowerID ← Power<br>• 3 : Priority ← Float<br>→ 4 : BidID ← Integer |
| BidCreateSquad | 3 | 372 | 2 | • 1 : Player ← Player<br>• 2 : ProtoSquadID ← ProtoSquad<br>• 3 : Priority ← Float<br>→ 4 : BidID ← Integer<br>• 5 : Builder (opt.) ← Unit<br>• 6 : TargetLocation (opt.) ← Vector |
| BidCreateTech | 3 | 371 | 4 | • 1 : Player ← Player<br>• 2 : Tech ← Tech<br>→ 3 : BidID ← Integer<br>• 4 : Priority ← Float<br>• 5 : Builder (opt.) ← Unit<br>• 6 : TargetLoc (opt.) ← Vector |
| BidDelete | 2 | 373 | 13 | • 1 : BidID ← Integer |
| BidGetData | 2 | 587 | 3 | • 1 : BidID ← Integer<br>→ 2 : BuildingToConstruct (opt.) ← ProtoObject<br>→ 3 : SquadToTrain (opt.) ← ProtoSquad<br>→ 4 : TechToResearch (opt.) ← Tech<br>→ 5 : Priority (opt.) ← Float<br>→ 6 : Score (opt.) ← Float<br>→ 7 : ProtoPower (opt.) ← Power |
| BidPurchase | 4 | 391 | 3 | • 2 : BidID ← Integer<br>→ 5 : Success (opt.) ← Bool<br>→ 6 : ResultLocation (opt.) ← Vector |
| BidQuery | 2 | 778 | 28 | → 1 : BidList (opt.) ← IntegerList<br>→ 2 : BidCount (opt.) ← Integer<br>• 3 : Player ← Player<br>• 4 : BidState (opt.) ← BidState<br>• 5 : BidType (opt.) ← BidType<br>• 6 : FilterBidList (opt.) ← IntegerList<br>• 7 : ProtoSquad (opt.) ← ProtoSquad<br>• 8 : ProtoObject (opt.) ← ProtoObject<br>• 9 : Tech (opt.) ← Tech<br>• 10 : MinTime (opt.) ← Time<br>• 11 : MaxTime (opt.) ← Time<br>• 12 : ObjectType (opt.) ← ObjectType<br>• 13 : ProtoPowerID (opt.) ← Power |
| BidSetBlockedBuilders | 1 | 766 | 2 | • 1 : PlayerID ← Player<br>• 2 : BlockedBuilders (opt.) ← UnitList<br>• 3 : ClearAll (opt.) ← Bool |
| BidSetQueueLimits | 1 | 871 | 11 | • 1 : PlayerID ← Player<br>• 2 : SquadGlobalQueueLimt ← Time<br>• 3 : SquadTrainQueueLimit ← Time |
| BuildingCommand | 4 | 559 | 434 | • 1 : Unit ← Unit<br>• 2 : ProtoSquad (opt.) ← ProtoSquad<br>• 3 : Count (opt.) ← Integer<br>• 4 : NoCost (opt.) ← Bool<br>→ 5 : BuildingCommandState (opt.) ← BuildingCommandState<br>• 6 : Tech (opt.) ← Tech<br>• 7 : ProtoBuilding (opt.) ← ProtoObject<br>• 8 : Player (opt.) ← Player |
| CalculatePercentTime | 2 | 186 | 2 | • 1 : TestTime ← Time<br>• 2 : ControlTime ← Time<br>→ 3 : ResultPercentage ← Float<br>• 4 : StartTime (opt.) ← Time |
| CameraShake | 2 | 632 | 58 | • 1 : Duration ← Time<br>• 2 : Intensity ← Float<br>• 3 : TrailOffDuration (opt.) ← Time<br>• 4 : ConservationFactor (opt.) ← Float<br>• 5 : Player (opt.) ← Player<br>• 6 : PlayerList (opt.) ← PlayerList |
| ChangeControlledPlayer | 1 | 1027 | 2 | • 1 : FromPlayer ← Player<br>• 2 : ToPlayer ← Player |
| ChangeOwner | 2 | 137 | 5 | • 3 : NewOwner ← Player<br>• 4 : ChangeUnit (opt.) ← Unit<br>• 5 : ChangeUnitList (opt.) ← UnitList<br>• 6 : ChangeSquad (opt.) ← Squad<br>• 7 : ChangeSquadList (opt.) ← SquadList |
| ChangeOwner | 3 | 137 | 267 | • 3 : NewOwner ← Player<br>• 6 : ChangeSquad (opt.) ← Squad<br>• 7 : ChangeSquadList (opt.) ← SquadList |
| ChangeSquadMode | 1 | 388 | 6 | • 1 : Squad (opt.) ← Squad<br>• 2 : SquadList (opt.) ← SquadList<br>• 3 : SquadMode ← SquadMode |
| ChangeSquadMode | 2 | 388 | 83 | • 1 : Squad (opt.) ← Squad<br>• 2 : SquadList (opt.) ← SquadList<br>• 3 : SquadMode ← SquadMode<br>• 4 : SetDirectly (opt.) ← Bool |
| ChatForceSubtitles | 1 | 1049 | 4 | • 1 : Enable ← Bool |
| ClearBlackMap | 1 | 863 | 3 |  |
| ClearBuildingCommandState | 1 | 940 | 7 | → 1 : BuildingCommandState ← BuildingCommandState |
| ClearCorpseUnits | 1 | 845 | 28 | • 1 : CorpseUnits ← UnitList<br>• 2 : LeaveEffect (opt.) ← Bool |
| ClearCTFFlagOrCarrier | 1 | 1082 | 1 |  |
| CombatDamage | 2 | 336 | 13 | • 1 : Squad (opt.) ← Squad<br>• 2 : SquadList (opt.) ← SquadList<br>• 3 : Unit (opt.) ← Unit<br>• 4 : UnitList (opt.) ← UnitList<br>• 5 : Damage ← Float<br>• 6 : SpreadAmongUnits (opt.) ← Bool<br>• 7 : OverrideRevive (opt.) ← Bool |
| ConceptGetParameters | 1 | 849 | 10 | • 1 : Player ← Player<br>• 2 : Concept ← Concept<br>• 3 : Page ← Integer<br>→ 4 : Vector (opt.) ← Vector<br>→ 5 : IsVectorSet (opt.) ← Bool<br>→ 6 : SquadList (opt.) ← SquadList<br>→ 7 : IsSquadListSet (opt.) ← Bool<br>→ 8 : UnitList (opt.) ← UnitList<br>→ 9 : IsUnitListSet (opt.) ← Bool<br>→ 10 : EntityFilterSet (opt.) ← EntityFilterSet<br>→ 11 : IsEntityFilterSet (opt.) ← Bool<br>→ 12 : Float (opt.) ← Float<br>→ 13 : IsFloatSet (opt.) ← Bool<br>→ 14 : ObjectType (opt.) ← ObjectType<br>→ 15 : IsObjectTypeSet (opt.) ← Bool<br>→ 16 : LocStringID (opt.) ← LocStringID<br>→ 17 : IsLocStringIDSet (opt.) ← Bool |
| ConceptPermission | 1 | 924 | 42 | • 1 : Player ← Player<br>• 2 : EnableList (opt.) ← ConceptList<br>• 3 : EnableAll (opt.) ← Bool |
| ConceptResetCooldown | 1 | 971 | 2 | • 1 : Player ← Player<br>• 2 : Concept ← Concept<br>• 3 : ResetIncrementedTime ← Bool |
| ConceptSetParameters | 1 | 934 | 17 | • 1 : Player ← Player<br>• 2 : Concept ← Concept<br>• 3 : Page ← Integer<br>• 4 : Vector (opt.) ← Vector<br>• 5 : SquadList (opt.) ← SquadList<br>• 6 : UnitList (opt.) ← UnitList<br>• 7 : EntityFilterSet (opt.) ← EntityFilterSet<br>• 9 : Float (opt.) ← Float<br>• 10 : ObjectType (opt.) ← ObjectType<br>• 11 : LocStringID (opt.) ← LocStringID |
| ConceptSetPrecondition | 1 | 926 | 28 | • 1 : Player ← Player<br>• 2 : Concept ← Concept<br>• 3 : Precondition ← Integer |
| ConceptSetState | 1 | 925 | 39 | • 1 : Player ← Player<br>• 2 : Concept ← Concept<br>• 3 : State ← Integer |
| ConceptStartSub | 1 | 927 | 9 | • 1 : Player ← Player<br>• 2 : Concept ← Concept<br>• 3 : ParentConcept (opt.) ← Concept<br>• 4 : Time (opt.) ← Time |
| ConnectHitpointWidget | 1 | 638 | 4 | • 1 : Squad (opt.) ← Squad<br>• 2 : Connect ← Bool |
| ConvertKBSquadsToSquads | 1 | 697 | 4 | • 1 : KBSquadList ← KBSquadList<br>→ 2 : SquadList ← SquadList |
| CopyAISquadAnalysis | 1 | 921 | 88 | • 1 : AISquadAnalysisSource ← AISquadAnalysis<br>→ 2 : AISquadAnalysisCopy ← AISquadAnalysis |
| CopyBool | 1 | 102 | 4368 | • 1 : BoolSource ← Bool<br>→ 2 : BoolCopy ← Bool |
| CopyChatSpeaker | 1 | 755 | 3 | • 1 : ChatSpeakerSource ← ChatSpeaker<br>→ 2 : ChatSpeakerCopy ← ChatSpeaker |
| CopyColor | 1 | 168 | 59 | • 1 : ColorSource ← Color<br>→ 2 : ColorCopy ← Color |
| CopyCount | 1 | 98 | 266 | • 1 : CountSource ← Integer<br>→ 2 : CountCopy ← Integer |
| CopyDesignLine | 1 | 872 | 43 | • 1 : SrcLine ← DesignLine<br>→ 2 : DestLine ← DesignLine |
| CopyDesignLineList | 1 | 867 | 84 | • 1 : SrcList ← DesignLineList<br>→ 2 : DestList ← DesignLineList |
| CopyDirection | 1 | 501 | 6 | • 1 : DirectionSource ← Vector<br>→ 2 : DirectionCopy ← Vector |
| CopyDistance | 1 | 95 | 39 | • 1 : DistanceSource ← Float<br>→ 2 : DistanceCopy ← Float |
| CopyEntity | 1 | 92 | 1 | • 1 : EntitySource ← Entity<br>→ 2 : EntityCopy ← Entity |
| CopyFloat | 1 | 103 | 1397 | • 1 : FloatSource ← Float<br>→ 2 : FloatCopy ← Float |
| CopyFloatList | 1 | 886 | 42 | • 1 : SrcList ← FloatList<br>→ 2 : DestList ← FloatList |
| CopyInt | 1 | 98 | 1723 | • 1 : CountSource ← Integer<br>→ 2 : CountCopy ← Integer |
| CopyIntegerList | 1 | 562 | 367 | • 1 : SrcList ← IntegerList<br>→ 2 : DestList ← IntegerList |
| CopyKBBase | 1 | 455 | 1 | • 1 : KBBaseSource ← KBBase<br>→ 2 : KBBaseDest ← KBBase |
| CopyLocation | 1 | 99 | 436 | • 1 : LocationSource ← Vector<br>→ 2 : LocationCopy ← Vector |
| CopyLocationList | 1 | 609 | 156 | • 1 : LocationListSource ← VectorList<br>→ 2 : LocationListCopy ← VectorList |
| CopyLocStringID | 1 | 818 | 250 | • 1 : LocStringIDSource ← LocStringID<br>→ 2 : LocStringIDCopy ← LocStringID |
| CopyObject | 1 | 595 | 6 | • 1 : ObjectSource ← Object<br>→ 2 : ObjectCopy ← Object |
| CopyObjective | 1 | 360 | 12 | • 1 : ObjectiveSource ← Objective<br>→ 2 : ObjectiveCopy ← Objective |
| CopyObjectList | 1 | 671 | 56 | • 1 : ObjectListSource ← ObjectList<br>→ 2 : ObjectListCopy ← ObjectList |
| CopyObjectType | 1 | 89 | 50 | • 1 : ObjectTypeSource ← ObjectType<br>→ 2 : ObjectTypeCopy ← ObjectType |
| CopyObjectTypeList | 1 | 483 | 27 | • 1 : SourceList ← ObjectTypeList<br>→ 2 : DestList ← ObjectTypeList |
| CopyPercent | 1 | 100 | 67 | • 1 : PercentSource ← Float<br>→ 2 : PercentCopy ← Float |
| CopyPlayer | 1 | 97 | 191 | • 1 : PlayerSource ← Player<br>→ 2 : PlayerCopy ← Player |
| CopyProtoObject | 1 | 88 | 141 | • 1 : ProtoObjectSource ← ProtoObject<br>→ 2 : ProtoObjectCopy ← ProtoObject |
| CopyProtoObjectList | 1 | 481 | 25 | • 1 : SourceList ← ProtoObjectList<br>→ 2 : DestList ← ProtoObjectList |
| CopyProtoSquad | 1 | 90 | 141 | • 1 : ProtoSquadSource ← ProtoSquad<br>→ 2 : ProtoSquadCopy ← ProtoSquad |
| CopyProtoSquadList | 1 | 482 | 451 | • 1 : SourceList ← ProtoSquadList<br>→ 2 : DestList ← ProtoSquadList |
| CopySound | 1 | 91 | 34 | • 1 : SoundSource ← Sound<br>→ 2 : SoundCopy ← Sound |
| CopySquad | 1 | 144 | 221 | • 1 : SquadSource ← Squad<br>→ 2 : SquadCopy ← Squad |
| CopySquadList | 1 | 145 | 625 | • 1 : SquadListSource ← SquadList<br>→ 2 : SquadListCopy ← SquadList |
| CopyString | 1 | 169 | 137 | • 1 : StringSource ← String<br>→ 2 : StringCopy ← String |
| CopyTech | 1 | 85 | 47 | • 1 : TechSource ← Tech<br>→ 2 : TechCopy ← Tech |
| CopyTechList | 1 | 484 | 8 | • 1 : SourceList ← TechList<br>→ 2 : DestList ← TechList |
| CopyTime | 1 | 96 | 957 | • 1 : TimeSource ← Time<br>→ 2 : TimeCopy ← Time |
| CopyUnit | 1 | 142 | 119 | • 1 : UnitSource ← Unit<br>→ 2 : UnitCopy ← Unit |
| CopyUnitList | 1 | 143 | 59 | • 1 : UnitListSource ← UnitList<br>→ 2 : UnitListCopy ← UnitList |
| CostToFloat | 1 | 678 | 118 | • 1 : Cost ← Cost<br>• 2 : SupplyCoefficient (opt.) ← Float<br>• 3 : PowerCoefficient (opt.) ← Float<br>• 4 : ChargesCoefficient (opt.) ← Float<br>→ 5 : Result ← Float |
| CountIncrement | 1 | 52 | 266 | • 1 : Count ← Integer<br>→ 2 : Count ← Integer |
| CreateIconObject | 3 | 520 | 95 | • 2 : Player ← Player<br>• 3 : Location ← Vector<br>• 4 : IconColor (opt.) ← Color<br>• 5 : ClearExisting (opt.) ← Bool<br>→ 6 : IconObject (opt.) ← Object<br>→ 7 : AddToObjectList (opt.) ← ObjectList<br>• 9 : IconType ← IconType<br>• 10 : VisibleToAll (opt.) ← Bool |
| CreateObject | 4 | 35 | 1 | • 1 : ProtoObject ← ProtoObject<br>• 2 : Location ← Vector<br>• 3 : Player ← Player<br>→ 4 : Object (opt.) ← Object<br>→ 8 : AddToObjectList (opt.) ← ObjectList<br>→ 9 : ClearExisting (opt.) ← Bool |
| CreateObject | 6 | 35 | 448 | • 1 : ProtoObject ← ProtoObject<br>• 2 : Location ← Vector<br>• 3 : Player ← Player<br>→ 4 : Object (opt.) ← Object<br>→ 8 : AddToObjectList (opt.) ← ObjectList<br>→ 9 : ClearExisting (opt.) ← Bool<br>• 10 : Facing (opt.) ← Vector<br>• 11 : NoPhysics (opt.) ← Bool |
| CreateObstructionUnit | 1 | 833 | 83 | • 1 : Position ← Vector<br>• 2 : Direction ← Vector<br>• 3 : HalfLengthX ← Float<br>• 4 : HalfLengthY ← Float<br>• 5 : HalfLengthZ ← Float<br>• 6 : ClearExisting (opt.) ← Bool<br>→ 7 : Unit (opt.) ← Unit<br>→ 8 : AddToUnitList (opt.) ← UnitList |
| CreateSquad | 7 | 36 | 667 | • 1 : ProtoSquad ← ProtoSquad<br>• 2 : CreateLocation ← Vector<br>• 3 : SquadOwner ← Player<br>→ 4 : CreatedSquad (opt.) ← Squad<br>→ 5 : AddToSquadList (opt.) ← SquadList<br>→ 6 : SquadListClearExisting (opt.) ← Bool<br>• 8 : FlyInStart (opt.) ← Vector<br>• 9 : FlyInEnd (opt.) ← Vector<br>• 10 : RallyPoint (opt.) ← Vector<br>• 11 : AttackMoveRallyPoint (opt.) ← Bool<br>• 12 : Facing (opt.) ← Vector |
| CreateSquads | 1 | 875 | 376 | • 1 : FlyInSquads ← ProtoSquadList<br>• 2 : Player ← Player<br>• 3 : CreatePosition ← Vector<br>• 4 : Facing (opt.) ← Vector<br>• 5 : FlyInStart (opt.) ← Vector<br>• 6 : FlyInEnd (opt.) ← Vector<br>• 7 : RallyPoint (opt.) ← Vector<br>• 8 : AttackMoveRallyPoint (opt.) ← Bool<br>→ 9 : CreatedSquads (opt.) ← SquadList<br>→ 10 : AddToList (opt.) ← SquadList<br>→ 11 : ClearExisting (opt.) ← Bool |
| CreateSquads | 2 | 875 | 1 | • 1 : FlyInSquads ← ProtoSquadList<br>• 2 : Player ← Player<br>• 3 : CreatePosition ← Vector<br>• 4 : Facing (opt.) ← Vector<br>• 5 : FlyInStart (opt.) ← Vector<br>• 6 : FlyInEnd (opt.) ← Vector<br>• 7 : RallyPoint (opt.) ← Vector<br>• 8 : AttackMoveRallyPoint (opt.) ← Bool<br>→ 9 : CreatedSquads (opt.) ← SquadList<br>→ 10 : AddToList (opt.) ← SquadList<br>→ 11 : ClearExisting (opt.) ← Bool<br>• 12 : FindUnobstructedPos (opt.) ← Bool |
| CreateUnit | 1 | 154 | 11 | • 1 : ProtoObject ← ProtoObject<br>• 2 : UnitOwner ← Player<br>• 3 : CreateLocation ← Vector<br>• 4 : StartBuilt ← Bool<br>→ 5 : CreatedUnit (opt.) ← Unit<br>→ 6 : AddToUnitList (opt.) ← UnitList<br>→ 7 : CreatedSquad (opt.) ← Squad<br>→ 8 : AddToSquadList (opt.) ← SquadList<br>→ 9 : ClearExisting (opt.) ← Bool |
| CreateUnit | 2 | 154 | 326 | • 1 : ProtoObject ← ProtoObject<br>• 2 : UnitOwner ← Player<br>• 3 : CreateLocation ← Vector<br>• 4 : StartBuilt ← Bool<br>→ 5 : CreatedUnit (opt.) ← Unit<br>→ 6 : AddToUnitList (opt.) ← UnitList<br>→ 7 : CreatedSquad (opt.) ← Squad<br>→ 8 : AddToSquadList (opt.) ← SquadList<br>→ 9 : ClearExisting (opt.) ← Bool<br>• 10 : Facing (opt.) ← Vector |
| CustomCommandAdd | 2 | 633 | 72 | • 1 : Unit ← Unit<br>• 2 : IconPosition ← Integer<br>• 3 : IconName (opt.) ← String<br>• 4 : Cost (opt.) ← Cost<br>• 5 : Timer (opt.) ← Float<br>• 6 : Limit (opt.) ← Integer<br>• 8 : NameStringID (opt.) ← Integer<br>• 9 : InfoStringID (opt.) ← Integer<br>• 10 : HelpStringID (opt.) ← Integer<br>• 11 : Queue (opt.) ← Bool<br>• 12 : AllowMultiple (opt.) ← Bool<br>• 13 : ShowLimit (opt.) ← Bool<br>• 14 : CloseMenu (opt.) ← Bool<br>• 15 : Persistent (opt.) ← Bool<br>• 16 : Unavailable (opt.) ← Bool<br>→ 17 : CommandID ← Integer<br>• 18 : AllowCancel (opt.) ← Bool |
| CustomCommandExecute | 1 | 1033 | 1 | • 1 : Unit ← Unit<br>• 2 : Slot (opt.) ← Integer<br>• 3 : Player ← Player |
| CustomCommandRemove | 1 | 634 | 104 | • 1 : CommandID ← Integer |
| Damage | 1 | 325 | 20 | • 1 : Squad (opt.) ← Squad<br>• 2 : SquadList (opt.) ← SquadList<br>• 3 : Unit (opt.) ← Unit<br>• 4 : UnitList (opt.) ← UnitList<br>• 5 : Hitpoints (opt.) ← Float<br>• 6 : HPPercent (opt.) ← Float<br>• 7 : Shieldpoints (opt.) ← Float<br>• 8 : SPPercent (opt.) ← Float<br>• 9 : SpreadAmongUnits (opt.) ← Bool |
| DebugVar(Bool) | 1 | 217 | 36 | • 1 : Bool ← Bool |
| DebugVar(Cost) | 1 | 212 | 2 | • 1 : Cost ← Cost |
| DebugVar(DesignLine) | 1 | 1020 | 5 | • 1 : DesignLine ← DesignLine |
| DebugVar(Float) | 1 | 218 | 1446 | • 1 : Float ← Float |
| DebugVar(Int) | 1 | 209 | 123 | • 1 : Int ← Integer |
| DebugVar(Location) | 1 | 210 | 44 | • 1 : Location ← Vector |
| DebugVar(ObjectType) | 1 | 201 | 3 | • 1 : ObjectType ← ObjectType |
| DebugVar(Percent) | 1 | 214 | 2 | • 1 : Percent ← Float |
| DebugVar(Player) | 1 | 208 | 51 | • 1 : Player ← Player |
| DebugVar(PlayerList) | 1 | 221 | 10 | • 1 : PlayerList ← PlayerList |
| DebugVar(ProtoSquad) | 1 | 202 | 47 | • 1 : ProtoSquad ← ProtoSquad |
| DebugVar(ProtoSquadList) | 1 | 234 | 8 | • 1 : ProtoSquadList ← ProtoSquadList |
| DebugVar(Squad) | 1 | 227 | 9 | • 1 : Squad ← Squad |
| DebugVar(SquadList) | 1 | 734 | 10 | • 1 : SquadList ← SquadList |
| DebugVar(String) | 1 | 230 | 1988 | • 1 : String ← String |
| DebugVar(Tech) | 1 | 197 | 1 | • 1 : Tech ← Tech |
| DebugVar(Time) | 1 | 207 | 38 | • 1 : Time ← Time |
| DebugVar(Unit) | 1 | 225 | 12 | • 1 : Unit ← Unit |
| DebugVar(UnitList) | 1 | 226 | 7 | • 1 : UnitList ← UnitList |
| DesignLineGetPoints | 1 | 460 | 169 | • 1 : DesignLine ← DesignLine<br>→ 2 : LocationList ← VectorList |
| DesignLineListAdd | 1 | 868 | 88 | • 1 : AddLine (opt.) ← DesignLine<br>• 2 : AddList (opt.) ← DesignLineList<br>• 3 : ClearExisting (opt.) ← Bool<br>→ 4 : DestList ← DesignLineList |
| DesignLineListGetSize | 1 | 870 | 22 | • 1 : DesignLineList ← DesignLineList<br>→ 2 : Size ← Integer |
| DesignLineListRemove | 1 | 869 | 83 | • 1 : RemoveLine (opt.) ← DesignLine<br>• 2 : RemoveList (opt.) ← DesignLineList<br>• 3 : RemoveAll (opt.) ← Bool<br>• 4 : RemoveDupes (opt.) ← Bool<br>→ 5 : ModifyList ← DesignLineList |
| Destroy | 4 | 38 | 639 | • 3 : DestroyUnit (opt.) ← Unit<br>• 4 : DestroyUnitList (opt.) ← UnitList<br>• 5 : DestroySquad (opt.) ← Squad<br>• 6 : DestroySquadList (opt.) ← SquadList<br>• 7 : Object (opt.) ← Object<br>• 8 : ObjectList (opt.) ← ObjectList |
| EnableChats | 1 | 841 | 2 | • 1 : Enable ← Bool |
| EnableFogOfWar | 1 | 385 | 22 | • 1 : Enable ← Bool |
| EnableMusicManager | 1 | 1006 | 36 | • 1 : Enabled ← Bool |
| EnableScreenBlur | 1 | 1037 | 140 | • 1 : Enable ← Bool |
| EnableUserMessage | 1 | 626 | 6 | • 1 : MessageIndex ← MessageIndex<br>• 2 : Enable ← Bool |
| EventClearFilters | 1 | 989 | 6 | • 1 : EventID ← Integer |
| EventFilterCamera | 2 | 838 | 64 | • 1 : EventID ← Integer<br>• 2 : ViewAreaRadius (opt.) ← Float<br>• 3 : Unit (opt.) ← Unit<br>• 4 : Object (opt.) ← Object<br>• 5 : Location (opt.) ← Vector<br>• 6 : Invert (opt.) ← Bool |
| EventFilterEntity | 1 | 839 | 35 | • 1 : EventID ← Integer<br>• 2 : SourceFilter (opt.) ← EntityFilterSet<br>• 3 : TargetFilter (opt.) ← EntityFilterSet |
| EventFilterEntityList | 1 | 840 | 5 | • 1 : EventID ← Integer<br>• 2 : SourceFilter (opt.) ← EntityFilterSet<br>• 3 : SourceMinMatchesRequired (opt.) ← Integer<br>• 4 : SourceAllMustMatch (opt.) ← Bool |
| EventFilterGameState | 1 | 765 | 21 | • 1 : EventID ← Integer<br>• 2 : GameStatePredicate ← GameStatePredicate<br>• 3 : Invert (opt.) ← Bool<br>• 4 : EntityFilter (opt.) ← EntityFilterSet<br>• 5 : EntityMinMatches (opt.) ← Integer<br>• 6 : Tech (opt.) ← Tech<br>• 7 : Cost (opt.) ← Cost<br>• 8 : Player ← Player |
| EventFilterNumeric | 1 | 828 | 7 | • 1 : EventID ← Integer<br>• 2 : Compare (opt.) ← Operator<br>• 3 : Integer (opt.) ← Integer<br>• 4 : Float (opt.) ← Float |
| EventReset | 1 | 837 | 109 | • 1 : EventID ← Integer |
| EventSubscribe | 2 | 811 | 193 | • 1 : EventType ← EventType<br>→ 2 : EventID ← Integer<br>• 3 : Player (opt.) ← Player |
| EventSubscribeUseCount | 1 | 1018 | 20 | • 1 : EventType ← EventType<br>→ 2 : EventID ← Integer<br>• 3 : Player (opt.) ← Player |
| FadeToColor | 1 | 912 | 1 | • 1 : FadeColor ← Color<br>• 2 : FadeDuration ← Time<br>• 3 : FadeIn (opt.) ← Bool |
| FadeTransition | 1 | 922 | 76 | • 1 : FadeDown ← Time<br>• 2 : Hold ← Time<br>• 3 : FadeUp ← Time<br>• 4 : Reverse (opt.) ← Bool<br>• 5 : FadeColor ← Color |
| FilterAddCanChangeOwner | 1 | 1067 | 1 | → 1 : EntityFilterSet ← EntityFilterSet<br>• 2 : invertFilter (opt.) ← Bool |
| FilterAddDiplomacy | 1 | 379 | 102 | → 1 : EntityFilterSet ← EntityFilterSet<br>• 2 : Diplomacy ← Diplomacy<br>• 3 : ComparePlayer (opt.) ← Player<br>• 4 : CompareTeam (opt.) ← Team<br>• 5 : InvertFilter (opt.) ← Bool |
| FilterAddIsAlive | 1 | 342 | 9 | → 1 : EntityFilterSet ← EntityFilterSet<br>• 2 : invertFilter (opt.) ← Bool |
| FilterAddIsIdle | 1 | 355 | 3 | → 1 : EntityFilterSet ← EntityFilterSet<br>• 2 : InvertFilter (opt.) ← Bool |
| FilterAddIsSelected | 1 | 1052 | 1 | → 1 : EntityFilterSet ← EntityFilterSet<br>• 2 : Player ← Player<br>• 3 : Invert ← Bool |
| FilterAddJacking | 1 | 1070 | 28 | → 1 : EntityFilterSet ← EntityFilterSet<br>• 2 : invertFilter ← Bool |
| FilterAddMaxObjectType | 1 | 657 | 1 | → 1 : EntityFilterSet ← EntityFilterSet<br>• 2 : ObjectType ← ObjectType<br>• 3 : MaxCount ← Integer<br>• 4 : ApplyToSquads (opt.) ← Bool<br>• 5 : ApplyToUnits (opt.) ← Bool<br>• 6 : InvertFilter (opt.) ← Bool |
| FilterAddObjectTypes | 1 | 348 | 139 | → 1 : EntityFilterSet ← EntityFilterSet<br>• 2 : ObjectTypeList ← ObjectTypeList<br>• 3 : invertFilter (opt.) ← Bool |
| FilterAddPlayers | 1 | 344 | 95 | → 1 : EntityFilterSet ← EntityFilterSet<br>• 2 : PlayerList ← PlayerList<br>• 3 : invertFilter (opt.) ← Bool |
| FilterAddProtoObjects | 1 | 346 | 77 | → 1 : EntityFilterSet ← EntityFilterSet<br>• 2 : ProtoObjectList ← ProtoObjectList<br>• 3 : invertFilter (opt.) ← Bool |
| FilterAddProtoSquads | 1 | 347 | 102 | → 1 : EntityFilterSet ← EntityFilterSet<br>• 2 : ProtoSquadList ← ProtoSquadList<br>• 3 : invertFilter (opt.) ← Bool |
| FilterAddRefCount | 1 | 351 | 9 | → 1 : EntityFilterSet ← EntityFilterSet<br>• 2 : RefCountType ← RefCountType<br>• 3 : CompareType ← Operator<br>• 4 : CompareCount ← Integer<br>• 5 : invertFilter (opt.) ← Bool |
| FilterAddTeams | 1 | 345 | 12 | → 1 : EntityFilterSet ← EntityFilterSet<br>• 2 : TeamList ← TeamList<br>• 3 : invertFilter (opt.) ← Bool |
| FilterClear | 1 | 341 | 161 | → 1 : EntityFilterSet ← EntityFilterSet |
| FlareMinimapNormal | 2 | 135 | 198 | • 1 : FlaringPlayer ← Player<br>• 2 : FlareLocation ← Vector<br>• 3 : FlareType (opt.) ← FlareType |
| FlareMinimapSpoof | 3 | 132 | 36 | • 1 : FlareLocation ← Vector<br>• 2 : FlaringPlayer ← Player<br>• 3 : RecipientPlayer (opt.) ← Player<br>• 4 : RecipientPlayerList (opt.) ← PlayerList<br>• 7 : FlareType (opt.) ← FlareType |
| FlashEntity | 2 | 1000 | 388 | • 1 : Unit (opt.) ← Unit<br>• 2 : UnitList (opt.) ← UnitList<br>• 3 : Squad (opt.) ← Squad<br>• 4 : SquadList (opt.) ← SquadList<br>• 5 : Object (opt.) ← Object<br>• 6 : ObjectList (opt.) ← ObjectList<br>• 7 : IntervalTime ← Time<br>• 8 : DurationTime ← Time<br>• 9 : HighlightColor ← Color<br>• 10 : Intensity (opt.) ← Float |
| FlashUIElement | 2 | 923 | 64 | • 1 : UIElement ← FlashableUIItem<br>• 2 : On ← Bool<br>• 3 : Player ← Player |
| FloatListAdd | 1 | 887 | 21 | • 1 : AddFloat (opt.) ← Float<br>• 2 : AddList (opt.) ← FloatList<br>• 3 : ClearExisting (opt.) ← Bool<br>→ 4 : DestList ← FloatList |
| FloatListRemove | 1 | 888 | 63 | • 1 : RemoveOne (opt.) ← Float<br>• 2 : RemoveList (opt.) ← FloatList<br>• 3 : RemoveAll (opt.) ← Bool<br>• 4 : RemoveDupes (opt.) ← Bool<br>→ 5 : ModifyList ← FloatList |
| Forbid | 1 | 283 | 46 | • 1 : IsForbidden ← Bool<br>• 2 : AffectedPlayers ← PlayerList<br>• 3 : ProtoTechs (opt.) ← TechList<br>• 4 : ProtoObjects (opt.) ← ProtoObjectList<br>• 5 : ProtoSquads (opt.) ← ProtoSquadList |
| GetChildUnits | 1 | 324 | 46 | • 1 : Squad (opt.) ← Squad<br>• 2 : SquadList (opt.) ← SquadList<br>→ 3 : ChildUnits ← UnitList |
| GetClosestPowerSquad | 3 | 78 | 2 | • 1 : Owner ← Player<br>• 2 : Power ← Power<br>• 3 : PowerLocation ← Vector<br>→ 5 : ClosestPowerSquad ← Squad |
| GetClosestSquad | 1 | 853 | 9 | • 1 : SquadList ← SquadList<br>• 2 : TestLoc ← Vector<br>→ 3 : ClosestSquad ← Squad |
| GetClosestUnit | 1 | 939 | 44 | • 1 : UnitList ← UnitList<br>• 2 : TestLocation ← Vector<br>→ 4 : ClosestUnit ← Unit |
| GetCost | 1 | 679 | 64 | • 1 : Player (opt.) ← Player<br>• 2 : ProtoSquad (opt.) ← ProtoSquad<br>• 3 : Tech (opt.) ← Tech<br>• 4 : ProtoObject (opt.) ← ProtoObject<br>→ 5 : Cost (opt.) ← Cost |
| GetCTFFlag | 1 | 1074 | 2 | → 1 : Squad ← Squad |
| GetCTFFlagCarrier | 1 | 1075 | 2 | → 1 : Squad ← Squad |
| GetDifficulty | 2 | 525 | 1 | • 1 : Player ← Player<br>→ 3 : DifficultyFloat ← Float |
| GetDirection | 2 | 499 | 36 | • 1 : Unit (opt.) ← Unit<br>• 2 : Squad (opt.) ← Squad<br>• 3 : Object (opt.) ← Object<br>→ 4 : Forward (opt.) ← Vector<br>→ 5 : Right (opt.) ← Vector<br>→ 6 : Up (opt.) ← Vector |
| GetDirectionFromLocations | 1 | 500 | 16 | • 1 : Location1 ← Vector<br>• 2 : Location2 ← Vector<br>→ 4 : Direction ← Vector |
| GetDistanceLocationLocation | 1 | 512 | 45 | • 1 : Location1 ← Vector<br>• 2 : Location2 ← Vector<br>→ 3 : Distance ← Float |
| GetDistanceUnitLocation | 2 | 111 | 22 | • 1 : Unit ← Unit<br>• 2 : Location ← Vector<br>→ 3 : Distance ← Float |
| GetDLCGameMode | 1 | 1072 | 2 | → 1 : IsReinforcement (opt.) ← Bool<br>→ 2 : IsKeepAway (opt.) ← Bool<br>→ 3 : IsTugOfWar (opt.) ← Bool |
| GetGameMode | 1 | 1065 | 1 | → 1 : IsSkirmish (opt.) ← Bool<br>→ 2 : IsDeathmatch (opt.) ← Bool |
| GetGameTime | 1 | 265 | 903 | • 1 : DeltaTime (opt.) ← Time<br>→ 2 : ResultTime ← Time |
| GetGarrisonedSquads | 1 | 767 | 14 | • 1 : ContainerUnit ← Unit<br>→ 2 : GarrisonedSquads (opt.) ← SquadList<br>→ 3 : NumGarrisoned (opt.) ← Integer<br>• 4 : OnlyCompletelyGarrisoned (opt.) ← Bool |
| GetGarrisonedUnits | 1 | 523 | 1 | • 1 : ContainerUnit ← Unit<br>→ 2 : GarrisonedUnits (opt.) ← UnitList<br>→ 3 : NumGarrisoned (opt.) ← Integer |
| GetHealth | 3 | 174 | 131 | • 1 : Squad (opt.) ← Squad<br>• 2 : SquadList (opt.) ← SquadList<br>→ 3 : Hitpoints (opt.) ← Float<br>→ 4 : HitpointsPercent (opt.) ← Float<br>→ 5 : Shieldpoints (opt.) ← Float<br>→ 6 : ShieldpointsPercent (opt.) ← Float<br>• 7 : Unit (opt.) ← Unit<br>• 8 : UnitList (opt.) ← UnitList |
| GetIdleDuration | 1 | 243 | 1 | • 1 : Unit (opt.) ← Unit<br>• 2 : Squad (opt.) ← Squad<br>→ 3 : IdleTime ← Time |
| GetKBBaseLocation | 1 | 511 | 2 | • 1 : KBBase ← KBBase<br>→ 2 : Location ← Vector |
| GetLegalBuildings | 1 | 507 | 1 | • 1 : Player ← Player<br>→ 2 : ProtoObjectList ← ProtoObjectList<br>→ 3 : Count (opt.) ← Integer |
| GetLegalSquads | 1 | 505 | 10 | • 1 : Player ← Player<br>→ 2 : ProtoSquadList ← ProtoSquadList<br>→ 3 : Count (opt.) ← Integer |
| GetLegalTechs | 1 | 506 | 8 | • 1 : Player ← Player<br>→ 2 : TechList ← TechList<br>→ 3 : Count (opt.) ← Integer |
| GetLevel | 1 | 822 | 4 | • 1 : Squad (opt.) ← Squad<br>• 2 : SquadList (opt.) ← SquadList<br>→ 4 : LevelOut ← Integer<br>• 5 : Unit (opt.) ← Unit<br>• 6 : UnitList (opt.) ← UnitList |
| GetLocation | 2 | 189 | 322 | • 1 : Unit (opt.) ← Unit<br>• 2 : Squad (opt.) ← Squad<br>→ 3 : OutputLocation ← Vector<br>• 4 : Object (opt.) ← Object |
| GetMeanLocation | 2 | 670 | 40 | • 1 : UnitList (opt.) ← UnitList<br>• 2 : SquadList (opt.) ← SquadList<br>• 3 : ObjectList (opt.) ← ObjectList<br>→ 4 : MeanLocation ← Vector<br>• 5 : LocationList (opt.) ← VectorList |
| GetNPCPlayersByName | 1 | 943 | 7 | • 1 : NPCPlayerName ← String<br>• 2 : NPCPlayerState (opt.) ← PlayerState<br>→ 3 : NPCPlayerList ← PlayerList |
| GetNumTransports | 2 | 772 | 1 | • 2 : Squad (opt.) ← Squad<br>• 3 : SquadList (opt.) ← SquadList<br>→ 4 : NumTransports ← Integer |
| GetObstructionRadius | 3 | 874 | 25 | • 1 : Unit (opt.) ← Unit<br>• 2 : Squad (opt.) ← Squad<br>• 3 : Object (opt.) ← Object<br>→ 4 : MaxRadius (opt.) ← Float<br>• 5 : ProtoObject (opt.) ← ProtoObject<br>→ 6 : RadiusX (opt.) ← Float<br>→ 7 : RadiusY (opt.) ← Float<br>→ 8 : RadiusZ (opt.) ← Float |
| GetOwner | 2 | 193 | 318 | • 1 : Unit (opt.) ← Unit<br>• 2 : Squad (opt.) ← Squad<br>→ 3 : Owner ← Player |
| GetParentSquad | 1 | 519 | 54 | • 1 : Unit ← Unit<br>→ 2 : ParentSquad ← Squad |
| GetPlayerCiv | 1 | 239 | 2 | • 1 : Player ← Player<br>→ 2 : Civ ← Civ |
| GetPlayerEconomy | 1 | 647 | 47 | • 1 : Player ← Player<br>→ 2 : Supplies (opt.) ← Float<br>→ 3 : SupplyRate (opt.) ← Float<br>→ 4 : Power (opt.) ← Float<br>→ 5 : PowerRate (opt.) ← Float<br>→ 6 : LeaderPower (opt.) ← Float<br>→ 7 : LeaderPowerRate (opt.) ← Float<br>→ 8 : LeaderPowerCharges (opt.) ← Float |
| GetPlayerLeader | 1 | 475 | 2 | • 1 : Player ← Player<br>→ 2 : Leader ← Leader |
| GetPlayerPop | 1 | 646 | 142 | • 1 : Player ← Player<br>→ 2 : TotalPop (opt.) ← Float<br>→ 3 : MaxPop (opt.) ← Float<br>→ 4 : FuturePop (opt.) ← Float<br>→ 5 : ExistingPop (opt.) ← Float |
| GetPlayers | 2 | 173 | 15 | → 1 : PlayerList ← PlayerList<br>• 2 : IncludeGaia ← Bool<br>• 4 : PlayerState ← PlayerState |
| GetPlayers2 | 2 | 431 | 37 | → 1 : PlayerList ← PlayerList<br>• 2 : IncludeGaia ← Bool<br>• 3 : IncludeSelf ← Bool<br>• 5 : TestPlayer ← Player<br>• 6 : RelationType ← Diplomacy<br>• 7 : PlayerState ← PlayerState |
| GetPlayerScore | 1 | 648 | 2 | • 1 : Player ← Player<br>→ 2 : Score ← Integer |
| GetPlayerTeam | 1 | 393 | 6 | • 1 : Player ← Player<br>→ 2 : Team ← Team |
| GetPop | 2 | 736 | 62 | • 1 : ProtoObject (opt.) ← ProtoObject<br>• 2 : ProtoSquad (opt.) ← ProtoSquad<br>→ 3 : Pop (opt.) ← Float<br>→ 4 : IsUnitPop (opt.) ← Bool<br>→ 5 : PopID (opt.) ← Integer |
| GetPopularSquadType | 1 | 1058 | 1 | • 1 : SquadList ← SquadList<br>→ 2 : ProtoSquad ← ProtoSquad<br>→ 3 : Count ← Integer |
| GetPowerRadius | 1 | 976 | 2 | • 1 : Player ← Player<br>• 2 : Power ← Power<br>→ 3 : Radius ← Float |
| GetProtoObject | 2 | 631 | 42 | • 1 : Unit (opt.) ← Unit<br>• 2 : Object (opt.) ← Object<br>→ 3 : ProtoObject ← ProtoObject<br>• 4 : ProtoSquad (opt.) ← ProtoSquad |
| GetProtoSquad | 1 | 630 | 160 | • 1 : Squad ← Squad<br>→ 2 : ProtoSquad ← ProtoSquad |
| GetResources | 1 | 278 | 15 | • 1 : Player ← Player<br>→ 2 : Resources ← Cost |
| GetSquads | 4 | 113 | 173 | • 1 : FilterPlayer (opt.) ← Player<br>• 2 : FilterProtoSquad (opt.) ← ProtoSquad<br>• 3 : FilterLocation (opt.) ← Vector<br>• 4 : FilterDistance (opt.) ← Float<br>→ 5 : FoundSquads (opt.) ← SquadList<br>→ 6 : FoundSquadCount (opt.) ← Integer<br>• 7 : FilterSquadList (opt.) ← SquadList<br>• 8 : FilterObjectType (opt.) ← ObjectType |
| GetSquadTrainerType | 1 | 458 | 7 | • 1 : Player ← Player<br>→ 2 : ProtoObject ← ProtoObject<br>• 3 : ProtoSquad ← ProtoSquad |
| GetTeamPlayers | 1 | 123 | 6 | • 1 : Team ← Team<br>→ 2 : PlayerList ← PlayerList |
| GetTeams | 1 | 122 | 2 | → 1 : TeamList ← TeamList |
| GetTechResearcherType | 1 | 459 | 7 | • 1 : Player ← Player<br>→ 2 : ProtoObject ← ProtoObject<br>• 3 : Tech ← Tech |
| GetUnits | 3 | 112 | 161 | • 1 : FilterPlayer (opt.) ← Player<br>• 2 : FilterObjectType (opt.) ← ObjectType<br>• 3 : FilterLocation (opt.) ← Vector<br>• 4 : FilterDistance (opt.) ← Float<br>→ 5 : FoundUnits (opt.) ← UnitList<br>→ 6 : FoundUnitCount (opt.) ← Integer<br>• 7 : FilterUnitList (opt.) ← UnitList |
| GetUTechBldings | 1 | 890 | 1 | • 1 : Tech ← Tech<br>→ 2 : AvailableBuildings ← Integer<br>• 3 : Player ← Player |
| GrantAchievement | 1 | 1030 | 30 | • 1 : Name ← String |
| GrantAchievementToPlayer | 1 | 1078 | 4 | • 1 : Name ← String<br>• 2 : Player ← Player |
| HintCalloutCreate | 1 | 809 | 207 | • 1 : PlayerList ← PlayerList<br>• 2 : LocStringID ← LocStringID<br>• 3 : Location (opt.) ← Vector<br>→ 4 : ID ← Integer<br>• 5 : Squad (opt.) ← Squad<br>• 6 : Unit (opt.) ← Unit |
| HintCalloutDestroy | 1 | 810 | 273 | • 1 : ID ← Integer |
| HintGlowToggle | 3 | 808 | 4 | • 2 : OnOff ← Bool<br>• 6 : Object (opt.) ← Object<br>• 7 : Unit (opt.) ← Unit<br>• 8 : UnitList (opt.) ← UnitList<br>• 9 : Squad (opt.) ← Squad<br>• 10 : SquadList (opt.) ← SquadList<br>• 11 : ObjectList (opt.) ← ObjectList |
| HintMessageDestroy | 2 | 815 | 178 | • 1 : LocStringID (opt.) ← LocStringID |
| HintMessageShow | 1 | 805 | 205 | • 1 : PlayerList ← PlayerList<br>• 2 : LocStringID ← LocStringID<br>• 3 : Time (opt.) ← Time |
| HUDToggle | 1 | 526 | 23 | • 1 : HUDItem ← HUDItem<br>• 2 : OnOff ← Bool |
| IgnoreDpad | 1 | 1034 | 12 | • 1 : Player (opt.) ← Player<br>• 2 : PlayerList (opt.) ← PlayerList<br>• 3 : Ignore ← Bool |
| Infect | 1 | 983 | 6 | • 1 : FloodPlayer ← Player<br>• 2 : Squad (opt.) ← Squad<br>• 3 : SquadList (opt.) ← SquadList<br>• 4 : Unit (opt.) ← Unit<br>• 5 : UnitList (opt.) ← UnitList<br>• 6 : Kill (opt.) ← Bool |
| InputUIButton | 2 | 529 | 6 | • 1 : Player ← Player<br>• 2 : ControlType ← ControlType<br>→ 3 : UIButton ← UIButton<br>• 4 : SpeedModifier (opt.) ← Bool<br>• 5 : ActionModifier (opt.) ← Bool<br>• 6 : Override (opt.) ← Bool<br>• 7 : OnRelease (opt.) ← Bool<br>• 8 : Continuous (opt.) ← Bool |
| InputUILocation | 4 | 84 | 3 | • 1 : Player ← Player<br>→ 2 : UILocation ← UILocation<br>• 3 : ProtoObject (opt.) ← ProtoObject<br>• 4 : CheckObstruction (opt.) ← Bool<br>• 5 : LOSType (opt.) ← LOSType<br>• 6 : PlacementRule (opt.) ← PlacementRule<br>• 7 : LOSCenterOnly (opt.) ← Bool |
| InputUILocation | 5 | 84 | 9 | • 1 : Player ← Player<br>→ 2 : UILocation ← UILocation<br>• 3 : ProtoObject (opt.) ← ProtoObject<br>• 4 : CheckObstruction (opt.) ← Bool<br>• 5 : LOSType (opt.) ← LOSType<br>• 6 : PlacementRule (opt.) ← PlacementRule<br>• 7 : LOSCenterOnly (opt.) ← Bool<br>• 8 : CheckMoving (opt.) ← Bool<br>• 9 : SuggestPlacement (opt.) ← Bool<br>• 10 : ProtoSquad (opt.) ← ProtoSquad<br>• 11 : UseProtoSquadObstruction (opt.) ← Bool |
| InputUILocationMinigame | 1 | 892 | 1 | • 1 : Player ← Player<br>→ 2 : UILocationMinigame ← UILocationMinigame<br>• 3 : ProtoObject (opt.) ← ProtoObject<br>• 4 : CheckObstruction (opt.) ← Bool<br>• 5 : LOSType (opt.) ← LOSType<br>• 6 : PlacementRule (opt.) ← PlacementRule<br>• 7 : LOSCenterOnly (opt.) ← Bool<br>• 8 : Power (opt.) ← Power<br>• 9 : Minigame (opt.) ← Bool<br>• 10 : MinigameTimeFactor (opt.) ← Float<br>• 11 : RestartMinigame (opt.) ← Bool |
| InputUIPlaceSquads | 1 | 771 | 2 | • 1 : Player ← Player<br>• 2 : Squad (opt.) ← Squad<br>• 3 : SquadList (opt.) ← SquadList<br>• 4 : LOSType (opt.) ← LOSType<br>→ 5 : UILocation ← UILocation |
| InputUISquadList | 1 | 639 | 2 | • 1 : UserPlayer ← Player<br>→ 2 : UISquadList ← UISquadList<br>• 3 : SelectionRadius ← Float<br>• 4 : EntityFilterSet (opt.) ← EntityFilterSet |
| IntDecrement | 1 | 53 | 35 | • 1 : OriginalCount ← Integer<br>→ 2 : DecrementedCount ← Integer |
| IntegerListAdd | 1 | 580 | 115 | • 1 : AddInt (opt.) ← Integer<br>• 2 : AddList (opt.) ← IntegerList<br>• 3 : ClearExisting (opt.) ← Bool<br>→ 4 : DestList ← IntegerList |
| IntegerListGetSize | 1 | 582 | 17 | • 1 : IntegerList ← IntegerList<br>→ 2 : Size ← Integer |
| IntegerListRemove | 1 | 581 | 568 | • 1 : RemoveOne (opt.) ← Integer<br>• 2 : RemoveList (opt.) ← IntegerList<br>• 3 : RemoveAll (opt.) ← Bool<br>• 4 : RemoveDupes (opt.) ← Bool<br>→ 5 : ModifyList ← IntegerList |
| IntIncrement | 1 | 52 | 138 | • 1 : OriginalInt ← Integer<br>→ 2 : IncrementedInt ← Integer |
| IntToCount | 1 | 568 | 3 | • 1 : Integer ← Integer<br>→ 2 : Count ← Integer |
| InvertBool | 1 | 284 | 31 | • 1 : Current ← Bool<br>→ 2 : Inverse ← Bool |
| IteratorKBBaseList | 1 | 443 | 2 | • 1 : KBBaseList ← KBBaseList<br>→ 2 : Iterator ← Iterator |
| IteratorLocationList | 1 | 288 | 69 | • 1 : LocationList ← VectorList<br>→ 2 : InitializedIterator ← Iterator |
| IteratorPlayerList | 1 | 120 | 52 | • 1 : PlayerList ← PlayerList<br>→ 2 : InitializedIterator ← Iterator |
| IteratorProtoSquadList | 1 | 491 | 1 | • 1 : ProtoSquadList ← ProtoSquadList<br>→ 2 : InitializedIterator ← Iterator |
| IteratorSquadList | 1 | 153 | 188 | • 1 : SquadList ← SquadList<br>→ 2 : InitializedIterator ← Iterator |
| IteratorTeamList | 1 | 121 | 2 | • 1 : TeamList ← TeamList<br>→ 2 : InitializedIterator ← Iterator |
| IteratorUnitList | 1 | 152 | 109 | • 1 : UnitList ← UnitList<br>→ 2 : InitializedIterator ← Iterator |
| KBAddSquadsToKB | 1 | 985 | 1 | • 1 : Player ← Player<br>• 2 : SquadList ← SquadList |
| KBBaseGetMass | 1 | 447 | 1 | → 1 : Mass ← Float<br>• 2 : KBBase ← KBBase |
| KBBQExecute | 1 | 449 | 1 | • 1 : Team ← Team<br>• 2 : KBBaseQuery ← KBBaseQuery<br>→ 3 : ResultBaseList (opt.) ← KBBaseList<br>→ 4 : ResultBaseCount (opt.) ← Integer |
| KBBQExecuteClosest | 1 | 504 | 1 | • 1 : QueryingTeam ← Team<br>• 2 : KBBaseQuery ← KBBaseQuery<br>• 3 : TestPosition ← Vector<br>→ 4 : ResultKBBaseList (opt.) ← KBBaseList<br>→ 5 : ResultKBBaseCount (opt.) ← Integer |
| KBBQPlayerRelation | 2 | 451 | 2 | • 1 : Player ← Player<br>• 2 : RelationType ← Diplomacy<br>→ 3 : KBBaseQuery ← KBBaseQuery<br>• 4 : SelfAsAlly (opt.) ← Bool |
| KBSFAddObjectTypes | 1 | 686 | 3 | • 2 : ObjectTypeList ← ObjectTypeList<br>• 3 : Invert (opt.) ← Bool<br>→ 4 : KBSquadFilterSet ← KBSquadFilterSet |
| KBSQExecute | 1 | 665 | 24 | • 1 : QueryingTeam ← Team<br>• 2 : KBSquadQuery ← KBSquadQuery<br>→ 3 : ResultKBSquadList (opt.) ← KBSquadList<br>→ 4 : ResultKBSquadCount (opt.) ← Integer |
| KBSQInit | 1 | 663 | 24 | • 1 : ResetQuery (opt.) ← Bool<br>• 2 : Position (opt.) ← Vector<br>• 3 : Radius (opt.) ← Float<br>• 4 : Player (opt.) ← Player<br>• 5 : PlayerRelation (opt.) ← Diplomacy<br>• 6 : ObjectType (opt.) ← ObjectType<br>• 7 : Base (opt.) ← KBBase<br>• 8 : MinStaleness (opt.) ← Time<br>• 9 : MaxStaleness (opt.) ← Time<br>→ 11 : KBSquadQuery ← KBSquadQuery |
| KBSQObjectType | 1 | 704 | 3 | • 1 : ObjectType ← ObjectType<br>→ 2 : KBSquadQuery ← KBSquadQuery |
| KBSQPlayerRelation | 2 | 703 | 2 | • 1 : Player ← Player<br>• 2 : Relation ← Diplomacy<br>→ 3 : OutputKBSquadQuery ← KBSquadQuery<br>• 4 : SelfAsAlly (opt.) ← Bool |
| KBSquadListFilter | 1 | 691 | 4 | • 1 : QueryingTeam ← Team<br>• 2 : SourceKBSquadList ← KBSquadList<br>• 3 : KBSquadFilterSet ← KBSquadFilterSet<br>→ 5 : PassedKBSquadList (opt.) ← KBSquadList<br>→ 6 : FailedKBSquadList (opt.) ← KBSquadList |
| Kill | 4 | 37 | 219 | • 3 : KillUnit (opt.) ← Unit<br>• 4 : KillUnitList (opt.) ← UnitList<br>• 5 : KillSquad (opt.) ← Squad<br>• 6 : KillSquadList (opt.) ← SquadList<br>• 7 : Object (opt.) ← Object<br>• 8 : ObjectList (opt.) ← ObjectList |
| KillUnits | 1 | 271 | 6 | • 1 : KillUnit (opt.) ← Unit<br>• 2 : KillUnitList (opt.) ← UnitList |
| LaunchCinematic | 4 | 480 | 70 | • 1 : CinematicID ← Cinematic<br>• 2 : SquadToPossess1 (opt.) ← Squad<br>• 3 : SquadToPossess2 (opt.) ← Squad<br>• 4 : SquadToPossess3 (opt.) ← Squad<br>• 5 : SquadToPossess4 (opt.) ← Squad<br>• 6 : SquadToPossess5 (opt.) ← Squad<br>• 7 : SquadToPossess6 (opt.) ← Squad<br>→ 14 : PreRendered (opt.) ← Bool |
| LaunchProjectile | 2 | 57 | 6 | • 1 : ProjectileOwner ← Player<br>• 2 : ProjectileProto ← ProtoObject<br>• 3 : StartLoc ← Vector<br>• 4 : TargetLoc (opt.) ← Vector<br>• 5 : TargetUnit (opt.) ← Unit |
| LaunchProjectile | 3 | 57 | 15 | • 1 : ProjectileOwner ← Player<br>• 2 : ProjectileProto ← ProtoObject<br>• 3 : StartLoc ← Vector<br>• 4 : TargetLoc (opt.) ← Vector<br>• 5 : TargetUnit (opt.) ← Unit<br>• 6 : DamageOverride (opt.) ← Float |
| LaunchScript | 4 | 392 | 166 | • 2 : ExternalUnit (opt.) ← Unit<br>• 3 : ExternalUnitList (opt.) ← UnitList<br>• 4 : ExternalSquad (opt.) ← Squad<br>• 5 : ExternalSquadList (opt.) ← SquadList<br>• 6 : ExternalPlayer (opt.) ← Player<br>• 7 : ExternalPower (opt.) ← Power<br>• 8 : ExternalCost (opt.) ← Cost<br>• 11 : ExternalLocation (opt.) ← Vector<br>• 12 : ExternalLocationList (opt.) ← VectorList<br>• 13 : ExternalFloat (opt.) ← Float<br>• 15 : ScriptName ← String |
| LerpInt | 1 | 187 | 28 | • 1 : Int1 ← Integer<br>• 2 : Int2 ← Integer<br>• 3 : Percent ← Float<br>→ 4 : Result ← Integer |
| LerpLocation | 1 | 294 | 10 | • 1 : Location1 ← Vector<br>• 2 : Location2 ← Vector<br>• 3 : LerpPercent ← Float<br>→ 4 : Result ← Vector |
| LerpPercent | 1 | 262 | 57 | • 1 : Percent1 ← Float<br>• 2 : Percent2 ← Float<br>• 3 : LerpPercent ← Float<br>→ 4 : Result ← Float |
| LerpTime | 1 | 748 | 77 | • 1 : Time1 ← Time<br>• 2 : Time2 ← Time<br>• 3 : LerpPercent ← Float<br>→ 4 : Result ← Time |
| LightsetAnimate | 1 | 533 | 4 | • 1 : LightsetID ← Integer<br>• 2 : Time ← Time |
| LocationAdjust | 2 | 59 | 4 | • 1 : SourceLoc ← Vector<br>• 2 : AdjustX (opt.) ← Float<br>→ 3 : ResultLoc ← Vector<br>• 4 : AdjustY (opt.) ← Float<br>• 5 : AdjustZ (opt.) ← Float<br>• 6 : AdjustVector (opt.) ← Vector |
| LocationAdjust | 3 | 59 | 75 | • 1 : SourceLoc ← Vector<br>• 2 : AdjustX (opt.) ← Float<br>→ 3 : ResultLoc ← Vector<br>• 4 : AdjustY (opt.) ← Float<br>• 5 : AdjustZ (opt.) ← Float<br>• 6 : AdjustVector (opt.) ← Vector<br>• 7 : UseMultiply (opt.) ← Bool |
| LocationAdjustDir | 1 | 554 | 14 | • 1 : SourceLocation ← Vector<br>• 2 : Direction ← Vector<br>• 3 : Distance ← Float<br>→ 4 : ResultLocation ← Vector |
| LocationListAdd | 1 | 289 | 226 | → 1 : DestList ← VectorList<br>• 2 : AddLocation (opt.) ← Vector<br>• 3 : AddLocationList (opt.) ← VectorList<br>→ 4 : ClearExisting (opt.) ← Bool |
| LocationListGetByIndex | 1 | 979 | 6 | • 1 : Locations ← VectorList<br>• 2 : Index ← Integer<br>→ 3 : PrevLoc (opt.) ← Vector<br>→ 4 : CurrentLoc (opt.) ← Vector<br>→ 5 : NextLoc (opt.) ← Vector |
| LocationListGetClosest | 1 | 981 | 4 | • 1 : VectorList ← VectorList<br>• 2 : TestLoc ← Vector<br>• 3 : OnPath (opt.) ← Bool<br>→ 4 : ClosestLoc (opt.) ← Vector<br>→ 5 : ClosestIndex (opt.) ← Integer |
| LocationListGetSize | 1 | 291 | 90 | • 1 : LocationList ← VectorList<br>→ 2 : Size ← Integer |
| LocationListPartition | 1 | 309 | 4 | • 1 : SrcLocationList ← VectorList<br>• 2 : PercentToA (opt.) ← Float<br>• 3 : NumToA (opt.) ← Integer<br>→ 4 : LocationListA ← VectorList<br>→ 5 : LocationListB ← VectorList |
| LocationListRemove | 1 | 290 | 186 | • 1 : SrcList ← VectorList<br>• 2 : RemoveLocation (opt.) ← Vector<br>• 3 : RemoveLocationList (opt.) ← VectorList<br>• 4 : RemoveAll (opt.) ← Bool |
| LocationListShuffle | 1 | 298 | 2 | • 1 : LocationList ← VectorList |
| LocationTieToGround | 1 | 58 | 1 | • 1 : Location ← Vector<br>→ 2 : Location ← Vector |
| LockPlayerUser | 1 | 1061 | 8 | • 1 : PlayerID ← Player<br>• 2 : Lock ← Bool |
| MathFloat | 1 | 353 | 1346 | • 1 : FirstFloat ← Float<br>• 2 : MathOperator ← MathOperator<br>• 3 : SecondFloat ← Float<br>→ 4 : ResultFloat ← Float |
| MathHitpoints | 1 | 180 | 8 | • 1 : FirstHitpoints ← Float<br>• 2 : MathOperator ← MathOperator<br>• 3 : SecondHitpoints ← Float<br>→ 4 : ResultHitpoints ← Float |
| MathInt | 1 | 179 | 301 | • 1 : FirstCount ← Integer<br>• 2 : MathOperator ← MathOperator<br>• 3 : SecondCount ← Integer<br>→ 4 : ResultCount ← Integer |
| MathLocation | 1 | 295 | 5 | • 1 : FirstLocation ← Vector<br>• 2 : MathOperator ← MathOperator<br>• 3 : SecondLocation ← Vector<br>→ 4 : ResultLocation ← Vector |
| MathPercent | 1 | 190 | 4 | • 1 : FirstPercent ← Float<br>• 2 : MathOperator ← MathOperator<br>• 3 : SecondPercent ← Float<br>→ 4 : ResultPercent ← Float |
| MathResources | 1 | 279 | 7 | • 1 : FirstResource ← Cost<br>• 2 : MathOperator ← MathOperator<br>• 3 : SecondResource ← Cost<br>→ 4 : ResultResource ← Cost |
| MathTime | 1 | 263 | 670 | • 1 : FirstTime ← Time<br>• 2 : MathOperator ← MathOperator<br>• 3 : SecondTime ← Time<br>→ 4 : ResultTime ← Time |
| MegaTurretAttack | 1 | 738 | 9 | • 1 : AttackerSquadID ← Squad<br>• 2 : TargetLocation ← Vector<br>→ 3 : Success (opt.) ← Bool |
| MissionResult | 1 | 1002 | 68 | • 1 : PlayerState ← PlayerState |
| ModifyDataScalar | 2 | 413 | 291 | • 1 : Unit (opt.) ← Unit<br>• 2 : UnitList (opt.) ← UnitList<br>• 3 : Squad (opt.) ← Squad<br>• 4 : SquadList (opt.) ← SquadList<br>• 6 : Percent ← Float<br>• 7 : Adjust (opt.) ← Bool<br>• 8 : DataScalar ← DataScalar |
| ModifyProtoData | 4 | 237 | 9 | • 1 : Player (opt.) ← Player<br>• 2 : PlayerList (opt.) ← PlayerList<br>• 3 : ObjectType ← ObjectType<br>• 4 : Amount (opt.) ← Float<br>• 5 : DataType ← ObjectDataType<br>• 6 : AmountRelation ← ObjectDataRelative<br>• 7 : EffectAllActions ← Bool<br>• 8 : AmountAsPercent (opt.) ← Float<br>• 9 : ActionName (opt.) ← String<br>• 10 : InvertRelation (opt.) ← Bool<br>• 11 : CommandType (opt.) ← CommandType<br>• 12 : CommandData (opt.) ← Integer |
| ModifyProtoData | 5 | 237 | 614 | • 1 : Player (opt.) ← Player<br>• 2 : PlayerList (opt.) ← PlayerList<br>• 3 : ObjectType ← ObjectType<br>• 4 : Amount (opt.) ← Float<br>• 5 : DataType ← ObjectDataType<br>• 6 : AmountRelation ← ObjectDataRelative<br>• 7 : EffectAllActions ← Bool<br>• 8 : AmountAsPercent (opt.) ← Float<br>• 9 : ActionName (opt.) ← String<br>• 10 : InvertRelation (opt.) ← Bool<br>• 11 : CommandType (opt.) ← CommandType<br>• 12 : CommandData (opt.) ← Integer<br>• 13 : CommandDataTech (opt.) ← Tech |
| ModifyProtoSquadData | 1 | 829 | 35 | • 1 : Player (opt.) ← Player<br>• 2 : PlayerList (opt.) ← PlayerList<br>• 3 : ProtoSquad ← ProtoSquad<br>• 4 : Amount (opt.) ← Float<br>• 5 : AmountAsPercent (opt.) ← Float<br>• 6 : ActionName (opt.) ← String<br>• 7 : DataType ← SquadDataType<br>• 8 : AmountRelation ← ObjectDataRelative<br>• 9 : CommandType (opt.) ← CommandType<br>• 10 : CommandData (opt.) ← Integer<br>• 11 : InvertRelation (opt.) ← Bool<br>• 12 : EffectAllActions (opt.) ← Bool |
| Move | 6 | 66 | 804 | • 1 : Squad (opt.) ← Squad<br>• 2 : TargetLocation (opt.) ← Vector<br>• 5 : SquadList (opt.) ← SquadList<br>• 6 : TargetUnit (opt.) ← Unit<br>• 7 : TargetSquad (opt.) ← Squad<br>• 8 : AttackMove (opt.) ← Bool<br>• 9 : QueueOrder (opt.) ← Bool |
| MovePath | 1 | 439 | 3 | • 1 : Squad ← Squad<br>• 2 : Waypoints ← VectorList |
| MovePath | 3 | 439 | 180 | • 1 : Squad (opt.) ← Squad<br>• 2 : Waypoints ← VectorList<br>• 3 : SquadList (opt.) ← SquadList<br>• 4 : AttackMove (opt.) ← Bool<br>• 5 : QueueOrder (opt.) ← Bool<br>• 6 : UseClosest (opt.) ← Bool<br>• 7 : ReverseMove (opt.) ← Bool |
| ObjectiveComplete | 2 | 133 | 238 | • 1 : Objective ← Objective<br>• 2 : Enabled ← Bool |
| ObjectiveDecrementCounter | 1 | 936 | 7 | • 1 : Objective ← Objective<br>• 2 : Amount (opt.) ← Integer<br>→ 3 : CurrentCount (opt.) ← Integer |
| ObjectiveDisplay | 2 | 183 | 225 | • 1 : Objective ← Objective<br>• 2 : Enabled ← Bool<br>• 3 : Duration (opt.) ← Time |
| ObjectiveGetFinalCounter | 1 | 938 | 36 | • 1 : Objective ← Objective<br>→ 2 : FinalCount ← Integer |
| ObjectiveIncrementCounter | 1 | 935 | 156 | • 1 : Objective ← Objective<br>• 2 : Amount (opt.) ← Integer<br>→ 3 : CurrentCount (opt.) ← Integer |
| ObjectListRemove | 1 | 836 | 110 | • 1 : SrcList ← ObjectList<br>• 2 : RemoveObject (opt.) ← Object<br>• 3 : RemoveObjectList (opt.) ← ObjectList<br>• 4 : RemoveAll ← Bool |
| ObjectTypeToProtoObjects | 1 | 1019 | 1 | • 1 : ObjectType ← ObjectType<br>→ 2 : ProtoObjectList (opt.) ← ProtoObjectList<br>→ 3 : Count (opt.) ← Integer |
| PatherObstructionRebuild | 1 | 1069 | 12 | • 1 : Min ← Vector<br>• 2 : Max ← Vector |
| PatherObstructionUpdates | 1 | 1068 | 24 | • 1 : EnablePatherUpdates ← Bool |
| PayCost | 1 | 50 | 1 | • 1 : Player ← Player<br>• 2 : ResourceAmount ← Cost |
| PlayAnimationObject | 3 | 588 | 90 | • 1 : Object ← Object<br>• 2 : AnimType ← AnimType<br>→ 6 : AnimDuration (opt.) ← Time<br>• 7 : AnimDuration (opt.) ← Time |
| PlayAnimationSquad | 2 | 160 | 12 | • 1 : SquadToAnimate ← Squad<br>• 2 : AnimType ← AnimType<br>→ 4 : AnimDuration (opt.) ← Time |
| PlayAnimationUnit | 2 | 159 | 12 | • 1 : UnitToAnimate ← Unit<br>• 2 : AnimType ← AnimType<br>→ 4 : AnimDuration (opt.) ← Time |
| PlayChat | 4 | 729 | 998 | • 1 : ChatSound (opt.) ← Sound<br>• 2 : QueueSound (opt.) ← Bool<br>• 3 : ChatString (opt.) ← LocStringID<br>• 4 : ChatSpeaker (opt.) ← ChatSpeaker<br>• 6 : Duration (opt.) ← Time<br>• 7 : TalkingHead (opt.) ← TalkingHead |
| PlayerListAdd | 2 | 124 | 177 | • 2 : AddPlayer (opt.) ← Player<br>• 3 : AddPlayerList (opt.) ← PlayerList<br>→ 4 : OutputList ← PlayerList<br>→ 5 : ClearExisting ← Bool |
| PlayerListGetSize | 1 | 970 | 13 | • 1 : PlayerList ← PlayerList<br>→ 2 : Size ← Integer |
| PlayerListRemove | 2 | 125 | 13 | • 1 : SourceList ← PlayerList<br>• 2 : RemovePlayer (opt.) ← Player<br>• 3 : RemovePlayerList (opt.) ← PlayerList<br>• 4 : RemoveAll ← Bool |
| PlayRelationSound | 2 | 34 | 6 | • 1 : Player ← Player<br>• 2 : SelfUnsc (opt.) ← Sound<br>• 3 : AllyUnsc (opt.) ← Sound<br>• 4 : EnemyUnsc (opt.) ← Sound<br>• 5 : SelfCov (opt.) ← Sound<br>• 6 : AllyCov (opt.) ← Sound<br>• 7 : EnemyCov (opt.) ← Sound |
| PlaySound | 2 | 33 | 624 | • 1 : Sound ← Sound<br>• 3 : Queue (opt.) ← Bool |
| PlaySoundFile | 1 | 1084 | 2 | • 1 : FileName ← String<br>• 2 : Player (opt.) ← Player |
| PlayWorldSoundOnEntity | 2 | 515 | 34 | • 1 : Sound ← Sound<br>• 2 : Object (opt.) ← Object<br>• 3 : Queue (opt.) ← Bool<br>• 4 : Unit (opt.) ← Unit<br>• 5 : Squad (opt.) ← Squad |
| PowerChargeUseOf | 5 | 77 | 18 | • 1 : Owner ← Player<br>• 2 : Power ← Power<br>• 4 : Squad (opt.) ← Squad<br>• 5 : Target (opt.) ← Squad<br>• 6 : CostMultiplier (opt.) ← Float |
| PowerClear | 1 | 737 | 4 | • 1 : Player (opt.) ← Player<br>• 2 : PlayerList (opt.) ← PlayerList |
| PowerGrant | 3 | 456 | 93 | • 1 : Player (opt.) ← Player<br>• 2 : Power ← Power<br>• 3 : IconLocation (opt.) ← Integer<br>• 4 : PlayerList (opt.) ← PlayerList<br>• 5 : NumUses (opt.) ← Integer<br>• 6 : IgnoreCost (opt.) ← Bool<br>• 7 : IgnoreTech (opt.) ← Bool<br>• 8 : IgnorePop (opt.) ← Bool<br>• 9 : PowerSquad (opt.) ← Squad |
| PowerInvoke | 7 | 739 | 11 | • 1 : Player ← Player<br>• 2 : Power ← Power<br>• 4 : Direction (opt.) ← Vector<br>• 7 : IgnoreAllReqs (opt.) ← Bool<br>• 9 : PowerLevel (opt.) ← Integer<br>• 10 : TargetLocs ← VectorList<br>• 11 : ForPlayer (opt.) ← Bool |
| PowerMenuEnable | 1 | 1044 | 4 | • 1 : Bool ← Bool<br>• 2 : Player (opt.) ← Player<br>• 3 : PlayerList (opt.) ← PlayerList |
| PowerRevoke | 3 | 457 | 76 | • 1 : Player (opt.) ← Player<br>• 2 : Power ← Power<br>• 4 : PlayerList (opt.) ← PlayerList<br>• 5 : PowerSquad (opt.) ← Squad |
| PowerUserShutdown | 1 | 1022 | 2 | • 1 : Player ← Player<br>• 2 : Power ← Power |
| ProtoObjectListAdd | 1 | 569 | 58 | • 1 : AddProtoObject (opt.) ← ProtoObject<br>• 2 : AddProtoObjectList (opt.) ← ProtoObjectList<br>• 3 : ClearExisting (opt.) ← Bool<br>→ 4 : DestList ← ProtoObjectList |
| ProtoObjectListRemove | 1 | 570 | 7 | • 1 : RemoveOne (opt.) ← ProtoObject<br>• 2 : RemoveList (opt.) ← ProtoObjectList<br>• 3 : RemoveAll (opt.) ← Bool<br>→ 4 : ModifyList ← ProtoObjectList |
| ProtoObjectListShuffle | 1 | 303 | 1 | • 1 : ProtoObjectList ← ProtoObjectList |
| ProtoSquadListAdd | 1 | 571 | 292 | • 1 : AddProtoSquad (opt.) ← ProtoSquad<br>• 2 : AddProtoSquadList (opt.) ← ProtoSquadList<br>• 3 : ClearExisting (opt.) ← Bool<br>→ 4 : DestList ← ProtoSquadList |
| ProtoSquadListGetSize | 1 | 873 | 1 | • 1 : ProtoSquadList ← ProtoSquadList<br>→ 2 : Size ← Integer |
| ProtoSquadListRemove | 1 | 572 | 367 | • 1 : RemoveOne (opt.) ← ProtoSquad<br>• 2 : RemoveList (opt.) ← ProtoSquadList<br>• 3 : RemoveAll (opt.) ← Bool<br>→ 4 : ModifyList ← ProtoSquadList |
| ProtoSquadListShuffle | 1 | 305 | 60 | • 1 : ProtoSquadList ← ProtoSquadList |
| RallyPointGet | 1 | 719 | 2 | • 1 : Player ← Player<br>→ 2 : HasRallyPoint ← Bool<br>→ 3 : Location ← Vector |
| RallyPointSet | 2 | 717 | 55 | • 1 : Player ← Player<br>• 2 : Location ← Vector<br>• 3 : Base (opt.) ← Unit<br>• 4 : RallyTargetUnit (opt.) ← Unit |
| RandomCount | 1 | 178 | 79 | • 1 : Min (opt.) ← Integer<br>• 2 : Max (opt.) ← Integer<br>→ 3 : Random ← Integer |
| RandomInt | 1 | 178 | 67 | • 1 : Min (opt.) ← Integer<br>• 2 : Max (opt.) ← Integer<br>→ 3 : Random ← Integer |
| RandomLocation | 3 | 55 | 16 | • 1 : OrigLocation ← Vector<br>• 2 : InnerRadius (opt.) ← Float<br>→ 3 : RandLocation ← Vector<br>• 4 : OuterRadius ← Float<br>• 5 : TestObstructions (opt.) ← Bool<br>• 6 : TestPathing (opt.) ← Bool<br>• 7 : TestProtoObject (opt.) ← ProtoObject |
| RandomLocation | 4 | 55 | 250 | • 1 : OrigLocation ← Vector<br>• 2 : InnerRadius (opt.) ← Float<br>→ 3 : RandLocation ← Vector<br>• 4 : OuterRadius ← Float<br>• 5 : TestObstructions (opt.) ← Bool<br>• 6 : TestPathing (opt.) ← Bool<br>• 7 : TestProtoObject (opt.) ← ProtoObject<br>• 8 : TestProtoSquad (opt.) ← ProtoSquad |
| RandomTime | 1 | 516 | 277 | • 1 : Min (opt.) ← Time<br>• 2 : Max (opt.) ← Time<br>→ 3 : Random ← Time |
| RecycleBuilding | 1 | 955 | 3 | • 1 : Unit ← Unit<br>• 2 : KillSubsOnly (opt.) ← Bool<br>• 3 : KillQueued (opt.) ← Bool<br>• 4 : KillBuilding (opt.) ← Bool<br>• 5 : KillBuilt (opt.) ← Bool |
| RefCountSquadAdd | 1 | 316 | 50 | • 1 : Squad (opt.) ← Squad<br>• 2 : SquadList (opt.) ← SquadList<br>• 3 : RefCountType ← RefCountType<br>→ 4 : MaxCount (opt.) ← Integer |
| RefCountSquadRemove | 1 | 317 | 9 | • 1 : Squad (opt.) ← Squad<br>• 2 : SquadList (opt.) ← SquadList<br>• 3 : RefCountType ← RefCountType<br>→ 4 : MaxCount (opt.) ← Integer |
| RefCountUnitAdd | 1 | 311 | 8 | • 1 : Unit (opt.) ← Unit<br>• 2 : UnitList (opt.) ← UnitList<br>• 3 : Squad (opt.) ← Squad<br>→ 4 : MaxCount (opt.) ← Integer<br>• 5 : SquadList (opt.) ← SquadList<br>• 6 : RefCountType ← RefCountType |
| RefCountUnitRemove | 1 | 312 | 6 | • 1 : Unit (opt.) ← Unit<br>• 2 : UnitList (opt.) ← UnitList<br>• 3 : Squad (opt.) ← Squad<br>→ 4 : MaxCount (opt.) ← Integer<br>• 5 : SquadList (opt.) ← SquadList<br>• 6 : RefCountType ← RefCountType |
| RefundCost | 1 | 51 | 14 | • 1 : Player ← Player<br>• 2 : ResourceAmount ← Cost |
| Repair | 1 | 318 | 54 | • 1 : Squad (opt.) ← Squad<br>• 2 : SquadList (opt.) ← SquadList<br>• 3 : Unit (opt.) ← Unit<br>• 4 : UnitList (opt.) ← UnitList<br>• 5 : Hitpoints (opt.) ← Float<br>• 6 : HPPercent (opt.) ← Float<br>• 7 : Shieldpoints (opt.) ← Float<br>• 8 : SPPercent (opt.) ← Float<br>• 9 : SpreadAmongUnits (opt.) ← Bool |
| RepairByCombatValue | 1 | 891 | 2 | • 1 : Squad (opt.) ← Squad<br>• 2 : SquadList (opt.) ← SquadList<br>• 3 : Unit (opt.) ← Unit<br>• 4 : UnitList (opt.) ← UnitList<br>• 5 : CombatValue (opt.) ← Float<br>• 6 : CombatValuePercent (opt.) ← Float<br>• 7 : SpreadAmongSquads (opt.) ← Bool |
| RepairByCombatValue | 2 | 891 | 2 | • 1 : Squad (opt.) ← Squad<br>• 2 : SquadList (opt.) ← SquadList<br>• 3 : Unit (opt.) ← Unit<br>• 4 : UnitList (opt.) ← UnitList<br>• 5 : CombatValue (opt.) ← Float<br>• 6 : CombatValuePercent (opt.) ← Float<br>• 7 : SpreadAmongSquads (opt.) ← Bool<br>• 8 : DamageTakenScalar (opt.) ← Float |
| ResetAbilityTimer | 1 | 1032 | 10 | • 1 : PlayerList ← PlayerList<br>• 2 : ObjectTypeList ← ObjectTypeList |
| ResetBlackMap | 1 | 713 | 5 |  |
| ResetDopple | 1 | 1007 | 20 | • 1 : Unit (opt.) ← Unit<br>• 2 : UnitList (opt.) ← UnitList<br>• 3 : Squad (opt.) ← Squad<br>• 4 : SquadList (opt.) ← SquadList<br>• 5 : Object (opt.) ← Object<br>• 6 : ObjectList (opt.) ← ObjectList<br>• 7 : GrayMapDopples ← Bool<br>• 8 : Dopples ← Bool |
| Revealer | 3 | 285 | 323 | • 1 : Owner ← Player<br>• 2 : Location (opt.) ← Vector<br>• 3 : Lifespan (opt.) ← Time<br>• 4 : LOS ← Float<br>→ 5 : CreatedRevealer (opt.) ← Object<br>→ 6 : AddToObjectList (opt.) ← ObjectList<br>→ 7 : ClearExisting (opt.) ← Bool<br>• 8 : LocationList (opt.) ← VectorList |
| RumbleStart | 4 | 773 | 27 | • 2 : LeftRumbleType (opt.) ← RumbleType<br>• 3 : Duration (opt.) ← Float<br>• 5 : LeftStrength (opt.) ← Float<br>• 6 : Loop (opt.) ← Bool<br>→ 7 : RumbleID (opt.) ← Integer<br>• 8 : Player ← Player<br>• 9 : RightRumbleType (opt.) ← RumbleType<br>• 11 : RightStrength (opt.) ← Float<br>• 12 : Pattern (opt.) ← String |
| SetAutoAttackable | 1 | 915 | 22 | • 1 : Unit (opt.) ← Unit<br>• 2 : UnitList (opt.) ← UnitList<br>• 3 : Squad (opt.) ← Squad<br>• 4 : SquadList (opt.) ← SquadList<br>• 7 : AutoAttackable ← Bool |
| SetCamera | 3 | 884 | 9 | • 1 : EnableScroll ← Bool<br>• 2 : EnableYaw ← Bool<br>• 3 : EnableZoom ← Bool<br>• 4 : Location (opt.) ← Vector<br>• 5 : Direction (opt.) ← Vector<br>• 6 : Player (opt.) ← Player<br>• 7 : PlayerList (opt.) ← PlayerList<br>• 8 : AbsolutePos (opt.) ← Bool<br>• 9 : AbsoluteDir (opt.) ← Bool |
| SetCamera | 4 | 884 | 17 | • 1 : EnableScroll ← Bool<br>• 2 : EnableYaw ← Bool<br>• 3 : EnableZoom ← Bool<br>• 4 : Location (opt.) ← Vector<br>• 5 : Direction (opt.) ← Vector<br>• 6 : Player (opt.) ← Player<br>• 7 : PlayerList (opt.) ← PlayerList<br>• 8 : AbsolutePos (opt.) ← Bool<br>• 9 : AbsoluteDir (opt.) ← Bool<br>• 10 : HeightOffset (opt.) ← Float |
| setCTFCount | 1 | 1083 | 2 | • 1 : WidgetID ← Integer<br>• 2 : Visible ← Bool<br>• 3 : Count (opt.) ← Integer<br>• 4 : Title (opt.) ← LocStringID |
| SetCTFFlag | 1 | 1076 | 2 | • 1 : Squad ← Squad |
| SetDirection | 1 | 489 | 2 | • 1 : Unit (opt.) ← Unit<br>• 2 : UnitList (opt.) ← UnitList<br>• 3 : Squad (opt.) ← Squad<br>• 4 : SquadList (opt.) ← SquadList<br>• 5 : Object (opt.) ← Object<br>• 6 : ObjectList (opt.) ← ObjectList<br>• 7 : Direction ← Vector |
| SetFollowCam | 1 | 521 | 1 | • 1 : FollowUnit (opt.) ← Unit<br>• 2 : FollowSquad (opt.) ← Squad<br>• 3 : FollowObject (opt.) ← Object<br>• 4 : CamDirection (opt.) ← Vector<br>• 5 : Enable (opt.) ← Bool |
| SetGarrisonedCount | 1 | 968 | 26 | • 1 : WidgetID ← Integer<br>• 2 : Visible ← Bool<br>• 3 : NumGarrisoned (opt.) ← Integer |
| SetIgnoreUserInput | 2 | 382 | 14 | • 3 : Squad (opt.) ← Squad<br>• 4 : SquadList (opt.) ← SquadList<br>• 5 : Ignore ← Bool |
| SetLevel | 1 | 820 | 19 | • 1 : Squad (opt.) ← Squad<br>• 2 : SquadList (opt.) ← SquadList<br>• 3 : Level ← Integer |
| SetMinimapNorthPointerRotation | 1 | 1045 | 6 | • 1 : RotationValue ← Float |
| SetMinimapSkirtMirroring | 1 | 1054 | 6 | • 1 : EnableMirroring ← Bool |
| SetMobile | 2 | 510 | 137 | • 1 : Unit (opt.) ← Unit<br>• 2 : UnitList (opt.) ← UnitList<br>• 3 : Squad (opt.) ← Squad<br>• 4 : SquadList (opt.) ← SquadList<br>• 5 : Mobile ← Bool<br>• 6 : TemporaryEffect (opt.) ← Bool |
| SetOverrideTint | 1 | 775 | 7 | • 1 : Unit (opt.) ← Unit<br>• 2 : UnitList (opt.) ← UnitList<br>• 3 : Squad (opt.) ← Squad<br>• 4 : SquadList (opt.) ← SquadList<br>• 5 : Object (opt.) ← Object<br>• 6 : ObjectList (opt.) ← ObjectList<br>• 7 : TintColor ← Color<br>• 8 : TintAlpha (opt.) ← Float<br>• 9 : Enable (opt.) ← Bool |
| SetPlayableBounds | 1 | 712 | 62 | • 1 : Corner1 ← Vector<br>• 2 : Corner2 ← Vector |
| SetPlayerPop | 1 | 741 | 26 | • 1 : Player ← Player<br>• 2 : PopCap (opt.) ← Float<br>• 3 : PopMax (opt.) ← Float<br>• 4 : PopFuture (opt.) ← Float<br>• 5 : PopExisting (opt.) ← Float |
| SetPlayerState | 2 | 130 | 300 | • 1 : Player ← Player<br>• 3 : PlayerState ← PlayerState |
| SetPosition | 3 | 537 | 41 | • 2 : Position ← Vector<br>• 3 : Object (opt.) ← Object<br>• 4 : Unit (opt.) ← Unit |
| SetRenderTerrainSkirt | 1 | 532 | 7 | • 1 : Render ← Bool |
| SetResourceHandicap | 1 | 787 | 1 | • 1 : Player ← Player<br>• 2 : Multiplier ← Float |
| SetResources | 1 | 277 | 75 | • 1 : Player ← Player<br>• 2 : Resources ← Cost |
| SetScenarioScoreInfo | 1 | 984 | 120 | • 1 : CombatBonusMinMultiplier ← Float<br>• 2 : CombatBonusMaxMultiplier ← Float<br>• 3 : MinParTime ← Time<br>• 4 : MaxParTime ← Time<br>• 5 : ScoreNeededForGradeA ← Integer<br>• 6 : ScoreNeededForGradeB ← Integer<br>• 7 : ScoreNeededForGradeC ← Integer<br>• 8 : ScoreNeededForGradeD ← Integer |
| SetSelectable | 1 | 900 | 144 | • 1 : Unit (opt.) ← Unit<br>• 2 : UnitList (opt.) ← UnitList<br>• 3 : Squad (opt.) ← Squad<br>• 4 : SquadList (opt.) ← SquadList<br>• 5 : Object (opt.) ← Object<br>• 6 : ObjectList (opt.) ← ObjectList<br>• 7 : Selectable ← Bool |
| SetTeleporterDestination | 1 | 967 | 22 | • 1 : Source ← Squad<br>• 2 : Target ← Squad |
| Settle | 1 | 359 | 4 | • 1 : Unit (opt.) ← Unit<br>• 2 : UnitList (opt.) ← UnitList<br>• 3 : Squad (opt.) ← Squad<br>• 4 : SquadList (opt.) ← SquadList |
| SetTowerWallDestination | 1 | 1001 | 24 | • 1 : SourceTower ← Squad<br>• 2 : DestTower ← Squad |
| SetTransportPickUpLocations | 1 | 777 | 1 | • 1 : SquadsToTransport ← SquadList<br>• 2 : Player ← Player<br>• 3 : TransportSquads ← SquadList |
| SetTrickleRate | 1 | 901 | 15 | • 1 : Player (opt.) ← Player<br>• 2 : PlayerList (opt.) ← PlayerList<br>• 3 : TrickleRate ← Cost |
| SetUIPowerRadius | 1 | 79 | 11 | • 1 : Player ← Player<br>• 2 : Power ← Power |
| SetUnitAttackTarget | 1 | 710 | 2 | • 1 : Unit ← Unit<br>• 2 : TargetUnit (opt.) ← Unit<br>• 3 : TargetLocation (opt.) ← Vector |
| ShowMessage | 1 | 904 | 47 | • 1 : Player (opt.) ← Player<br>• 2 : PlayerList (opt.) ← PlayerList<br>• 3 : Sound (opt.) ← Sound<br>• 4 : QueueSound (opt.) ← Bool<br>• 5 : Message ← LocStringID<br>• 6 : duration ← Time |
| ShowObjectivePointer | 5 | 687 | 297 | • 1 : WidgetID ← Integer<br>• 2 : Visible ← Bool<br>• 3 : PointToUnit (opt.) ← Unit<br>• 4 : PointToSquad (opt.) ← Squad<br>• 5 : PointToLocation (opt.) ← Vector<br>• 6 : Player (opt.) ← Player<br>• 7 : PlayerList (opt.) ← PlayerList<br>• 8 : UseTarget (opt.) ← Bool<br>• 9 : ForceTargetVisible (opt.) ← Bool |
| Shutdown | 1 | 56 | 111 |  |
| SquadFlagSet | 1 | 910 | 12 | • 1 : Squad (opt.) ← Squad<br>• 2 : SquadList (opt.) ← SquadList<br>• 3 : SquadFlag ← SquadFlag<br>• 4 : Bool ← Bool |
| SquadListAdd | 1 | 149 | 738 | → 1 : DestList ← SquadList<br>• 2 : AddSquad (opt.) ← Squad<br>• 3 : AddList (opt.) ← SquadList<br>• 4 : AddMoreList (opt.) ← SquadList<br>→ 5 : ClearExisting ← Bool |
| SquadListDiff | 1 | 334 | 309 | • 1 : ListA ← SquadList<br>• 2 : ListB ← SquadList<br>→ 3 : OnlyInA (opt.) ← SquadList<br>→ 4 : OnlyInB (opt.) ← SquadList<br>→ 5 : InBoth (opt.) ← SquadList |
| SquadListFilter | 1 | 350 | 427 | • 1 : SourceSquadList ← SquadList<br>• 2 : EntityFilterSet ← EntityFilterSet<br>→ 3 : PassedSquadList (opt.) ← SquadList<br>→ 4 : FailedSquadList (opt.) ← SquadList |
| SquadListGetSize | 1 | 147 | 205 | • 1 : SquadList ← SquadList<br>→ 2 : Size ← Integer |
| SquadListPartition | 1 | 296 | 46 | • 1 : SrcSquadList ← SquadList<br>• 2 : PercentToA (opt.) ← Float<br>• 3 : NumToA (opt.) ← Integer<br>→ 4 : SquadListA ← SquadList<br>→ 5 : SquadListB ← SquadList |
| SquadListRemove | 1 | 151 | 610 | • 1 : SourceList ← SquadList<br>• 2 : RemoveSquad (opt.) ← Squad<br>• 3 : RemoveSquadList (opt.) ← SquadList<br>• 4 : RemoveAll ← Bool |
| SquadListShuffle | 1 | 297 | 2 | • 1 : SquadList ← SquadList |
| TableLoad | 1 | 796 | 6 | • 1 : UserClassType ← UserClassType<br>• 2 : FileName ← String<br>• 3 : TableName ← String<br>• 4 : Shared (opt.) ← Bool<br>→ 5 : TableID ← Integer |
| TeamListAdd | 2 | 126 | 2 | • 2 : AddTeam (opt.) ← Team<br>• 3 : AddTeamList (opt.) ← TeamList<br>→ 4 : TeamList ← TeamList<br>→ 5 : ClearExisting ← Bool |
| TeamListRemove | 2 | 127 | 2 | • 1 : SourceList ← TeamList<br>• 2 : RemoveTeam (opt.) ← Team<br>• 3 : RemoveTeamList (opt.) ← TeamList<br>• 4 : RemoveAll ← Bool |
| TeamSetDiplomacy | 1 | 941 | 2 | • 1 : SourceTeam (opt.) ← Team<br>• 2 : SourceTeamList (opt.) ← TeamList<br>• 3 : Diplomacy ← Diplomacy<br>• 4 : TargetTeam (opt.) ← Team<br>• 5 : TargetTeamList (opt.) ← TeamList |
| TeamsToPlayers | 1 | 433 | 2 | • 1 : TeamList ← TeamList<br>→ 2 : PlayerList ← PlayerList |
| TechActivate | 1 | 60 | 755 | • 1 : Player ← Player<br>• 2 : Tech ← Tech |
| TechDeactivate | 1 | 61 | 8 | • 1 : Player ← Player<br>• 2 : Tech ← Tech |
| TechListAdd | 1 | 573 | 56 | • 1 : AddTech (opt.) ← Tech<br>• 2 : AddTechList (opt.) ← TechList<br>• 3 : ClearExisting (opt.) ← Bool<br>→ 4 : DestList ← TechList |
| TechListRemove | 1 | 574 | 49 | • 1 : RemoveOne (opt.) ← Tech<br>• 2 : RemoveList (opt.) ← TechList<br>• 3 : RemoveAll (opt.) ← Bool<br>→ 4 : ModifyList ← TechList |
| Teleport | 3 | 354 | 1 | • 3 : Squad (opt.) ← Squad<br>• 4 : SquadList (opt.) ← SquadList<br>• 5 : Destination ← Vector<br>• 6 : Object (opt.) ← Object<br>• 7 : ObjectList (opt.) ← ObjectList<br>• 8 : IgnorePlot (opt.) ← Bool |
| TeleportUnitsOffObstruction | 1 | 1060 | 34 | • 1 : Unit ← Unit |
| TimerCreate | 3 | 658 | 2 | • 1 : CountUp ← Bool<br>• 2 : StartTime ← Time<br>• 3 : StopTime ← Time<br>→ 4 : TimerID ← Integer<br>• 5 : Player (opt.) ← Player<br>• 6 : Label (opt.) ← LocStringID |
| TimerCreate | 5 | 658 | 22 | • 1 : CountUp ← Bool<br>• 2 : StartTime ← Time<br>• 3 : StopTime ← Time<br>→ 4 : TimerID ← Integer<br>• 6 : Label (opt.) ← LocStringID<br>• 7 : Player (opt.) ← Player<br>• 8 : PlayerList (opt.) ← PlayerList |
| TimerDestroy | 1 | 659 | 51 | • 1 : TimerID ← Integer |
| TimerGet | 1 | 780 | 12 | • 1 : TimerID ← Integer<br>→ 3 : CurrentTime ← Time<br>→ 4 : Active (opt.) ← Bool |
| TimerSet | 1 | 779 | 8 | • 1 : TimerID ← Integer<br>• 2 : CountUp ← Bool<br>• 3 : StartTime ← Time<br>• 4 : StopTime ← Time |
| TimerSetPaused | 1 | 781 | 10 | • 1 : TimerID ← Integer<br>• 2 : Paused ← Bool |
| TimeToFloat | 1 | 751 | 34 | • 1 : Time ← Time<br>→ 2 : TotalSeconds (opt.) ← Float<br>→ 3 : TotalMS (opt.) ← Float |
| TowSetScore | 1 | 1080 | 1 | • 1 : alphaScore ← Integer<br>• 2 : bravoScore ← Integer<br>• 3 : totalScore ← Integer |
| TowSetVisible | 1 | 1079 | 1 | • 1 : visible ← Bool |
| TransferGarrisoned | 1 | 769 | 2 | • 1 : FromContainerUnit ← Unit<br>• 2 : ToContainerUnit ← Unit<br>• 3 : GarrisonedSquad (opt.) ← Squad<br>• 4 : GarrisonedSquadList (opt.) ← SquadList |
| Transform | 1 | 172 | 1 | • 1 : NewProtoObject ← ProtoObject<br>• 2 : TransformUnit (opt.) ← Unit<br>• 3 : TransformList (opt.) ← UnitList |
| TransportSquads | 4 | 69 | 1 | • 1 : Player ← Player<br>• 2 : SquadList ← SquadList<br>• 4 : Pickup ← Vector<br>• 5 : Dropoff ← Vector<br>• 6 : NumTransports (opt.) ← Integer |
| TransportSquads | 5 | 69 | 2 | • 1 : Player ← Player<br>• 2 : SquadList ← SquadList<br>• 5 : Dropoff ← Vector |
| TriggerActivate | 1 | 31 | 35701 | • 1 : Trigger ← Trigger |
| TriggerDeactivate | 1 | 32 | 1641 | • 1 : Trigger ← Trigger |
| TugOfWarMarkPlayersAsTrailing | 1 | 1071 | 4 | • 1 : PlayersToFlag ← PlayerList<br>• 2 : BoolTrailing ← Bool |
| UIHideCircleMenu | 1 | 1048 | 2 |  |
| UITogglePowerOverlay | 1 | 726 | 33 | • 1 : ProtoPowerID ← Power<br>• 2 : OnOff ← Bool<br>• 3 : PlayerID ← Player |
| UIUnlock | 1 | 330 | 38 | • 1 : Player ← Player |
| UnitFlagSet | 1 | 319 | 8 | • 1 : Unit (opt.) ← Unit<br>• 2 : UnitList (opt.) ← UnitList<br>• 3 : Squad (opt.) ← Squad<br>• 4 : SquadList (opt.) ← SquadList<br>• 5 : FlagType ← UnitFlag<br>• 6 : FlagValue ← Bool |
| UnitListAdd | 1 | 148 | 113 | → 1 : DestList ← UnitList<br>• 2 : AddUnit (opt.) ← Unit<br>• 3 : AddList (opt.) ← UnitList<br>• 4 : AddMoreList (opt.) ← UnitList<br>→ 5 : ClearExisting ← Bool |
| UnitListDiff | 1 | 335 | 6 | • 1 : ListA ← UnitList<br>• 2 : ListB ← UnitList<br>→ 3 : OnlyInA (opt.) ← UnitList<br>→ 4 : OnlyInB (opt.) ← UnitList<br>→ 5 : InBoth (opt.) ← UnitList |
| UnitListFilter | 1 | 349 | 106 | • 1 : SourceUnitList ← UnitList<br>• 2 : EntityFilterSet ← EntityFilterSet<br>→ 3 : PassedUnitList (opt.) ← UnitList<br>→ 4 : FailedUnitList (opt.) ← UnitList |
| UnitListGetSize | 1 | 146 | 68 | • 1 : UnitList ← UnitList<br>→ 2 : Size ← Integer |
| UnitListPartition | 1 | 308 | 2 | • 1 : SrcUnitList ← UnitList<br>• 2 : PercentToA (opt.) ← Float<br>• 3 : NumToA (opt.) ← Integer<br>→ 4 : UnitListA ← UnitList<br>→ 5 : UnitListB ← UnitList |
| UnitListRemove | 1 | 150 | 123 | • 1 : SourceList ← UnitList<br>• 2 : RemoveUnit (opt.) ← Unit<br>• 3 : RemoveUnitList (opt.) ← UnitList<br>• 4 : RemoveAll ← Bool |
| UnitListShuffle | 1 | 302 | 2 | • 1 : UnitList ← UnitList |
| Unload | 4 | 65 | 4 | • 3 : Squad (opt.) ← Squad<br>• 5 : SquadList (opt.) ← SquadList<br>• 6 : GarrisonedSquad (opt.) ← Squad<br>• 7 : GarrisonedSquadList (opt.) ← SquadList |
| UserMessage | 3 | 164 | 70 | • 1 : PlayerList (opt.) ← PlayerList<br>• 2 : String (opt.) ← String<br>• 3 : MessageIndex ← MessageIndex<br>• 4 : XPos (opt.) ← Float<br>• 5 : YPos (opt.) ← Float<br>• 6 : MessageJustify (opt.) ← MessageJustify<br>• 7 : MessagePoint (opt.) ← MessagePoint<br>• 8 : Alpha (opt.) ← Float/Percent<br>• 9 : Color (opt.) ← Color<br>• 10 : Enabled ← Bool<br>• 11 : Player (opt.) ← Player |
| Work | 3 | 117 | 8 | • 1 : Squad (opt.) ← Squad<br>• 2 : SquadList (opt.) ← SquadList<br>• 3 : TargetUnit (opt.) ← Unit<br>• 4 : TargetLocation (opt.) ← Vector<br>• 5 : TargetSquad (opt.) ← Squad<br>• 6 : AttackMove (opt.) ← Bool<br>• 7 : QueueOrder (opt.) ← Bool |
| Work | 4 | 117 | 378 | • 1 : Squad (opt.) ← Squad<br>• 2 : SquadList (opt.) ← SquadList<br>• 3 : TargetUnit (opt.) ← Unit<br>• 4 : TargetLocation (opt.) ← Vector<br>• 5 : TargetSquad (opt.) ← Squad<br>• 6 : AttackMove (opt.) ← Bool<br>• 7 : QueueOrder (opt.) ← Bool<br>• 8 : DoAbility (opt.) ← Bool |
