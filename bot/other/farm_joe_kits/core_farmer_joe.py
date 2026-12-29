




























from typing import Optional, Sequence

from bot.core_advanced import buy_item as adv_buy_item
from bot.core_advanced import gear_store, rank_up_class, smart_enhance
from bot.core_bots import (buy_item, check_class_rank, equip_class,
                           farming_logger)
from bot.core_dailies import check_dailyv2, dages_scroll_fragment, elders_blood
from bot.daily.lord_of_order import get_loo
from bot.core_farms import blade_of_awe_rep, farm_experience, get_boost
from bot.enhancements.absolution import absolution
from bot.enhancements.anima import anima
from bot.enhancements.forge_cape import forge_cape_enhancement
from bot.enhancements.forge_weapon import forge_weapon_enhancement
from bot.enhancements.forge_helm import forge_helm_enhancement
from bot.enhancements.lacerate import lacerate
from bot.enhancements.pneuma import pneuma
from bot.enhancements.smite import smite
from bot.enhancements.examen import examen
from bot.enhancements.ravenous import unlock as unlock_ravenous
from bot.enhancements.vainglory import vainglory
from bot.enhancements.valiance import main as heroes_valiance
from bot.enhancements.vim import vim
from bot.nation.afdl.enough_doom_for_an_archfiend import afdl
from bot.nation.core_nation import supplies
from bot.nation.various.archfiend import get_archfiend
from bot.nation.vhl.core_vhl import get_vhl
from bot.other.classes.arch_paladin import get_ap
from bot.other.classes.blaze_binder import get_class as get_blaze_binder
from bot.other.classes.blood_sorceress import get_bsorc
from bot.other.classes.cryomancer import get_cryomancer
from bot.other.classes.dragon_shinobi import get_dss
from bot.other.classes.dragonslayer import get_dragonslayer
from bot.other.classes.glacial_berserker import get_gb
from bot.other.classes.northlands_monk import get_nl_monk
from bot.other.classes.shaman import get_shaman
from bot.other.classes.dragonslayer_general import get_ds_general
from bot.other.classes.rep_based.master_ranger import get_mr
from bot.other.classes.scarlet_sorceress import get_ssorc
from bot.other.free_boosts import get_boosts_select
from bot.other.gear_of_awe.cape_of_awe import get_coa
from bot.other.merge_shops.synderes_merge import no_bots_armor
from bot.other.weapons.burning_blade import get_burning_blade
from bot.other.weapons.burning_blade_of_abezeth import get_bboa
from bot.other.weapons.exalted_apotheosis_pre_reqs import pre_reqs as apotheosis_pre_reqs
from bot.dragon_of_time.dragon_of_time import main as get_dot
from bot.story.lordsofchaos.core13loc import complete13loc
from bot.story.mazumi import mazumi_quests
from bot.story.tutorial import badges as tutorial_badges
from core.command import Command
from model.inventory import ItemType
from templates.hunt import hunt_item


RANK_10_CLASS_POINTS = 302_500



SOLO_CLASSES = (
    "King's Echo", "Chaos Avenger", "Void Highlord", "Void Highlord (IoDA)",
    "Legion Revenant", "Dragon of Time", "ArchPaladin", "Lord of Order",
    "Cryomancer", "Dragonslayer General", "Glacial Berserker", "Dragonslayer",
    "DragonSoul Shinobi", "Assassin", "Ninja Warrior", "Classic Ninja", "Ninja",
    "Ninja (Rare)", "Rogue (Rare)", "Rogue", "Healer (Rare)", "Healer",
)
FARM_CLASSES = (
    "Legion Revenant", "ArchMage", "Dragon of Time", "Archfiend", "Blaze Binder",
    "Scarlet Sorceress", "Pyromancer", "Master Ranger", "Mage (Rare)", "Mage",
)
DODGE_CLASSES = (
    "Great Thief", "Yami No Ronin", "Chrono Assassin", "Horc Evader", "Assassin",
    "Ninja Warrior", "Classic Ninja", "Ninja", "Ninja (Rare)", "Rogue (Rare)",
    "Rogue",
)


LEVEL_BRACKETS = (30, 50, 55, 60, 65, 70, 75, 80)


PET_NONE = "None"
PET_HOT_MAMA = "HotMama"
PET_AKRILOTH = "Akriloth"
HOT_MAMA = "Hot Mama"
AKRILOTH_PET = "Akriloth Pet"




BEGINNER_SOLO_EXCEPT = ("Assassin", "Ninja Warrior", "Ninja")
BEGINNER_FARM_EXCEPT = ("Mage", "Mage (rare)")
NINJA_NAMES = ("Assassin", "Ninja Warrior", "Ninja")
MAGE_NAMES = ("Mage (Rare)", "Mage")
ROGUE_NAMES = ("Rogue (Rare)", "Rogue")


CLASSHALLA = "classhalla"
BATTLE_ORACLE_SHOP = 299
ROGUE_SHOP = 172
NINJA_SHOP = 178
NINJA_NAME = "Ninja"
MAGE_SHOP = 174
MAGE_ITEM_ID = 15653
MAGE_SHOP_ITEM_ID = 9845
DEFAULT_WEAPON_PREFIX = "Default"




GET_OUTFIT = False
EQUIP_OUTFIT = False
SELL_STARTER_CLASSES = False
GET_BOOSTS = False
PET_CHOICE = PET_NONE

_last_solo: Optional[str] = None
_last_farm: Optional[str] = None
_last_dodge: Optional[str] = None
_upgrade_hints_shown: set = set()


_reported: set = set()


_class_cache: dict = {}


def _get_class(cmd: Command, class_name: str):





    key = class_name.strip().lower()
    if key in _class_cache:
        return _class_cache[key]
    found = None
    for candidate in list(cmd.bot.player.INVENTORY) + list(cmd.bot.player.BANK):
        if (candidate.s_name.strip().lower() == key
                and candidate.s_es == ItemType.CLASS.value):
            found = candidate
            break
    _class_cache[key] = found
    return found


def _current_class_name(cmd: Command) -> str:

    equipped = cmd.get_equipped_class()
    return getattr(equipped, "s_name", "") or ""


def report_once(cmd: Command, key: str, message: str) -> None:

    if key in _reported:
        return
    _reported.add(key)
    cmd.bot.log(f"[joe] {message}")


def any_rank10(cmd: Command, names: Sequence[str]) -> bool:






    for name in names:
        item = cmd.bot.player.get_item_inventory(name)
        if (item is not None
                and item.s_es == ItemType.CLASS.value
                and item.qty >= RANK_10_CLASS_POINTS):
            return True
    return False


def _is_generic_class(name: Optional[str]) -> bool:
    return not name or name.strip().lower() == "generic" or name == "(Current)"


def _class_owned(cmd: Command, name: str) -> bool:
    return cmd.is_in_inventory_or_bank(name)


def _class_points(cmd: Command, name: str) -> int:
    lowered = name.strip().lower()
    for candidate in list(cmd.bot.player.INVENTORY) + list(cmd.bot.player.BANK):
        if (candidate.s_name.strip().lower() == lowered
                and candidate.s_es == ItemType.CLASS.value):
            return int(candidate.qty or 0)
    return 0


def _settled_class(cmd: Command, name: Optional[str]) -> bool:
    if _is_generic_class(name):
        return True
    return _class_points(cmd, name or "") >= RANK_10_CLASS_POINTS


async def _resolve_class(cmd: Command, current: Optional[str],
                         pool: Sequence[str], slot: str) -> Optional[str]:
    user_choice = not _is_generic_class(current) and _class_owned(cmd, current or "")
    if not user_choice:
        for candidate in pool:
            if await cmd.has_item(candidate):
                return candidate
        return current
    current_name = current or ""
    current_rank = next((i for i, x in enumerate(pool)
                         if x.lower() == current_name.lower()), -1)
    if current_rank > 0:
        better = next((x for x in pool[:current_rank] if _class_owned(cmd, x)), None)
        if better:
            key = f"{slot}:{current_name}>{better}"
            if key not in _upgrade_hints_shown:
                _upgrade_hints_shown.add(key)
                cmd.bot.log(f'{slot} class is set to "{current_name}" in CBO, but you own "{better}". Set the {slot} class to Generic in CBO to let FarmerJoe pick the best class automatically.')
    return current_name


async def rank_if_needed(cmd: Command, class_name: Optional[str],
                         label: str) -> None:
    if not class_name:
        return
    if not await cmd.has_item(class_name):
        cmd.bot.log(f'WARNING: {label} class "{class_name}" not in inventory!')
        return
    if check_class_rank(cmd, class_name) >= 10:
        return
    cmd.bot.log(f"{label} resolved -> {class_name}")
    await rank_up_class(cmd, class_name)


async def set_class(cmd: Command) -> None:
    global _last_solo, _last_farm, _last_dodge
    _class_cache.clear()
    solo = cmd.get_solo_class()
    farm = cmd.get_farm_class()
    dodge = getattr(cmd.bot, "dodgeClass", "") or "Generic"
    resolved_solo = await _resolve_class(cmd, solo, SOLO_CLASSES, "Solo") or solo
    resolved_farm = await _resolve_class(cmd, farm, FARM_CLASSES, "Farm") or farm
    resolved_dodge = await _resolve_class(cmd, dodge, DODGE_CLASSES, "Dodge") or dodge
    if resolved_solo:
        cmd.bot.soloClass = resolved_solo
    if resolved_farm:
        cmd.bot.farmClass = resolved_farm
    cmd.bot.dodgeClass = resolved_dodge
    same = ((_last_solo or "").lower() == (resolved_solo or "").lower()
            and (_last_farm or "").lower() == (resolved_farm or "").lower()
            and (_last_dodge or "").lower() == (resolved_dodge or "").lower())
    if (same and _settled_class(cmd, resolved_solo)
            and _settled_class(cmd, resolved_farm)
            and _settled_class(cmd, resolved_dodge)):
        return
    await rank_if_needed(cmd, resolved_solo, "SoloClass")
    await rank_if_needed(cmd, resolved_farm, "FarmClass")
    await rank_if_needed(cmd, resolved_dodge, "DodgeClass")
    await cmd.sleep(500)
    await equip_class(cmd, solo=True)
    _last_solo = resolved_solo
    _last_farm = resolved_farm
    _last_dodge = resolved_dodge


async def bank_all_unused_classes(cmd: Command) -> None:





    keep = {name.lower() for name in (
        cmd.get_solo_class(), cmd.get_farm_class(),
        getattr(cmd.bot, "dodgeClass", "")) if name}
    to_bank = [item.s_name for item in cmd.bot.player.INVENTORY
               if item.s_es == ItemType.CLASS.value
               and item.s_name.lower() not in keep]
    if to_bank:
        cmd.bot.log(f"Banking unused classes: {', '.join(to_bank)}")
        await cmd.inv_to_bank(to_bank)
    else:
        cmd.bot.log("No unused classes to bank")


async def servers_are_down(cmd: Command) -> None:

    if await cmd.has_item("The Server is Down"):
        return

    farming_logger(cmd, "The Server is Down", 1)
    await set_class(cmd)
    await hunt_item(cmd, "The Server is Down", 1, "undergroundlabb",
                    monster_name="Rabid Server Hamster", is_temp=False)
    await cmd.equip_item("The Server is Down")


async def shirt_and_hat(cmd: Command) -> None:

    farming_logger(cmd, "NO BOTS Armor", 1)
    await no_bots_armor(cmd)
    farming_logger(cmd, "Scarecrow Hat", 1)
    await adv_buy_item(cmd, 16, "Scarecrow Hat", map_name="yulgar")


async def pets(cmd: Command, choice: Optional[str] = None) -> None:














    if PET_CHOICE == PET_NONE:
        return

    if PET_CHOICE == PET_HOT_MAMA and not await cmd.has_item(HOT_MAMA):
        await set_class(cmd)
        await hunt_item(cmd, HOT_MAMA, 1, "battleundere",
                        monster_name="Hot Mama", is_temp=False)
        await cmd.equip_item(HOT_MAMA)

    if PET_CHOICE == PET_AKRILOTH and not await cmd.has_item(AKRILOTH_PET):
        await set_class(cmd)
        await hunt_item(cmd, AKRILOTH_PET, 1, "gravestrike",
                        monster_name="Ultra Akriloth", is_temp=False)
        await cmd.equip_item(AKRILOTH_PET)


async def outfit(cmd: Command) -> None:

    await set_class(cmd)

    await shirt_and_hat(cmd)
    await servers_are_down(cmd)
    await smart_enhance(cmd, _current_class_name(cmd))

    await pets(cmd, PET_CHOICE)

    if EQUIP_OUTFIT:
        for item in ("NO BOTS Armor", "Scarecrow Hat", "The Server is Down",
                     "Hollowborn Reaper's Scythe", PET_CHOICE):
            await cmd.equip_item(item)

    cmd.bot.log("We are farmers, bum ba dum bum bum bum bum")


async def level_1_to_30(cmd: Command) -> None:

    await beginner_items(cmd)
    cmd.bot.log("Class points may be desynced at Rank 9, if you are stuck at "
                "rank 9, please stop the bot & relog if this happens")


def _has_any_owned(cmd: Command, names: Sequence[str]) -> bool:
    return any(cmd.is_in_inventory_or_bank(name) for name in names)


async def _starter_slots(cmd: Command) -> None:






    inventory = cmd.bot.player.INVENTORY

    if not any(i.is_equipped and i.s_es == ItemType.HELM.value for i in inventory):
        await buy_item(cmd, BATTLE_ORACLE_SHOP, "Battle Oracle Hood",
                       map_name=CLASSHALLA)
        await cmd.equip_item("Battle Oracle Hood")

    if not any(i.is_equipped and i.s_es == ItemType.CAPE.value for i in inventory):
        await buy_item(cmd, BATTLE_ORACLE_SHOP, "Battle Oracle Wings",
                       map_name=CLASSHALLA)
        await cmd.equip_item("Battle Oracle Wings")

    for _ in range(12):
        inventory = cmd.bot.player.INVENTORY
        default_weapon = next((i for i in inventory
                               if i.s_name.startswith(DEFAULT_WEAPON_PREFIX)), None)
        if default_weapon is None:
            return
        await buy_item(cmd, BATTLE_ORACLE_SHOP, "Battle Oracle Battlestaff",
                       map_name=CLASSHALLA)
        await cmd.equip_item("Battle Oracle Battlestaff")
        await cmd.sell_item(default_weapon.s_name)
        for _ in range(20):
            if not await cmd.has_item(default_weapon.s_name):
                break
            await cmd.sleep(100)


async def beginner_items(cmd: Command) -> None:









    solo_others = [name for name in SOLO_CLASSES
                   if name not in BEGINNER_SOLO_EXCEPT]
    farm_others = [name for name in FARM_CLASSES
                   if name not in BEGINNER_FARM_EXCEPT]
    has_high_tier = (_has_any_owned(cmd, solo_others)
                     and _has_any_owned(cmd, farm_others))

    ninja = _get_class(cmd, NINJA_NAME)
    mage = _get_class(cmd, "Mage")
    ninja_points = ninja.qty if ninja else 0
    mage_points = mage.qty if mage else 0
    has_both_rank10 = (
        _has_any_owned(cmd, NINJA_NAMES)
        and ninja_points >= RANK_10_CLASS_POINTS
        and _has_any_owned(cmd, MAGE_NAMES)
        and mage_points >= RANK_10_CLASS_POINTS
        and (cmd.get_player().LEVEL or 0) >= 30)

    if has_high_tier or has_both_rank10:
        cmd.bot.log("Acc is lvl 30+, skipping beginner items.")
        return

    cmd.bot.log('As the Acc is still "new", we\'re going todo the tutorial badges')

    await tutorial_badges(cmd)

    await _starter_slots(cmd)

    cmd.bot.log("Starting out acc:\n\tGoals: Ninja class & Mage Class")

    await farm_experience(cmd, 10)

    cmd.bot.log("Getting Started: Beginner Levels/Equipment")

    if not _has_any_owned(cmd, ROGUE_NAMES):
        cmd.bot.log("Getting rogue.. so we can get ninja (there's a 10k hp "
                    "\"boss\" to kill during the \"Hit Job\" quest.)")
        await adv_buy_item(cmd, ROGUE_SHOP, "Rogue", map_name=CLASSHALLA)

    if not _has_any_owned(cmd, NINJA_NAMES):
        cmd.bot.log("Getting starter Dodge class (Ninja)")
        await rank_up_class(cmd, "Rogue")
        await farm_experience(cmd, 25)
        await set_class(cmd)
        await mazumi_quests(cmd)
        await buy_item(cmd, NINJA_SHOP, NINJA_NAME, map_name=CLASSHALLA)

    await set_class(cmd)

    if not _has_any_owned(cmd, MAGE_NAMES):
        cmd.bot.log("Getting Starter Farm class (Mage)")
        await adv_buy_item(cmd, MAGE_SHOP, MAGE_ITEM_ID, map_name=CLASSHALLA,
                           shop_item_id=MAGE_SHOP_ITEM_ID)

    await set_class(cmd)


async def level_30_to_75(cmd: Command) -> None:





    await set_class(cmd)

    if ((cmd.get_player().LEVEL or 0) >= 30
            and await check_dailyv2(cmd, 802, True, True, ("Elders' Blood",))):
        await elders_blood(cmd)
    await dages_scroll_fragment(cmd)

    cmd.bot.log(
        "Joe will handle each level bracket (0-30, 30-50, 50-55, 55-60, 60-65, "
        "65-75, 75-100)\n doing the leveling first, then acquiring classes and "
        "items after\n so its prepared... and hopefully strong enough to handle "
        "the next level bracket.")

    if GET_BOOSTS:
        cmd.bot.log("GetBoosts is TURNED ON - READ THIS MESSAGE\n\nYour "
                    "character will now start FISHING for many HOURS in order "
                    "to GET the BOOSTS that you turned on in script options.")


        await get_boost(cmd, "REP", 10, True)
        await get_boost(cmd, "XP",
                        0 if (cmd.get_player().LEVEL or 0) >= 100 else 10, True)
        await get_boosts_select(cmd, 10, 10, 0)



    has_enhanced_this_bracket = False

    for level in LEVEL_BRACKETS:
        if (cmd.get_player().LEVEL or 0) > 75:
            has_enhanced_this_bracket = True




        if (not has_enhanced_this_bracket
                or any(item.enh_level < (cmd.get_player().LEVEL or 0)
                       for item in cmd.bot.player.INVENTORY)):
            await smart_enhance(cmd, _current_class_name(cmd))
            has_enhanced_this_bracket = True

        await farm_experience(cmd, level)

        handler = LEVEL_HANDLERS.get(level)
        if handler is not None:
            cmd.bot.log(f"Level Handler: {level} bracket")
            await handler(cmd)
            await bank_all_unused_classes(cmd)

        has_enhanced_this_bracket = False


async def level_75_to_100(cmd: Command) -> None:
    cmd.bot.log("Phase 1: Class Preparation - Healer/Dragon of Time for 13 LoC")
    if cmd.is_in_inventory_or_bank(DRAGON_OF_TIME):
        if _class_points(cmd, DRAGON_OF_TIME) < RANK_10_CLASS_POINTS:
            cmd.bot.log("Dragon of Time found but not rank 10 - ranking up")
            await set_class(cmd)
    else:
        healer = "Healer (Rare)" if await cmd.has_item("Healer (Rare)") else "Healer"
        if not (cmd.is_in_inventory_or_bank("Healer")
                or cmd.is_in_inventory_or_bank("Healer (Rare)")):
            cmd.bot.log("No healing class found! Acquiring the `Healer` class to do `Xang` later during the 13LoC story quests ( as healing classes basicly NUKE her....).")
            await adv_buy_item(cmd, HEALER_SHOP, HEALER, map_name=CLASSHALLA)
            await rank_up_class(cmd, healer)
    cmd.bot.log("Phase 2: Chaos Shenanigans - CoA & 13 LoC")
    await get_coa(cmd)
    await cmd.equip_item("Cape of Awe")
    await set_class(cmd)
    await complete13loc(cmd)
    cmd.bot.log("Phase 3: Solo Classes & Weapon - LoO Daily")
    await get_loo(cmd)
    await set_class(cmd)
    rewards = cmd.get_quest_rewards(7156)
    if rewards:
        await cmd.inv_to_bank(rewards)
    additional_classes = ("Northlands Monk", "Shaman")
    getters = (get_nl_monk, get_shaman)
    report_once(cmd, "fsr", "FrostSpiritReaver.GetFSR is not ported.")
    for class_name, getter in zip(additional_classes, getters):
        has_class = cmd.is_in_inventory_or_bank(class_name)
        if not has_class:
            cmd.bot.log(f"{class_name} not owned — attempting acquisition.")
            await set_class(cmd)
            await getter(cmd)
            if not cmd.is_in_inventory_or_bank(class_name):
                cmd.bot.log(f"{class_name} unavailable — skipping.")
                continue
        if not any_rank10(cmd, [class_name]):
            cmd.bot.log(f"Ranking {class_name} to Rank 10.")
            await set_class(cmd)
            await getter(cmd)
    cmd.bot.log("Phase 3: Unlocking Helmet Enhancements")
    cmd.bot.log("Phase 3: Unlocking Weapon Enhancements")
    await forge_weapon_enhancement(cmd)
    report_once(cmd, "praxis", "UnlockForgeEnhancements.Praxis is not ported.")
    cmd.bot.log("Phase 4: Leveling to 80")
    await farm_experience(cmd, 80)
    cmd.bot.log("Phase 4: Celestial Arena QuestLine for Blinding Bright of Awe (BBoA)")
    await set_class(cmd)
    await get_bboa(cmd)
    cmd.bot.log("Phase 4: Unlocking Cape Enhancements")
    await forge_cape_enhancement(cmd)
    await absolution(cmd)
    await vainglory(cmd)
    report_once(cmd, "cape_enh", "UnlockForgeEnhancements.Avarice and Lament are not ported.")
    cmd.bot.log("Phase 4: Acquiring Yami no Ronin (YnR)")
    report_once(cmd, "ynr", "CoreYnR.GetYnR is not ported.")
    cmd.bot.log("Phase 4: Acquiring Dragon of Time")
    await set_class(cmd)
    await get_dot(cmd)
    cmd.bot.log("Phase 4: Final Leveling to 100")
    await set_class(cmd)
    await farm_experience(cmd)
    await set_class(cmd)
    report_once(cmd, "ke", "KingsEcho.GetKE is not ported.")
    cmd.bot.log("Phase 4: Acquiring Hollowborn Reaper's Scythe")
    report_once(cmd, "srm", "ShadowrealmMerge.BuyAllMerge('Hollowborn Reaper\'s Scythe') is not ported.")
    cmd.bot.log("Level 75 to 100 progression complete!")


async def end_game(cmd: Command) -> None:
    if GET_OUTFIT:
        await outfit(cmd)
    await set_class(cmd)
    cmd.bot.log("P5: Preparing for Remaining Enhancements: Heros Valiance, Elysium, Arcanas Concerto, Ravenous, DauntLess")
    await heroes_valiance(cmd)
    if await cmd.has_item("The Divine Will"):
        report_once(cmd, "elysium", "UnlockForgeEnhancements.Elysium is not ported.")
    if await cmd.has_item("Void Highlord") and await cmd.has_item("Roentgenium of Nulgath", 10):
        await unlock_ravenous(cmd)
    cmd.bot.log("P5: Apotheosis prereqs")
    await apotheosis_pre_reqs(cmd)
    cmd.bot.log("P6: Max nation materials via Supplies")
    await supplies(cmd)


async def do_all(cmd: Command) -> None:
    await gear_store(cmd, enh_after=True)

    await level_1_to_30(cmd)
    await level_30_to_75(cmd)
    await level_75_to_100(cmd)
    await end_game(cmd)
    await outfit(cmd)
    await pets(cmd, PET_HOT_MAMA)
    await pets(cmd, PET_AKRILOTH)

    await gear_store(cmd, restore=True, enh_after=True)



MUSEUM_SHOP = 631
AWETHUR_ITEM = "Awethur's Accoutrements"
BLOODTUSK_SHOP = 308
HORC_EVADER = "Horc Evader"



DRAGON_OF_TIME = "Dragon of Time"
HEALER = "Healer"
HEALER_NAMES = ("Healer", "Healer (Rare)")
HEALER_SHOP = 176




AWE_AND_THIRTEEN_LOC_PORTED = True


VOID_HIGHLORD_NAMES = ("Void Highlord", "Void Highlord (IoDA)")


async def _handle_level_30(cmd: Command) -> None:

    if not (await cmd.has_item("Master Ranger")
            and any_rank10(cmd, ["Master Ranger"])):
        if await cmd.has_item("Venom Head"):
            await cmd.sell_item("Venom Head")
        cmd.bot.log("Level 30: Acquiring Master Ranger")
        await set_class(cmd)
        await get_mr(cmd)

    if not (await cmd.has_item("Dragonslayer")
            and any_rank10(cmd, ["Dragonslayer"])):
        cmd.bot.log("Level 30: Acquiring Dragonslayer")
        await set_class(cmd)
        await get_dragonslayer(cmd)

    cmd.bot.log("Level 30: Farming Blade of Awe Rep for enhancements & sword")
    await set_class(cmd)
    await blade_of_awe_rep(cmd)
    await adv_buy_item(cmd, MUSEUM_SHOP, AWETHUR_ITEM, map_name="museum")
    await forge_helm_enhancement(cmd)


async def _handle_level_50(cmd: Command) -> None:

    if not (await cmd.has_item("Scarlet Sorceress")
            and any_rank10(cmd, ["Scarlet Sorceress"])):
        cmd.bot.log("Level 50: Acquiring Scarlet Sorceress")
        await set_class(cmd)
        await get_ssorc(cmd)

    if not (await cmd.has_item("Dragonslayer General")
            and any_rank10(cmd, ["Dragonslayer General"])):
        cmd.bot.log("Level 50: Acquiring Dragonslayer General")
        await set_class(cmd)
        await get_ds_general(cmd)

    cmd.bot.log("Level 50: Acquiring Burning Blade")
    await set_class(cmd)
    await get_burning_blade(cmd)


async def _handle_level_55(cmd: Command) -> None:

    if not (await cmd.has_item("Blaze Binder")
            and any_rank10(cmd, ["Blaze Binder"])):
        cmd.bot.log("Level 55: Acquiring Blaze Binder")
        await set_class(cmd)
        await get_blaze_binder(cmd)

    if not (await cmd.has_item("Cryomancer")
            and any_rank10(cmd, ["Cryomancer"])):
        cmd.bot.log("Level 55: Acquiring Cryomancer")
        await set_class(cmd)
        await get_cryomancer(cmd)


async def _handle_level_60(cmd: Command) -> None:

    if not (await cmd.has_item("DragonSoul Shinobi")
            and any_rank10(cmd, ["DragonSoul Shinobi"])):
        cmd.bot.log("Level 60: Acquiring DragonSoul Shinobi")
        await set_class(cmd)
        await get_dss(cmd)

    await lacerate(cmd)


async def _handle_level_65(cmd: Command) -> None:

    if not (await cmd.has_item("Glacial Berserker")
            and any_rank10(cmd, ["Glacial Berserker"])):
        cmd.bot.log("Level 65: Acquiring Glacial Berserker")
        await set_class(cmd)
        await get_gb(cmd)


async def _handle_level_70(cmd: Command) -> None:

    if not (await cmd.has_item(HORC_EVADER)
            and any_rank10(cmd, [HORC_EVADER])):
        cmd.bot.log("Geting Horc Evader so we can attemp to kill Ultra Chaos "
                    "Alteon during the story to get AP")
        await adv_buy_item(cmd, BLOODTUSK_SHOP, HORC_EVADER, map_name="bloodtusk")
        await set_class(cmd)

    cmd.bot.log("unlocking the easy lvl 70 forge enhs")
    await smite(cmd)
    await vim(cmd)
    await pneuma(cmd)
    await examen(cmd)
    await anima(cmd)

    if not (await cmd.has_item("ArchPaladin")
            and any_rank10(cmd, ["ArchPaladin"])):
        cmd.bot.log("Level 70: Acquiring ArchPaladin")
        await set_class(cmd)
        await get_ap(cmd)


async def _handle_level_75(cmd: Command) -> None:

    if not (await cmd.has_item("Archfiend DoomLord")
            and any_rank10(cmd, ["Archfiend"])):
        cmd.bot.log("Level 75: Acquiring Archfiend DoomLord for 35% more damage "
                    "to any monster, and gives 25% more class points, XP, gold, "
                    "and rep when equipped")
        await set_class(cmd)
        await afdl(cmd)

    if not (await cmd.has_item("Archfiend")
            and any_rank10(cmd, ["Archfiend"])):
        cmd.bot.log("Level 75: Acquiring Archfiend")
        await set_class(cmd)
        await get_archfiend(cmd)


async def _handle_level_80(cmd: Command) -> None:






    if await cmd.has_any_item(list(VOID_HIGHLORD_NAMES)):
        cmd.bot.log("Dragon of Time found but not rank 10 - ranking up")
        await set_class(cmd)
        return

    cmd.bot.log("Bracket level [80]; Attemping to aquire VHL (Elders' bloods are "
                "a daily, this will take a total of 17 days ( minus your current "
                "roents/elders' quantity))")
    await get_vhl(cmd)



LEVEL_HANDLERS = {
    30: _handle_level_30,
    50: _handle_level_50,
    55: _handle_level_55,
    60: _handle_level_60,
    65: _handle_level_65,
    70: _handle_level_70,
    75: _handle_level_75,
    80: _handle_level_80,
}


DOT_ENH_ITEMS = (
    "ShadowStalker of Time", "ShadowWeaver of Time", "ShadowWalker of Time",
    "Infinity Knight", "Interstellar Knight", "Void Highlord (IoDA)",
    "Void Highlord", "Dragon of Time", "Timeless Dark Caster",
    "Frostval Barbarian", "Blaze Binder", "DeathKnight", "DragonSoul Shinobi",
    "Shadow Dragon Shinobi", "Legion Revenant",
)


async def dmg_over_time_enh(cmd: Command) -> None:
    for item in DOT_ENH_ITEMS:
        if cmd.is_in_inventory_or_bank(item):
            await smart_enhance(cmd, item)
            break
