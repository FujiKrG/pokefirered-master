#include "global.h"
#include "gflib.h"
#include "random.h"
#include "overworld.h"
#include "constants/maps.h"
#include "load_save.h"
#include "item_menu.h"
#include "tm_case.h"
#include "berry_pouch.h"
#include "clock.h"
#include "quest_log.h"
#include "wild_encounter.h"
#include "event_data.h"
#include "mail.h"
#include "play_time.h"
#include "money.h"
#include "battle_records.h"
#include "pokemon_size_record.h"
#include "pokemon_storage_system.h"
#include "roamer.h"
#include "item.h"
#include "player_pc.h"
#include "berry.h"
#include "easy_chat.h"
#include "union_room_chat.h"
#include "mystery_gift.h"
#include "renewable_hidden_items.h"
#include "trainer_tower.h"
#include "script.h"
#include "berry_powder.h"
#include "pokemon_jump.h"
#include "event_scripts.h"
#include "save.h"
#include "rtc.h"
#include "pokemon.h"
#include "constants/moves.h"
#include "constants/abilities.h"

// this file's functions
static void ResetMiniGamesResults(void);
static void ResetItemFlags(void);
static void ResetDexNav(void);
static void CreateStartingPartyMon(u16 species, u8 nature, u8 abilityNum, u16 heldItem, const u16 *moves, const u8 *evs);

static void CreateStartingPartyMon(u16 species, u8 nature, u8 abilityNum, u16 heldItem, const u16 *moves, const u8 *evs)
{
    static const s32 sEvFields[NUM_STATS] =
        {
            MON_DATA_HP_EV,
            MON_DATA_ATK_EV,
            MON_DATA_DEF_EV,
            MON_DATA_SPEED_EV,
            MON_DATA_SPATK_EV,
            MON_DATA_SPDEF_EV,
    };

    struct Pokemon *mon = &gPlayerParty[gPlayerPartyCount];
    u8 i;
    u8 value;

    CreateMonWithNature(mon, species, RandomUniform(RNG_NONE, 80, 90), 31, nature);

    value = abilityNum;
    SetMonData(mon, MON_DATA_ABILITY_NUM, &value);

    SetMonData(mon, MON_DATA_HELD_ITEM, &heldItem);

    for (i = 0; i < MAX_MON_MOVES; i++)
        SetMonMoveSlot(mon, moves[i], i);

    for (i = 0; i < NUM_STATS; i++)
        SetMonData(mon, sEvFields[i], &evs[i]);

    CalculateMonStats(mon);

    gPlayerPartyCount++;
}

// EWRAM vars
EWRAM_DATA bool8 gDifferentSaveFile = FALSE;

void SetTrainerId(u32 trainerId, u8 *dst)
{
    dst[0] = trainerId;
    dst[1] = trainerId >> 8;
    dst[2] = trainerId >> 16;
    dst[3] = trainerId >> 24;
}

void CopyTrainerId(u8 *dst, u8 *src)
{
    s32 i;
    for (i = 0; i < 4; i++)
        dst[i] = src[i];
}

static void InitPlayerTrainerId(void)
{
    u32 trainerId = (Random() << 0x10) | GetGeneratedTrainerIdLower();
    SetTrainerId(trainerId, gSaveBlock2Ptr->playerTrainerId);
}

static void SetDefaultOptions(void)
{
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_MID;
    gSaveBlock2Ptr->optionsWindowFrameType = 0;
    gSaveBlock2Ptr->optionsSound = OPTIONS_SOUND_MONO;
    gSaveBlock2Ptr->optionsBattleStyle = OPTIONS_BATTLE_STYLE_SHIFT;
    gSaveBlock2Ptr->optionsBattleSceneOff = FALSE;
    gSaveBlock2Ptr->regionMapZoom = FALSE;
    gSaveBlock2Ptr->optionsButtonMode = OPTIONS_BUTTON_MODE_HELP;
}

static void ClearPokedexFlags(void)
{
    memset(&gSaveBlock1Ptr->dexCaught, 0, sizeof(gSaveBlock1Ptr->dexCaught));
    memset(&gSaveBlock1Ptr->dexSeen, 0, sizeof(gSaveBlock1Ptr->dexSeen));
}

static void ClearBattleTower(void)
{
    CpuFill32(0, &gSaveBlock2Ptr->battleTower, sizeof(gSaveBlock2Ptr->battleTower));
}

static void WarpToPlayersRoom(void)
{
    SetWarpDestination(MAP_GROUP(MAP_PALLET_TOWN_PLAYERS_HOUSE_2F), MAP_NUM(MAP_PALLET_TOWN_PLAYERS_HOUSE_2F), -1, 6, 6);
    WarpIntoMap();
}

void Sav2_ClearSetDefault(void)
{
    ClearSav2();
    SetDefaultOptions();
}

void ResetMenuAndMonGlobals(void)
{
    gDifferentSaveFile = FALSE;
    ZeroPlayerPartyMons();
    ZeroEnemyPartyMons();
    ResetBagScrollPositions();
    ResetTMCaseCursorPos();
    BerryPouch_CursorResetToTop();
    ResetQuestLog();
    SeedWildEncounterRng(Random());
    ResetSpecialVars();
}

void NewGameInitData(void)
{
    u8 rivalName[PLAYER_NAME_LENGTH + 1];

    if (gSaveFileStatus == SAVE_STATUS_EMPTY || gSaveFileStatus == SAVE_STATUS_INVALID)
        RtcReset();

    StringCopy(rivalName, gSaveBlock1Ptr->rivalName);
    gDifferentSaveFile = TRUE;
    ZeroPlayerPartyMons();
    ZeroEnemyPartyMons();
    ClearBattleTower();
    ClearSav1();
    ClearSav3();
    ClearMailData();
    gSaveBlock2Ptr->specialSaveWarpFlags = 0;
    gSaveBlock2Ptr->gcnLinkFlags = 0;
    gSaveBlock2Ptr->unkFlag1 = TRUE;
    gSaveBlock2Ptr->unkFlag2 = FALSE;
    InitPlayerTrainerId();
    PlayTimeCounter_Reset();
    ClearPokedexFlags();
    InitEventData();
    FlagSet(FLAG_BADGE01_GET);
    FlagSet(FLAG_BADGE02_GET);
    FlagSet(FLAG_BADGE03_GET);
    FlagSet(FLAG_BADGE04_GET);
    FlagSet(FLAG_BADGE05_GET);
    FlagSet(FLAG_BADGE06_GET);
    FlagSet(FLAG_BADGE07_GET);
    FlagSet(FLAG_BADGE08_GET);
    FlagSet(FLAG_SYS_B_DASH);
    InitTimeBasedEvents(); // remove if wallclock
    ResetFameChecker();
    SetMoney(&gSaveBlock1Ptr->money, 3000);
    ResetGameStats();
    ClearPlayerLinkBattleRecords();
    InitHeracrossSizeRecord();
    InitMagikarpSizeRecord();
    EnableNationalPokedex_RSE();
    gPlayerPartyCount = 0;
    ZeroPlayerPartyMons();
    {
        static const u16 sGreninjaMoves[] = {MOVE_SURF, MOVE_WATERFALL, MOVE_DARK_PULSE, MOVE_WATER_SHURIKEN};
        static const u8 sGreninjaEvs[] = {0, 0, 4, 252, 252, 0};

        static const u16 sAurorusMoves[] = {MOVE_FLASH, MOVE_FREEZE_DRY, MOVE_EARTH_POWER, MOVE_STEALTH_ROCK};
        static const u8 sAurorusEvs[] = {252, 0, 0, 0, 252, 4};

        static const u16 sHelioliskMoves[] = {MOVE_THUNDERBOLT, MOVE_HYPER_VOICE, MOVE_VOLT_SWITCH, MOVE_GRASS_KNOT};
        static const u8 sHelioliskEvs[] = {0, 0, 4, 252, 252, 0};

        static const u16 sCharizardMoves[] = {MOVE_FLY, MOVE_STRENGTH, MOVE_FIRE_BLAST, MOVE_SOLAR_BEAM};
        static const u8 sCharizardEvs[] = {0, 0, 4, 252, 252, 0};

        static const u16 sAegislashMoves[] = {MOVE_CUT, MOVE_ROCK_SMASH, MOVE_KINGS_SHIELD, MOVE_SHADOW_SNEAK};
        static const u8 sAegislashEvs[] = {252, 252, 4, 0, 0, 0};

        static const u16 sSylveonMoves[] = {MOVE_HYPER_VOICE, MOVE_WISH, MOVE_PROTECT, MOVE_HEAL_BELL};
        static const u8 sSylveonEvs[] = {252, 0, 4, 0, 0, 252};

        CreateStartingPartyMon(SPECIES_GRENINJA_BATTLE_BOND, NATURE_TIMID, 0, ITEM_LIFE_ORB, sGreninjaMoves, sGreninjaEvs);
        CreateStartingPartyMon(SPECIES_AURORUS, NATURE_MODEST, 0, ITEM_LEFTOVERS, sAurorusMoves, sAurorusEvs);
        CreateStartingPartyMon(SPECIES_HELIOLISK, NATURE_TIMID, 0, ITEM_CHOICE_SCARF, sHelioliskMoves, sHelioliskEvs);
        CreateStartingPartyMon(SPECIES_CHARIZARD, NATURE_TIMID, 0, ITEM_CHARIZARDITE_Y, sCharizardMoves, sCharizardEvs);
        CreateStartingPartyMon(SPECIES_AEGISLASH, NATURE_ADAMANT, 0, ITEM_WEAKNESS_POLICY, sAegislashMoves, sAegislashEvs);
        CreateStartingPartyMon(SPECIES_SYLVEON, NATURE_CALM, 2, ITEM_LEFTOVERS, sSylveonMoves, sSylveonEvs);
    }
    ResetPokemonStorageSystem();
    DeactivateAllRoamers();
    gSaveBlock1Ptr->registeredItem = ITEM_NONE;
    for (u32 i = 0; i < ARRAY_COUNT(gSaveBlock1Ptr->registeredItems); i++)
        gSaveBlock1Ptr->registeredItems[i] = ITEM_NONE;
    ClearBag();
    AddBagItem(ITEM_SKATE_ROLLER, 1);
    AddBagItem(ITEM_BICYCLE, 1);
    AddBagItem(ITEM_OLD_ROD, 1);
    AddBagItem(ITEM_DOWSING_MACHINE, 1);
    AddBagItem(ITEM_TOWN_MAP, 1);
    AddBagItem(ITEM_MEGA_RING, 1);
    NewGameInitPCItems();
    // ClearEnigmaBerries();
    InitEasyChatPhrases();
    ResetTrainerFanClub();
    UnionRoomChat_InitializeRegisteredTexts();
    ResetMiniGamesResults();
    ClearMysteryGift();
    SetAllRenewableItemFlags();
    WarpToPlayersRoom();
    RunScriptImmediately(EventScript_ResetAllMapFlags);
    StringCopy(gSaveBlock1Ptr->rivalName, rivalName);
    ResetTrainerTowerResults();
    ResetItemFlags();
    ResetDexNav();
}

static void ResetMiniGamesResults(void)
{
    CpuFill16(0, &gSaveBlock2Ptr->berryCrush, sizeof(struct BerryCrush));
    SetBerryPowder(&gSaveBlock2Ptr->berryCrush.berryPowderAmount, 0);
    ResetPokemonJumpRecords();
    CpuFill16(0, &gSaveBlock2Ptr->berryPick, sizeof(struct BerryPickingResults));
}

static void ResetItemFlags(void)
{
#if OW_SHOW_ITEM_DESCRIPTIONS == OW_ITEM_DESCRIPTIONS_FIRST_TIME
    memset(&gSaveBlock3Ptr->itemFlags, 0, sizeof(gSaveBlock3Ptr->itemFlags));
#endif
}

static void ResetDexNav(void)
{
#if USE_DEXNAV_SEARCH_LEVELS == TRUE
    memset(gSaveBlock3Ptr->dexNavSearchLevels, 0, sizeof(gSaveBlock3Ptr->dexNavSearchLevels));
#endif
    gSaveBlock3Ptr->dexNavChain = 0;
}
