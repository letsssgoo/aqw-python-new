"""``CoreAOR`` -- Age of Ruin, termina temple through Forge Citrinitas.

Port of ``Story/AgeOfRuin/CoreAOR.cs`` including the ``seaVoice`` and
``coldThunder`` branches and all regions in ``DoAll``.
"""
import asyncio
import random

from core.command import Command
from core.bot import CustomError
from model.inventory import ScrollType
from bot.core_advanced import buy_item, gear_store
from bot.core_bots import (dynamic_quant, equip_class, hunt_monster_quest,
                           hunt_monster_quest_single, kill_by_map_id,
                           parse_message)
from bot.core_story import kill_quest, map_item_quest
from bot.story.shadows_of_war.core_sow import mana_cradle
from templates.hunt import hunt_item

TERMINA_TEMPLE_MAP = "terminatemple"

#: The gate quest depends on the option flags, exactly as the source writes it.
TERMINA_TEMPLE_LAST_DEFAULT = 10438
TERMINA_TEMPLE_LAST_SEAVOICE = 9351
TERMINA_TEMPLE_LAST_COLDTHUNDER = 9851
#: The last quest the default branch actually turns in.  10438 is the
#: reference's sentinel but it is not one of the quests this function completes,
#: so on an account that only finished 9213/9214 the region would be walked
#: again on every run; either id means "region done".
TERMINA_TEMPLE_DONE_DEFAULT = 9214

#: ``(quest, [(map item id, qty)], (item, monster, qty))`` for the two quests the
#: source writes out by hand.
TERMINA_TEMPLE_HANDS = (
    (9213, ((11625, 1), (11626, 1), (11627, 1)),
     ("Defender Trained", "Termina Defender", 7)),
    (9214, ((11628, 1), (11629, 1), (11630, 1)),
     ("Guard Fought", "Clandestine Guard", 7)),
)

#: The rest of the region, as plain map-item quests.
TERMINA_TEMPLE_STEPS = (
    (9351, (12050, 12051), 1),
    (9851, (13541, 13542), 1),
)
SEAVOICE_GATE = 9348


def termina_temple_last(sea_voice: bool = False,
                        cold_thunder: bool = False) -> int:
    """The quest that closes this region for the given option flags."""
    if cold_thunder:
        return TERMINA_TEMPLE_LAST_COLDTHUNDER
    if sea_voice:
        return TERMINA_TEMPLE_LAST_SEAVOICE
    return TERMINA_TEMPLE_LAST_DEFAULT


async def termina_temple(cmd: Command, sea_voice: bool = False,
                         cold_thunder: bool = False) -> None:
    """``CoreAOR.TerminaTemple``: quests 9213-9214, then 9351/9851 by option.

    Args:
        cmd (Command): Facade to act through.
        sea_voice (bool): The reference's ``seaVoice`` option; runs the
            ``SeaVoice`` region before 9351.
        cold_thunder (bool): The reference's ``coldThunder`` option; runs the
            ColdThunder region before 9851.

    The 9213 pass keeps the source's map reset (leave to ``whitemap-100000`` and
    come back) because, as its own log line says, the mobs there can bug out and
    become unattackable.
    """
    if await cmd.is_completed_before(termina_temple_last(sea_voice, cold_thunder)):
        return
    if not sea_voice and not cold_thunder and \
            await cmd.is_completed_before(TERMINA_TEMPLE_DONE_DEFAULT):
        return

    await mana_cradle(cmd)

    # Familiar Faces (9213)
    if not await cmd.is_completed_before(9213):
        if await cmd.ensure_accept_quest(9213) is False:
            raise CustomError("quest 9213 could not be accepted")
        await cmd.join_map(TERMINA_TEMPLE_MAP)
        for item_id, qty in TERMINA_TEMPLE_HANDS[0][1]:
            await cmd.get_map_item(item_id, qty)
        cmd.bot.log("resetting map data ( mobs can bug out and become "
                    "unattackable)")
        await cmd.join_map("whitemap", 100000)
        await cmd.join_map(TERMINA_TEMPLE_MAP)
        item, monster, qty = TERMINA_TEMPLE_HANDS[0][2]
        await hunt_item(cmd, item, qty, TERMINA_TEMPLE_MAP, monster_name=monster)
        if await cmd.ensure_turn_in_quest(9213) is False:
            raise CustomError("quest 9213 could not be turned in")

    # Loaded Resume (9214)
    if not await cmd.is_completed_before(9214):
        if await cmd.ensure_accept_quest(9214) is False:
            raise CustomError("quest 9214 could not be accepted")
        await cmd.join_map(TERMINA_TEMPLE_MAP)
        for item_id, qty in TERMINA_TEMPLE_HANDS[1][1]:
            await cmd.get_map_item(item_id, qty)
        item, monster, qty = TERMINA_TEMPLE_HANDS[1][2]
        await hunt_item(cmd, item, qty, TERMINA_TEMPLE_MAP, monster_name=monster)
        if await cmd.ensure_turn_in_quest(9214) is False:
            raise CustomError("quest 9214 could not be turned in")

    if not sea_voice and not cold_thunder:
        return

    # The source's own condition: SeaVoice when asked for, or when the quest it
    # gates is still unfinished.
    if sea_voice or (cold_thunder
                     and not await cmd.is_completed_before(SEAVOICE_GATE)):
        await _sea_voice_story(cmd)

    # Mopping Up (9351)
    await map_item_quest(cmd, 9351, TERMINA_TEMPLE_MAP, (12050, 12051), 1)

    if sea_voice and not cold_thunder:
        return

    if cold_thunder:
        await _cold_thunder_story(cmd)

    # Tell-Tale Heart (9851)
    await map_item_quest(cmd, 9851, TERMINA_TEMPLE_MAP, (13541, 13542), 1)


async def main(cmd: Command):
    await termina_temple(cmd)


ASHRAY_LAST = 9234
ASHRAY_MAP = "ashray"

#: ``AshrayVillage``'s hand-written quests: ``{quest: ([(map item, qty)], hunts)}``.
ASHRAY_HANDS = {
    9226: (((11663, 1), (11664, 1)),
           (("Fisherman's Trident", "Ashray Fisherman", 4),)),
    9228: (((11665, 1),), (("Elemental Cleared", "Stagnant Water", 8),)),
    9229: (((11666, 1),), (("Fisherman Repelled", "Ashray Fisherman", 8),)),
    9231: (((11667, 1),), (("Excorsized Eel", "Ghostly Eel", 8),)),
    9232: (((11668, 1),), (("Water Samples", "Stagnant Water", 3),)),
}


async def ashray_village(cmd: Command, sea_voice: bool = False,
                         cold_thunder: bool = False) -> None:
    """``CoreAOR.AshrayVillage``: quests 9225-9234 in /ashray."""
    if await cmd.is_completed_before(ASHRAY_LAST):
        return

    await termina_temple(cmd, sea_voice, cold_thunder)

    async def hand(quest_id: int) -> None:
        if await cmd.is_completed_before(quest_id):
            return
        map_items, hunts = ASHRAY_HANDS[quest_id]
        if await cmd.ensure_accept_quest(quest_id) is False:
            raise CustomError(f"quest {quest_id} could not be accepted")
        await cmd.join_map(ASHRAY_MAP)
        for item_id, qty in map_items:
            await cmd.get_map_item(item_id, qty)
        for item, monster, qty in hunts:
            await hunt_item(cmd, item, qty, ASHRAY_MAP, monster_name=monster)
        if await cmd.ensure_turn_in_quest(quest_id) is False:
            raise CustomError(f"quest {quest_id} could not be turned in")

    await kill_quest(cmd, 9225, ASHRAY_MAP, "Kitefin Shark Bait")
    await hand(9226)
    await kill_quest(cmd, 9227, ASHRAY_MAP, "Ghostly Eel")
    await hand(9228)
    await hand(9229)
    await kill_quest(cmd, 9230, ASHRAY_MAP, "Kitefin Shark Bait")
    await hand(9231)
    await hand(9232)
    await map_item_quest(cmd, 9233, ASHRAY_MAP, (11669, 11670), 1)
    await kill_quest(cmd, ASHRAY_LAST, ASHRAY_MAP, "Seafoam Elemental")


SUNLIGHT_LAST = 9251
SUNLIGHT_MAP = "sunlightzone"

#: ``SunlightZone``'s hand-written quests: ``{quest: ([(map item, qty)], hunts)}``.
SUNLIGHT_HANDS = {
    9244: (((11705, 1), (11706, 1)), (("Mopped Water", "Blighted Water", 6),)),
    9245: (((11707, 3),), (("Jelly Filling", "Spectral Jellyfish", 6),)),
    9246: ((), (("Stinging Tentacles", "Spectral Jellyfish", 6),
               ("Grainy Water", "Blighted Water", 6))),
    9248: (((11711, 1),), (("Astravian Dispelled", "Astravian Illusion", 10),)),
    9249: (((11712, 5),), (("Infernal Dispelled", "Infernal Illusion", 10),)),
    9250: (((11713, 1),), (("Seraph Dispelled", "Seraphic Illusion", 10),)),
}


async def sunlight_zone(cmd: Command, sea_voice: bool = False,
                        cold_thunder: bool = False) -> None:
    """``CoreAOR.SunlightZone``: quests 9242-9251 in /sunlightzone."""
    if await cmd.is_completed_before(SUNLIGHT_LAST):
        return

    await ashray_village(cmd, sea_voice, cold_thunder)

    async def hand(quest_id: int) -> None:
        if await cmd.is_completed_before(quest_id):
            return
        map_items, hunts = SUNLIGHT_HANDS[quest_id]
        if await cmd.ensure_accept_quest(quest_id) is False:
            raise CustomError(f"quest {quest_id} could not be accepted")
        await cmd.join_map(SUNLIGHT_MAP)
        for item_id, qty in map_items:
            await cmd.get_map_item(item_id, qty)
        for item, monster, qty in hunts:
            await hunt_item(cmd, item, qty, SUNLIGHT_MAP, monster_name=monster)
        if await cmd.ensure_turn_in_quest(quest_id) is False:
            raise CustomError(f"quest {quest_id} could not be turned in")

    await kill_quest(cmd, 9242, SUNLIGHT_MAP, "Blighted Water")
    await kill_quest(cmd, 9243, SUNLIGHT_MAP, "Spectral Jellyfish")
    await hand(9244)
    await hand(9245)
    await hand(9246)
    await map_item_quest(cmd, 9247, SUNLIGHT_MAP, (11708, 11709, 11710), 1)
    await hand(9248)
    await hand(9249)
    await hand(9250)
    await kill_quest(cmd, SUNLIGHT_LAST, SUNLIGHT_MAP, "Marine Snow")


TWILIGHT_LAST = 9268
TWILIGHT_MAP = "twilightzone"

#: ``TwilightZone``'s hand-written quests: ``{quest: ([(map item, qty)], hunts)}``.
TWILIGHT_HANDS = {
    9261: ((), (("Louse Antennae", "Whale Louse", 6),
               ("Lamprey Tooth", "Polymelia Lamprey", 6))),
    9266: ((), (("Spirit Restrained", "Decay Spirit", 7),
               ("Guardian Restrained", "Ice Guardian", 7))),
    9267: ((), (("Leviathan Fought", "Leviathan", 1),)),
}


async def twilight_zone(cmd: Command, sea_voice: bool = False,
                        cold_thunder: bool = False) -> None:
    """``CoreAOR.TwilightZone``: quests 9258-9268 in /twilightzone.

    This is the region the ``TwilightZoneMerge`` shop calls, and the map its
    ``/twilightzone`` merge lives in.  The source splits 9260 into two map-item
    calls; they are one call here, because this port turns each call in and the
    first one would then be refused for missing the second item.  9267 is fought
    in the solo class.
    """
    if await cmd.is_completed_before(TWILIGHT_LAST):
        return

    await sunlight_zone(cmd, sea_voice, cold_thunder)

    async def hand(quest_id: int) -> None:
        if await cmd.is_completed_before(quest_id):
            return
        map_items, hunts = TWILIGHT_HANDS[quest_id]
        if quest_id == 9267:
            await equip_class(cmd, solo=True)
        if await cmd.ensure_accept_quest(quest_id) is False:
            raise CustomError(f"quest {quest_id} could not be accepted")
        await cmd.join_map(TWILIGHT_MAP)
        for item_id, qty in map_items:
            await cmd.get_map_item(item_id, qty)
        for item, monster, qty in hunts:
            await hunt_item(cmd, item, qty, TWILIGHT_MAP, monster_name=monster)
        if await cmd.ensure_turn_in_quest(quest_id) is False:
            raise CustomError(f"quest {quest_id} could not be turned in")

    await kill_quest(cmd, 9258, TWILIGHT_MAP, "Whale Louse")
    await kill_quest(cmd, 9259, TWILIGHT_MAP, "Polymelia Lamprey")
    await map_item_quest(cmd, 9260, TWILIGHT_MAP, ((11749, 1), (11750, 4)))
    await hand(9261)
    await map_item_quest(cmd, 9262, TWILIGHT_MAP, (11751, 11752), 1)
    await kill_quest(cmd, 9263, TWILIGHT_MAP, "Decay Spirit")
    await kill_quest(cmd, 9264, TWILIGHT_MAP, "Ice Guardian")
    await map_item_quest(cmd, 9265, TWILIGHT_MAP, (11753, 11754, 11755), 1)
    await hand(9266)
    await hand(9267)
    await map_item_quest(cmd, TWILIGHT_LAST, TWILIGHT_MAP, 11756, 1)


YULGAR_ARIA_LAST = 9274

#: ``YulgarAria``'s hand-written quests: ``{quest: (map, hunts, solo)}``.
YULGAR_HANDS = {
    9272: ("sunlightzone", (("Infernal Dispersed", "Infernal Illusion", 4),
                           ("Astravian Dispersed", "Astravian Illusion", 4)),
           False),
    9274: ("twilightzone", (("Leviathan's Tendril", "Leviathan", 3),), True),
}


async def yulgar_aria(cmd: Command, sea_voice: bool = False,
                      cold_thunder: bool = False) -> None:
    """``CoreAOR.YulgarAria``: quests 9270-9274 across two zones.

    Its quests hop between /twilightzone and /sunlightzone; the map is per step,
    as the source has it.  9274 is fought in the solo class, which the source
    sets *before* accepting the quest.
    """
    if await cmd.is_completed_before(YULGAR_ARIA_LAST):
        return

    await twilight_zone(cmd, sea_voice, cold_thunder)

    async def hand(quest_id: int) -> None:
        if await cmd.is_completed_before(quest_id):
            return
        map_name, hunts, solo = YULGAR_HANDS[quest_id]
        if solo:
            await equip_class(cmd, solo=True)
        if await cmd.ensure_accept_quest(quest_id) is False:
            raise CustomError(f"quest {quest_id} could not be accepted")
        for item, monster, qty in hunts:
            await hunt_item(cmd, item, qty, map_name, monster_name=monster)
        if await cmd.ensure_turn_in_quest(quest_id) is False:
            raise CustomError(f"quest {quest_id} could not be turned in")

    await kill_quest(cmd, 9270, "twilightzone", "Polymelia Lamprey")
    await kill_quest(cmd, 9271, "sunlightzone", "Blighted Water")
    await hand(9272)
    await kill_quest(cmd, 9273, "sunlightzone", "Marine Snow")
    await hand(9274)


MIDNIGHT_LAST = 9301
MIDNIGHT_MAP = "midnightzone"

#: ``MidnightZone``'s hand-written quests: ``{quest: ([(map item, qty)], hunts)}``.
MIDNIGHT_HANDS = {
    9293: (((11845, 1),), (("Lamprey Limb", "Polymelia Lamprey", 8),)),
    9294: ((), (("Slayer Subdued", "Vowed Shadowslayer", 8),
               ("Key Card", "Vowed Shadowslayer", 1))),
    9295: (((11846, 1),), (("Prisoner Subdued", "Undead Prisoner", 10),)),
    9296: (((11847, 1),), (("Bone Sample", "Undead Prisoner", 6),
                          ("Slayer's Written Vow", "Vowed Shadowslayer", 6))),
    9297: (((11848, 3),), (("Viscera Sample", "Shadow Viscera", 6),)),
    9299: ((), (("Shadow Captured", "Shadow Viscera", 7),
               ("Wraith Appeased", "Venerated Wraith", 7))),
}
#: The boss the source fights in its solo class.
MIDNIGHT_BOSS = ("Sparagmos A.I. Defeated", "Sparagmos")


async def midnight_zone(cmd: Command, sea_voice: bool = False,
                        cold_thunder: bool = False) -> None:
    """``CoreAOR.MidnightZone``: quests 9292-9301 in /midnightzone.

    The source's lead-in is ``TwilightZone`` -- not ``YulgarAria``, the region
    before it -- so that is what this calls too.
    """
    if await cmd.is_completed_before(MIDNIGHT_LAST):
        return

    await twilight_zone(cmd, sea_voice, cold_thunder)

    async def hand(quest_id: int) -> None:
        if await cmd.is_completed_before(quest_id):
            return
        map_items, hunts = MIDNIGHT_HANDS[quest_id]
        if await cmd.ensure_accept_quest(quest_id) is False:
            raise CustomError(f"quest {quest_id} could not be accepted")
        await cmd.join_map(MIDNIGHT_MAP)
        for item_id, qty in map_items:
            await cmd.get_map_item(item_id, qty)
        for item, monster, qty in hunts:
            await hunt_item(cmd, item, qty, MIDNIGHT_MAP, monster_name=monster)
        if await cmd.ensure_turn_in_quest(quest_id) is False:
            raise CustomError(f"quest {quest_id} could not be turned in")

    await map_item_quest(cmd, 9292, MIDNIGHT_MAP, (11842, 11843, 11844), 1)
    await hand(9293)
    await hand(9294)
    await hand(9295)
    await hand(9296)
    await hand(9297)
    await kill_quest(cmd, 9298, MIDNIGHT_MAP, "Venerated Wraith")
    await hand(9299)
    await map_item_quest(cmd, 9300, MIDNIGHT_MAP, ((11849, 4), (11850, 1)))

    await equip_class(cmd, solo=True)
    if await cmd.ensure_accept_quest(MIDNIGHT_LAST) is False:
        raise CustomError(f"quest {MIDNIGHT_LAST} could not be accepted")
    await hunt_item(cmd, MIDNIGHT_BOSS[0], 1, MIDNIGHT_MAP,
                    monster_name=MIDNIGHT_BOSS[1])
    if await cmd.ensure_turn_in_quest(MIDNIGHT_LAST) is False:
        raise CustomError(f"quest {MIDNIGHT_LAST} could not be turned in")


ABYSSAL_LAST = 9315
ABYSSAL_MAP = "abyssalzone"

#: ``AbyssalZone``'s hand-written quests, by quest id: ``(map items, hunts,
#: solo)``.  They are *interleaved* with plain calls in the source, so the order
#: lives in :func:`abyssal_zone` rather than in this table.
ABYSSAL_HANDS = {
    9306: (((11914, 1),), (("Shark Fin", "Kitefin Shark Bait", 8),), False),
    9309: (((11895, 3),), (("Shadow Sample", "Shadow Viscera", 7),), False),
    9310: ((), (("Shadow Organs", "Shadow Viscera", 6),
                ("Decayed Elemental Gem", "Blighted Water", 6)), False),
    9311: (((11896, 1),), (("Foamy Residue", "Foam Scavenger", 10),), False),
    9314: (((11899, 1),), (("Necro Wax", "Necro Adipocere", 3),
                            ("Scavenger Tentacle", "Foam Scavenger", 7)), False),
    9315: ((), (("The Ashray Vanquished", "The Ashray", 1),), True),
}


async def abyssal_zone(cmd: Command, sea_voice: bool = False,
                       cold_thunder: bool = False) -> None:
    """``CoreAOR.AbyssalZone``: quests 9306-9315 in /abyssalzone.

    The hand-written quests are interleaved with plain ones in the source -- 9307
    and 9312 each take two ``MapItemQuest`` calls for one quest -- so this walks
    the order explicitly.  9315 is fought in the solo class.
    """
    if await cmd.is_completed_before(ABYSSAL_LAST):
        return

    await midnight_zone(cmd, sea_voice, cold_thunder)

    async def hand(quest_id: int) -> None:
        if await cmd.is_completed_before(quest_id):
            return
        map_items, hunts, solo = ABYSSAL_HANDS[quest_id]
        if solo:
            await equip_class(cmd, solo=True)
        if await cmd.ensure_accept_quest(quest_id) is False:
            raise CustomError(f"quest {quest_id} could not be accepted")
        await cmd.join_map(ABYSSAL_MAP)
        for item_id, qty in map_items:
            await cmd.get_map_item(item_id, qty)
        for item, monster, qty in hunts:
            await hunt_item(cmd, item, qty, ABYSSAL_MAP, monster_name=monster)
        if await cmd.ensure_turn_in_quest(quest_id) is False:
            raise CustomError(f"quest {quest_id} could not be turned in")

    await hand(9306)
    await map_item_quest(cmd, 9307, ABYSSAL_MAP, ((11893, 6), (11894, 1)))
    await kill_quest(cmd, 9308, ABYSSAL_MAP, "Blighted Water")
    await hand(9309)
    await hand(9310)
    await hand(9311)
    await map_item_quest(cmd, 9312, ABYSSAL_MAP, ((11897, 6), (11898, 1)))
    await kill_quest(cmd, 9313, ABYSSAL_MAP, "Necro Adipocere")
    await hand(9314)
    await hand(9315)


DEEPWATER_LAST = 9338
DEEPWATER_MAP = "trenchobserve"

#: ``DeepWater``'s hand-written quests, by quest id: ``(map items, hunts, solo)``.
#: Interleaved with plain calls, so the order lives in :func:`deep_water`.
DEEPWATER_HANDS = {
    9329: (((11975, 1),), (("Wraith I.D Card", "Venerated Wraith", 8),), False),
    9330: (((11976, 1),), (("Turret Screws", "Seabase Turret", 8),), False),
    9333: (((11978, 4),), (("Turret Disarmed", "Seabase Turret", 6),), False),
    9337: (((11982, 1),), (("Waxen Limb", "Necro Adipocere", 3),
                            ("Spirit Stinger", "Sea Spirit", 7)), False),
    9338: ((), (("Lady Noelle Defeated", "Lady Noelle", 1),), True),
}
#: The one step the source guards with its own flag: with ``panopticonMerge`` on,
#: the region stops after 9332.
DEEPWATER_EARLY_STOP = 9332


async def deep_water(cmd: Command, panopticon_merge: bool = False,
                     sea_voice: bool = False,
                     cold_thunder: bool = False) -> None:
    """``CoreAOR.DeepWater``: quests 9329-9338 in /trenchobserve.

    Args:
        cmd (Command): Facade to act through.
        panopticon_merge (bool): The reference's ``panopticonMerge`` option; on,
            the region returns after 9332.
        sea_voice (bool): Passed to :func:`abyssal_zone`.
        cold_thunder (bool): Passed to :func:`abyssal_zone`.
    """
    if await cmd.is_completed_before(DEEPWATER_LAST):
        return

    await abyssal_zone(cmd, sea_voice, cold_thunder)

    async def hand(quest_id: int) -> None:
        if await cmd.is_completed_before(quest_id):
            return
        map_items, hunts, solo = DEEPWATER_HANDS[quest_id]
        if solo:
            await equip_class(cmd, solo=True)
        if await cmd.ensure_accept_quest(quest_id) is False:
            raise CustomError(f"quest {quest_id} could not be accepted")
        await cmd.join_map(DEEPWATER_MAP)
        for item_id, qty in map_items:
            await cmd.get_map_item(item_id, qty)
        for item, monster, qty in hunts:
            await hunt_item(cmd, item, qty, DEEPWATER_MAP, monster_name=monster)
        if await cmd.ensure_turn_in_quest(quest_id) is False:
            raise CustomError(f"quest {quest_id} could not be turned in")

    await hand(9329)
    await hand(9330)
    await map_item_quest(cmd, 9331, DEEPWATER_MAP, 11977, 4)
    await kill_quest(cmd, DEEPWATER_EARLY_STOP, DEEPWATER_MAP, "Venerated Wraith")
    if panopticon_merge:
        return

    await hand(9333)
    await map_item_quest(cmd, 9334, DEEPWATER_MAP,
                         ((11979, 1), (11981, 1), (11980, 2)))
    await kill_quest(cmd, 9335, DEEPWATER_MAP, "Sea Spirit")
    await kill_quest(cmd, 9336, DEEPWATER_MAP, "Necro Adipocere")
    await hand(9337)
    await hand(DEEPWATER_LAST)


SEAVOICE_LAST = 9348
SEAVOICE_MAP = "seavoice"
#: The Vigil shop and item the fight needs, as ``KillThing`` hard-codes them.
VIGIL_SHOP = 2320
VIGIL_SHOP_ITEM_ID = 12023
VIGIL = "Vigil"
#: Inventory id of the Vigil: a potion, so it is equipped through ``geia``
#: (``equip_scroll``) and used with the item packet, not as a class skill.
VIGIL_ITEM_ID = 78994
VIGIL_QTY = 1000
#: ``KillThing``'s fight parameters for this region.
KILL_THING_ITEM = "Voice in the Sea Defeated"
KILL_THING_CELL, KILL_THING_PAD = "r2", "Left"
#: The aura the boss applies, and the item slot that cleanses it.
OXIDIZE = "Oxidize"
CLEANSE_SLOT = 5


def _has_aura(cmd: Command, name: str) -> bool:
    """Whether the player carries an aura called ``name``.

    ``player.AURAS`` is what the dashboard reads, so the field is there; its
    entries are model objects (with ``name``) in some builds and plain dicts in
    others, and both shapes are accepted rather than guessing.
    """
    for aura in getattr(cmd.bot.player, "AURAS", []) or []:
        if isinstance(aura, dict):
            aura_name = str(aura.get("name", ""))
        else:
            aura_name = str(getattr(aura, "name", ""))
        if aura_name.lower() != name.lower():
            continue
        # An aura that has run out is not there any more, and the Vigil only
        # lasts 6 s: trusting a stale entry would skip the cleanse and kill the
        # fight.  Dict entries (other builds) carry no expiry and are trusted.
        is_expired = getattr(aura, "is_expired", None)
        if callable(is_expired) and is_expired():
            continue
        return True
    return False


def _item_slot_tgt(cmd: Command) -> str:
    """The server's ``tgt`` for the potion slot, or ``""`` when there is none.

    Slot 5 only exists once ``sAct``/``seia`` has described it; an equipped
    potion is confirmed by ``seia`` filling this in.
    """
    skills = getattr(cmd.bot.player, "SKILLS", []) or []
    return skills[5].get("tgt", "") if len(skills) > 5 else ""


async def kill_thing(cmd: Command, map_name: str, item: str, item_used: int,
                     quant: int = 1, is_temp: bool = False) -> None:
    """``CoreAOR.KillThing``: the Vigil fight that a boss mechanic needs.

    This is not a plain hunt.  The boss applies the ``Oxidize`` aura and only the
    equipped Vigil cleanses it.  The Vigil is a *potion*: it sits in item slot 5,
    is used with ``i1>p:<charId>%78994%`` and is consumed one per cast -- which
    is why the reference buys a thousand, equips one, holds cell ``r2/Left`` and
    drives the skills itself instead of using its usual combat loop.

    Where this engine cannot follow, it says so: ``SetSpawnPoint()`` is not
    ported (a stopped decision -- it only changes where you come back after a
    death), and there is no ``Skills.Stop()/Resume()`` pair because the skills
    here are cast by this loop alone.

    Args:
        cmd (Command): Facade to act through.
        map_name (str): Map the fight is in.
        item (str): What the fight drops (a temp item, hence ``is_temp``).
        item_used (int): Item id to equip -- the Vigil.
        quant (int): How many of ``item``.
        is_temp (bool): Whether ``item`` lands in the temp bag.
    """
    await cmd.join_map(map_name)
    await buy_item(cmd, VIGIL_SHOP, VIGIL, VIGIL_QTY, map_name=map_name,
                   shop_item_id=VIGIL_SHOP_ITEM_ID)

    held = cmd.bot.player.get_item_inventory_by_id(item_used)
    if held is not None and getattr(held, "item_name", ""):
        # A potion is equipped with `geia` (slot, sMeta, item id) -- `equipItem`
        # does not fill the potion slot, and `equip_scroll` is what records the
        # id that slot 5 then uses.  The server answers with a `seia` push;
        # clearing `tgt` first makes that answer observable, so a rejected equip
        # is reported instead of quietly sending `i1>p:` for an item that is
        # not really in the slot.
        skills = cmd.bot.player.SKILLS
        if len(skills) > 5:
            skills[5]["tgt"] = ""
        await cmd.equip_scroll(held.item_name, ScrollType.POTION)
        for _ in range(4):
            if _item_slot_tgt(cmd):
                break
            await cmd.sleep(500)
        if not _item_slot_tgt(cmd):
            cmd.bot.log("[aor] the server never confirmed the potion slot "
                        f"(no seia for item {item_used}); the Oxidize cleanse "
                        "will not fire.")
        else:
            cmd.bot.log(f"{item_used} [Vigil] equipped")
    else:
        cmd.bot.log(f"[aor] item id {item_used} (the Vigil) is not in the "
                    f"inventory; the fight will go badly without it.")

    while cmd.is_still_connected() and cmd.is_not_in_cell(KILL_THING_CELL):
        await cmd.jump_cell(KILL_THING_CELL, KILL_THING_PAD)
        await cmd.sleep(500)

    while cmd.is_still_connected() and not await cmd.has_item(item, quant,
                                                              isTemp=is_temp):
        if not cmd.is_player_alive():
            while cmd.is_still_connected() and not cmd.is_player_alive():
                await cmd.sleep(500)
            continue
        if cmd.is_not_in_cell(KILL_THING_CELL):
            await cmd.jump_cell(KILL_THING_CELL, KILL_THING_PAD)
        if _has_aura(cmd, OXIDIZE) and not _has_aura(cmd, VIGIL):
            await cmd.use_skill(CLEANSE_SLOT, "*")
        await cmd.use_next_skill([0, 1, 2, 3, 4], "*")
        await cmd.sleep(200)

    cmd.bot.log(f"KillThing completed for {item} ({quant}).")


async def sea_voice(cmd: Command) -> None:
    """``CoreAOR.SeaVoice``: quest 9348 in /seavoice, the Vigil fight.

    The last region the seven Kathool merge shops wait on.  Its lead-in is
    ``SoW.ManaCradle`` + ``DeepWater``, both ported.
    """
    if await cmd.is_completed_before(SEAVOICE_LAST):
        return

    await mana_cradle(cmd)
    await deep_water(cmd)

    if await cmd.ensure_accept_quest(SEAVOICE_LAST) is False:
        raise CustomError(f"quest {SEAVOICE_LAST} could not be accepted")
    await kill_thing(cmd, SEAVOICE_MAP, KILL_THING_ITEM, VIGIL_ITEM_ID,
                     is_temp=True)
    if await cmd.ensure_turn_in_quest(SEAVOICE_LAST) is False:
        raise CustomError(f"quest {SEAVOICE_LAST} could not be turned in")
    # ``SellItem("Vigil", all: true)``: whatever is left, not the thousand that
    # was bought -- every cleanse consumes one.
    held = dynamic_quant(cmd, VIGIL)
    if held:
        await cmd.sell_item(VIGIL, held)


#: ``termina_temple`` takes a ``sea_voice`` flag, which shadows the story
#: function of the same name inside it; the branch calls it through this alias.
_sea_voice_story = sea_voice


async def _hand_aor(cmd: Command, quest_id: int, map_name: str,
                    map_items=(), hunts=(), solo: bool = False) -> None:
    if await cmd.is_completed_before(quest_id):
        return
    if solo:
        await equip_class(cmd, solo=True)
    if await cmd.ensure_accept_quest(quest_id) is False:
        raise CustomError(f"quest {quest_id} could not be accepted")
    await cmd.join_map(map_name)
    for item_id, qty in map_items:
        await cmd.get_map_item(item_id, qty)
    for entry in hunts:
        if len(entry) == 3:
            item, monster, qty = entry
            cell = None
            pad = "Left"
        else:
            item, monster, qty, cell, pad = entry
        await hunt_item(cmd, item, qty, map_name, cell=cell, pad=pad,
                        monster_name=monster)
    if await cmd.ensure_turn_in_quest(quest_id) is False:
        raise CustomError(f"quest {quest_id} could not be turned in")


async def _map_then_hunt(cmd: Command, quest_id: int, map_name: str,
                         map_items, targets) -> None:
    if await cmd.is_completed_before(quest_id):
        return
    if await cmd.ensure_accept_quest(quest_id) is False:
        raise CustomError(f"quest {quest_id} could not be accepted")
    await cmd.join_map(map_name)
    for item_id, qty in map_items:
        await cmd.get_map_item(item_id, qty)
    if not await hunt_monster_quest(cmd, quest_id, *targets):
        raise CustomError(f"quest {quest_id} could not be completed")


async def balemorale(cmd: Command, sea_voice: bool = False,
                     cold_thunder: bool = False) -> None:
    if await cmd.is_completed_before(9729):
        return
    await termina_temple(cmd, sea_voice, cold_thunder)
    await equip_class(cmd, solo=False)
    await map_item_quest(cmd, 9719, "balemorale", 12933, 1)
    await kill_quest(cmd, 9720, "balemorale", "Lightguard Paladin")
    await kill_quest(cmd, 9721, "balemorale", "Noble's Knight")
    await map_item_quest(cmd, 9722, "balemorale", (13177, 13178), 1)
    await _hand_aor(cmd, 9723, "balemorale",
                    ((13179, 1), (13180, 1)),
                    (("Spider Legs", "Chaos Spider", 128),))
    await _hand_aor(cmd, 9724, "balemorale", (),
                    (("Chaotic Shard", "*", 50, "r13", "Left"),))
    await map_item_quest(cmd, 9725, "balemorale",
                         ((13181, 5), (13182, 1)), 1)
    await _hand_aor(cmd, 9726, "balemorale", ((13183, 1),),
                    (("Chaotic Venom", "Chaos Spider", 9),
                     ("Violet Core", "Chaos Crystal", 9)))
    await kill_quest(cmd, 9727, "balemorale", "Skye Warrior")
    await map_item_quest(cmd, 9728, "balemorale",
                         ((13184, 7), (13185, 1)), 1)
    await _hand_aor(cmd, 9729, "balemorale", (),
                    (("Queen Victoria Defeated", "Queen Victoria", 1),),
                    solo=True)
    await equip_class(cmd, solo=False)


async def castleeblana(cmd: Command, sea_voice: bool = False,
                       cold_thunder: bool = False) -> None:
    if await cmd.is_completed_before(9741):
        return
    await balemorale(cmd, sea_voice, cold_thunder)
    await equip_class(cmd, solo=False)
    await kill_quest(cmd, 9732, "castleeblana", "Skye Warrior")
    await map_item_quest(cmd, 9733, "castleeblana",
                         ((13202, 5), (13203, 1)), 1)
    await kill_quest(cmd, 9734, "castleeblana", "Skye Executor")
    await _hand_aor(cmd, 9735, "castleeblana", ((13204, 1),),
                    (("Warrior's Shockstone", "Skye Warrior", 6),
                     ("Executor's Shockstone", "Skye Executor", 9)))
    await kill_quest(cmd, 9736, "castleeblana", "Bananach Raven")
    await _hand_aor(cmd, 9737, "castleeblana", ((13205, 1),),
                    (("Gorta Rag", "Fear Gorta", 10),))
    await _hand_aor(cmd, 9738, "castleeblana", ((13206, 1),),
                    (("Hunger Leaves", "Fear Gorta", 9),
                     ("Electrified Feather", "Bananach Raven", 9)))
    await map_item_quest(cmd, 9739, "castleeblana",
                         (13207, 13208), 1)
    await kill_quest(cmd, 9740, "castleeblana", "Skye Warrior")
    await _hand_aor(cmd, 9741, "castleeblana", (),
                    (("Warden Indradeep Defeated", "Warden Indradeep", 1),),
                    solo=True)


async def loughshine(cmd: Command, sea_voice: bool = False,
                     cold_thunder: bool = False) -> None:
    if await cmd.is_completed_before(9764):
        return
    await castleeblana(cmd, sea_voice, cold_thunder)
    await _hand_aor(cmd, 9755, "loughshine", ((13273, 1),),
                    (("Cailleach's Shockstone", "Skye Cailleach", 5),))
    await kill_quest(cmd, 9756, "loughshine", "Scorched Elder Yew")
    await map_item_quest(cmd, 9757, "loughshine",
                         ((13274, 5), (13275, 1)), 1)
    await _hand_aor(cmd, 9758, "loughshine", (),
                    (("Cailleach's Twine", "Skye Cailleach", 3),
                     ("Yew Aril", "Scorched Elder Yew", 3)))
    await map_item_quest(cmd, 9759, "loughshine", 13276, 1)
    await kill_quest(cmd, 9760, "loughshine", "Skye Executor")
    await _hand_aor(cmd, 9761, "loughshine", ((13277, 1),),
                    (("Electric Plasma", "Energy Elemental", 12),))
    await map_item_quest(cmd, 9762, "loughshine",
                         ((13278, 5), (13279, 1)), 1)
    await _hand_aor(cmd, 9763, "loughshine", ((13280, 1),),
                    (("Executor's Initials", "Skye Executor", 8),
                     ("Energy Core", "Energy Elemental", 8)))
    if not await cmd.is_completed_before(9764):
        await equip_class(cmd, solo=True)
        await kill_quest(cmd, 9764, "loughshine", "Warden Iseul")
        await equip_class(cmd, solo=False)


async def naoise_grave(cmd: Command, sea_voice: bool = False,
                       cold_thunder: bool = False) -> None:
    if await cmd.is_completed_before(9777):
        return
    await loughshine(cmd, sea_voice, cold_thunder)
    await _hand_aor(cmd, 9768, "naoisegrave", ((13296, 1),),
                    (("Corvus Feather", "Bananach Raven", 10),))
    await _hand_aor(cmd, 9769, "naoisegrave", ((13297, 1),),
                    (("Overdriven Electron", "Energy Elemental", 10),))
    await map_item_quest(cmd, 9774, "naoisegrave",
                         (13298, 13299), 1)
    await _hand_aor(cmd, 9770, "naoisegrave", ((13300, 1),),
                    (("Frozen Lightning", "Energy Elemental", 6),
                     ("Warm Raven Tear", "Bananach Raven", 10)))
    await kill_quest(cmd, 9771, "naoisegrave", "Ice Guardian")
    await kill_quest(cmd, 9772, "naoisegrave", "Bone Dragonling")
    await equip_class(cmd, solo=True)
    await _hand_aor(cmd, 9773, "naoisegrave", ((13301, 1),),
                    (("Iseul's Mask", "Warden Iseul", 1),))
    await kill_quest(cmd, 9775, "naoisegrave", "Ice Guardian")
    await kill_quest(cmd, 9776, "naoisegrave", "Bone Dragonling")
    await _hand_aor(cmd, 9777, "naoisegrave", (),
                    (("Volgritian Defeated", "Volgritian", 1),))


async def lia_tara_hill(cmd: Command, sea_voice: bool = False,
                        cold_thunder: bool = False) -> None:
    if await cmd.is_completed_before(9814):
        return
    await naoise_grave(cmd, sea_voice, cold_thunder)
    await kill_quest(cmd, 9805, "liatarahill", "Undead Garde")
    await kill_quest(cmd, 9806, "liatarahill", "Garde Wraith")
    await _hand_aor(cmd, 9807, "liatarahill", (),
                    (("Garde's Sprouts", "Undead Garde", 6),
                     ("Wraith's Breath", "Garde Wraith", 12)))
    await map_item_quest(cmd, 9808, "liatarahill",
                         (13364, 13365), 1)
    if not await cmd.is_completed_before(9809):
        await equip_class(cmd, solo=True)
        await kill_quest(cmd, 9809, "liatarahill", "King Duncan")
        await equip_class(cmd, solo=False)
    await _hand_aor(cmd, 9810, "liatarahill", ((13368, 1),),
                    (("Garde's Bones", "Undead Garde", 50),
                     ("Wraith's Soul", "Garde Wraith", 3)))
    await _hand_aor(cmd, 9811, "liatarahill", ((13366, 1),),
                    (("Icy Fractal", "Ice Guardian", 3),))
    await kill_quest(cmd, 9812, "liatarahill", "Skye Cailleach")
    await _hand_aor(cmd, 9813, "liatarahill", ((13367, 1),),
                    (("Frozen Blessing", "Ice Guardian", 12),
                     ("Cailleach's Mask", "Skye Cailleach", 9)))
    if not await cmd.is_completed_before(9814):
        await equip_class(cmd, solo=True)
        await kill_quest(cmd, 9814, "liatarahill", "Warden Illaria")
        await equip_class(cmd, solo=False)


async def castle_gaheris(cmd: Command, sea_voice: bool = False,
                         cold_thunder: bool = False) -> None:
    if await cmd.is_completed_before(9828):
        return
    await lia_tara_hill(cmd, sea_voice, cold_thunder)
    await _hand_aor(cmd, 9819, "castlegaheris", ((13378, 1),),
                    (("Electronic Gem", "Energy Elemental", 18),))
    await kill_quest(cmd, 9820, "castlegaheris", "Ice Guardian")
    await map_item_quest(cmd, 9821, "castlegaheris",
                         (13379, 13380, 13381), 1)
    await _hand_aor(cmd, 9822, "castlegaheris", (),
                    (("Shock Enhancer", "Energy Elemental", 9),
                     ("Frozen Eye", "Ice Guardian", 9)))
    await kill_quest(cmd, 9823, "castlegaheris", "Dark Cage")
    await kill_quest(cmd, 9824, "castlegaheris", "Glacial Crystal")
    await kill_quest(cmd, 9825, "castlegaheris", "Elemental Hybrid")
    await map_item_quest(cmd, 9826, "castlegaheris",
                         (13382, 13383), 1)
    await _hand_aor(cmd, 9827, "castlegaheris", (),
                    (("Glaceran Ice", "Glacial Crystal", 32),
                     ("Hybrid Remnants", "Elemental Hybrid", 32)))
    if not await cmd.is_completed_before(9828):
        await equip_class(cmd, solo=True)
        await kill_quest(cmd, 9828, "castlegaheris", "Thundersnow Storm")
        await equip_class(cmd, solo=False)


async def _equip_combat_potion(cmd: Command, item_name: str) -> bool:
    skills = getattr(cmd.bot.player, "SKILLS", []) or []
    if len(skills) > 5:
        skills[5]["tgt"] = ""
    await cmd.equip_potion(item_name)
    for _ in range(4):
        if _item_slot_tgt(cmd):
            return True
        await cmd.sleep(500)
    cmd.bot.log(f"[aor] potion {item_name} was not confirmed in slot 5")
    return bool(_item_slot_tgt(cmd))


async def cold_thunder_boss(cmd: Command, item: str = None, quant: int = 1,
                            is_temp: bool = True) -> None:
    if item is not None and await cmd.has_item(item, quant, isTemp=is_temp):
        return
    await equip_class(cmd, solo=True)
    state = {"needs": False, "applied": False}

    def listener(message) -> None:
        data = parse_message(message)
        if not data or data.get("cmd") != "ct":
            return
        for anim in data.get("anims") or []:
            msg = anim.get("msg") if isinstance(anim, dict) else str(anim)
            if msg == "The skies rumble. Prepare yourself!":
                state["needs"] = True
                state["applied"] = False
                cmd.bot.log("Event detected: The skies rumble. Prepare "
                            "yourself! - Potion needed.")

    if item is not None and not is_temp:
        cmd.add_drop(item)
    cmd.subscribe(listener)
    try:
        await buy_item(cmd, 774, "Shriekward Potion", 99,
                       map_name="mirrorportal")
        if await _equip_combat_potion(cmd, "Shriekward Potion"):
            await cmd.use_skill(5, "*")
        await cmd.sleep(2000)
        await buy_item(cmd, 2467, "Bananach's Last Will", 1000,
                       map_name="coldthunder")
        if await _equip_combat_potion(cmd, "Bananach's Last Will"):
            await cmd.sleep(1500)
        if item is not None:
            while cmd.is_still_connected() and \
                    not await cmd.has_item(item, quant, isTemp=is_temp):
                if cmd.is_not_in_map("coldthunder"):
                    await cmd.join_map("coldthunder")
                if cmd.is_not_in_cell("r3"):
                    await cmd.jump_cell("r3", "Left")
                if state["needs"] and not state["applied"]:
                    while cmd.is_still_connected() and \
                            state["needs"] and not state["applied"]:
                        await cmd.use_skill(5, "*")
                        await cmd.sleep(200)
                        if _has_aura(cmd, "Bananach's Last Will"):
                            state["applied"] = True
                            state["needs"] = False
                            cmd.bot.log("Bananach's Last Will potion "
                                        "successfully applied!")
                        else:
                            await cmd.sleep(100)
                if not state["needs"] or state["applied"]:
                    await cmd.use_next_skill([0, 1, 2, 3, 4], "*")
                if await cmd.has_item(item, quant, isTemp=is_temp):
                    break
                await cmd.sleep(200)
    finally:
        cmd.unsubscribe(listener)
    cell = str(getattr(cmd.bot.player, "CELL", "") or "")
    pad = str(getattr(cmd.bot.player, "PAD", "") or "Left")
    if cell:
        await cmd.jump_cell(cell, pad)
    if getattr(cmd.bot, "gear_store_saved", None):
        await gear_store(cmd, restore=True, enh_after=True)


async def cold_thunder(cmd: Command) -> None:
    if await cmd.is_completed_before(9851):
        return
    await castle_gaheris(cmd, False, False)
    await map_item_quest(cmd, 9832, "coldthunder", 13403, 1)
    if not await cmd.is_completed_before(9833):
        if await cmd.ensure_accept_quest(9833) is False:
            raise CustomError("quest 9833 could not be accepted")
        await cold_thunder_boss(cmd, "Cold Thunder Defeated")
        if await cmd.ensure_turn_in_quest(9833) is False:
            raise CustomError("quest 9833 could not be turned in")


_cold_thunder_story = cold_thunder


async def thelima_city(cmd: Command, sea_voice: bool = False,
                       cold_thunder: bool = False) -> None:
    if await cmd.is_completed_before(10356):
        return
    await termina_temple(cmd, sea_voice, cold_thunder)
    await map_item_quest(cmd, 10347, "thelimacity",
                         (14770, 14771), 1)
    if not await hunt_monster_quest_single(cmd, 10348, "thelimacity",
                                           "Noelle Knight"):
        raise CustomError("quest 10348 could not be completed")
    await map_item_quest(cmd, 10349, "thelimacity",
                         (14772, 14773), 1)
    await equip_class(cmd, solo=False)
    await _hand_aor(cmd, 10350, "thelimacity", (),
                    (("Black Glass Pendant", "Drow Soldier", 9),
                     ("Golden Ram Horn", "Dwarven Aegis", 9)))
    await _hand_aor(cmd, 10351, "thelimacity", ((14774, 1),),
                    (("Ashen Key", "Maleno Match", 1, "r9", "Left"),))
    await map_item_quest(cmd, 10352, "thelimacity", 14775, 4)
    if not await hunt_monster_quest(cmd, 10353,
                                    ("thelimacity", "Maleno Elemental", True)):
        raise CustomError("quest 10353 could not be completed")
    if not await hunt_monster_quest(cmd, 10354,
                                    ("thelimacity", "Maleno Match", False)):
        raise CustomError("quest 10354 could not be completed")
    if not await cmd.is_completed_before(10355):
        if await cmd.ensure_accept_quest(10355) is False:
            raise CustomError("quest 10355 could not be accepted")
        await equip_class(cmd, solo=True)
        await hunt_item(cmd, "Black Flame", 3, "thelimacity",
                        monster_name="Maleno Elemental")
        await equip_class(cmd, solo=False)
        await hunt_item(cmd, "Burnt Hair", 12, "thelimacity",
                        monster_name="Maleno Match")
        if await cmd.ensure_turn_in_quest(10355) is False:
            raise CustomError("quest 10355 could not be turned in")
    if not await hunt_monster_quest(cmd, 10356,
                                    ("thelimacity", "Flame of Maleno", True)):
        raise CustomError("quest 10356 could not be completed")


async def mount_maleno(cmd: Command, sea_voice: bool = False,
                       cold_thunder: bool = False) -> None:
    if await cmd.is_completed_before(10368):
        return
    await thelima_city(cmd, sea_voice, True)
    await _hand_aor(cmd, 10359, "mountmaleno", ((14805, 1),),
                    (("Soul Song", "Soul Raven", 15),))
    if not await hunt_monster_quest(cmd, 10360,
                                    ("mountmaleno", "Maleno Match", False)):
        raise CustomError("quest 10360 could not be completed")
    await map_item_quest(cmd, 10361, "mountmaleno",
                         ((14806, 1), (14807, 5)), 1)
    await _hand_aor(cmd, 10362, "mountmaleno", (),
                    (("Soul Feather", "Soul Raven", 6),
                     ("Burnt Letters", "Maleno Match", 9)))
    await map_item_quest(cmd, 10363, "mountmaleno",
                         (14808, 14809), 1)
    await _hand_aor(cmd, 10364, "mountmaleno", ((14810, 1),),
                    (("Maleno Steel", "Maleno Elemental", 6),))
    await _hand_aor(cmd, 10365, "mountmaleno", ((14811, 1),),
                    (("Putrefied Scale", "Draconian Bandit", 15),))
    await map_item_quest(cmd, 10366, "mountmaleno", 14812, 1)
    if not await cmd.is_completed_before(10367):
        if await cmd.ensure_accept_quest(10367) is False:
            raise CustomError("quest 10367 could not be accepted")
        await equip_class(cmd, solo=False)
        await hunt_item(cmd, "Fused Hoard Coins", 9, "mountmaleno",
                        monster_name="Draconian Bandit")
        await equip_class(cmd, solo=True)
        await hunt_item(cmd, "Black Lead", 3, "mountmaleno",
                        monster_name="Maleno Elemental")
        if await cmd.ensure_turn_in_quest(10367) is False:
            raise CustomError("quest 10367 could not be turned in")
    if not await hunt_monster_quest(cmd, 10368,
                                    ("mountmaleno", "Idalion", True)):
        raise CustomError("quest 10368 could not be completed")


async def sanctuary_aiwass(cmd: Command, sea_voice: bool = False,
                           cold_thunder: bool = False) -> None:
    if await cmd.is_completed_before(10384):
        return
    await mount_maleno(cmd, sea_voice, cold_thunder)
    await kill_quest(cmd, 10375, "sanctuaryaiwass", "Dove")
    await kill_quest(cmd, 10376, "sanctuaryaiwass", "Albedo Elemental")
    await kill_quest(cmd, 10377, "sanctuaryaiwass", "Albedo Match")
    await _hand_aor(cmd, 10378, "sanctuaryaiwass",
                    ((14865, 1), (14866, 1)),
                    (("Leonal's Dream", "Leonal", 15),))
    await _hand_aor(cmd, 10379, "sanctuaryaiwass", ((14867, 1),),
                    (("Salt Sigil", "Crystal Prima", 1),))
    await _hand_aor(cmd, 10380, "sanctuaryaiwass", ((14868, 1),),
                    (("Albedo Materia", "Albedo Elemental", 1),))
    await kill_quest(cmd, 10381, "sanctuaryaiwass", "Albedo Match")
    await _hand_aor(cmd, 10382, "sanctuaryaiwass", (),
                    (("Mercury Sigil", "Mercury Prima", 1),
                     ("Sulfur Sigil", "*", 1, "r9", "Top")))
    await _hand_aor(cmd, 10383, "sanctuaryaiwass",
                    ((14869, 8), (14870, 1)), ())
    await kill_quest(cmd, 10384, "sanctuaryaiwass", "Anima Animus Aiwass")


async def forge_albedo(cmd: Command, sea_voice: bool = False,
                       cold_thunder: bool = False) -> None:
    if await cmd.is_completed_before(10422):
        return
    await sanctuary_aiwass(cmd, sea_voice, cold_thunder)
    if not await hunt_monster_quest(cmd, 10413,
                                    ("forgealbedo", "Albedo Elemental", False)):
        raise CustomError("quest 10413 could not be completed")
    await map_item_quest(cmd, 10414, "forgealbedo",
                         (14959, 14960, 14961), 1)
    await _hand_aor(cmd, 10415, "forgealbedo", ((14962, 1),),
                    (("Turret Logic Module", "Defensive Turret", 18),))
    await _hand_aor(cmd, 10416, "forgealbedo", ((14963, 4),),
                    (("Runehawk Student ID", "Runehawk Husk", 12),))
    await _hand_aor(cmd, 10417, "forgealbedo", ((14964, 4),),
                    (("Husk's Stained ID", "Collapsed Husk", 3),))
    if not await hunt_monster_quest(cmd, 10418,
                                    ("forgealbedo", "Albedo Match", False)):
        raise CustomError("quest 10418 could not be completed")
    if not await hunt_monster_quest(cmd, 10419,
                                    ("forgealbedo", "Defense Droid", True)):
        raise CustomError("quest 10419 could not be completed")
    await _hand_aor(cmd, 10420, "forgealbedo", ((14965, 6),),
                    (("Blastproof Shell", "Defensive Turret", 12),))
    await _hand_aor(cmd, 10421, "forgealbedo", (),
                    (("Active Fuel Cell", "Defensive Turret", 6),
                     ("Rapid Cooling Fluid", "Defense Droid", 9)))
    if not await hunt_monster_quest(cmd, 10422,
                                    ("forgealbedo", "Flame of Albedo", True)):
        raise CustomError("quest 10422 could not be completed")


async def fort_luma(cmd: Command, sea_voice: bool = False,
                    cold_thunder: bool = False) -> None:
    if await cmd.is_completed_before(10618):
        return
    await forge_albedo(cmd, sea_voice, cold_thunder)
    await _map_then_hunt(cmd, 10609, "fortluma", ((15542, 1),),
                         (("fortluma", "Citrinitas Elemental", True),))
    await _map_then_hunt(cmd, 10610, "fortluma", ((15543, 1),),
                         (("fortluma", "Luma Lifeform", False),))
    await map_item_quest(cmd, 10611, "fortluma",
                         (15544, 15545), 1)
    if not await hunt_monster_quest(cmd, 10612,
                                    ("fortluma", "Lightguard Elite", False)):
        raise CustomError("quest 10612 could not be completed")
    if not await cmd.is_completed_before(10613):
        if await cmd.ensure_accept_quest(10613) is False:
            raise CustomError("quest 10613 could not be accepted")
        await cmd.join_map("fortluma")
        cmd.add_drop("Astero's Aurum")
        while cmd.is_still_connected() and \
                not cmd.is_in_inventory("Astero's Aurum", 1, isTemp=True) and \
                not cmd.is_in_inventory("Astero's Aurum", 1):
            await kill_by_map_id(cmd, "fortluma", 10)
            await cmd.sleep(1000)
        if await cmd.ensure_turn_in_quest(10613) is False:
            raise CustomError("quest 10613 could not be turned in")
    if not await cmd.is_completed_before(10614):
        if await cmd.ensure_accept_quest(10614) is False:
            raise CustomError("quest 10614 could not be accepted")
        await equip_class(cmd, solo=True)
        await hunt_item(cmd, "Elite Promotion Notice", 6, "fortluma",
                        monster_name="Lightguard Elite")
        await hunt_item(cmd, "Cloudy Citrine", 2, "fortluma",
                        monster_name="Citrinitas Elemental")
        await cmd.join_map("fortluma")
        await cmd.get_map_item(15546, 1)
        if await cmd.ensure_turn_in_quest(10614) is False:
            raise CustomError("quest 10614 could not be turned in")
    await cmd.sleep(2500)
    if "cut" in str(getattr(cmd.bot.player, "CELL", "") or "").lower():
        cell = str(getattr(cmd.bot.player, "CELL", "") or "")
        pad = str(getattr(cmd.bot.player, "PAD", "") or "Left")
        await cmd.jump_cell(cell, pad)
    if not await cmd.is_completed_before(10615):
        if await cmd.ensure_accept_quest(10615) is False:
            raise CustomError("quest 10615 could not be accepted")
        await hunt_item(cmd, "Calcified Eyes", 18, "fortluma",
                        monster_name="Citrinitas Match")
        await cmd.join_map("fortluma")
        await cmd.get_map_item(15547, 1)
        if await cmd.ensure_turn_in_quest(10615) is False:
            raise CustomError("quest 10615 could not be turned in")
    if not await hunt_monster_quest(cmd, 10616,
                                    ("fortluma", "Luma Dragon Twins", True)):
        raise CustomError("quest 10616 could not be completed")
    if not await cmd.is_completed_before(10617):
        if await cmd.ensure_accept_quest(10617) is False:
            raise CustomError("quest 10617 could not be accepted")
        await hunt_item(cmd, "Dark Azoth", 6, "fortluma", cell="r10",
                        pad="Left", monster_name="*")
        await cmd.join_map("fortluma")
        await cmd.get_map_item(15548, 1)
        if await cmd.ensure_turn_in_quest(10617) is False:
            raise CustomError("quest 10617 could not be turned in")
    if not await cmd.is_completed_before(10618):
        if not await hunt_monster_quest(cmd, 10618,
                                        ("fortluma", "Flame of Citrinitas",
                                         True)):
            raise CustomError("quest 10618 could not be completed")
        await cmd.sleep(2500)
        cell = str(getattr(cmd.bot.player, "CELL", "") or "")
        pad = str(getattr(cmd.bot.player, "PAD", "") or "Left")
        if cell:
            await cmd.jump_cell(cell, pad)


async def warwick_forest(cmd: Command, sea_voice: bool = False,
                         cold_thunder: bool = False) -> None:
    if await cmd.is_completed_before(10687):
        return
    await fort_luma(cmd, sea_voice, cold_thunder)
    await _map_then_hunt(cmd, 10678, "warwickforest", ((15656, 1),),
                         (("warwickforest", "Black Phoenix", True),))
    await _map_then_hunt(cmd, 10679, "warwickforest", ((15657, 1),),
                         (("warwickforest", "Rubedo Elemental", True),))
    if not await hunt_monster_quest(cmd, 10680,
                                    ("warwickforest", "Charred Remnant", True)):
        raise CustomError("quest 10680 could not be completed")
    await _map_then_hunt(cmd, 10681, "warwickforest", ((15658, 1),),
                         (("warwickforest", "Rubedo Elemental", True),))
    await _hand_aor(cmd, 10682, "warwickforest", ((15659, 1),),
                    (("Smoldering Ashes", "*", 6, "r8", "Left"),))
    await _map_then_hunt(cmd, 10683, "warwickforest", ((15660, 1),),
                         (("warwickforest", "Rubedo Match", True),))
    await _hand_aor(cmd, 10684, "warwickforest", ((15661, 1),),
                    (("Philosopher's Eye", "*", 15, "r2", "Left"),))
    await map_item_quest(cmd, 10685, "warwickforest", 15662, 5)
    if not await hunt_monster_quest(cmd, 10686,
                                    ("warwickforest", "Idea of a Champion",
                                     True)):
        raise CustomError("quest 10686 could not be completed")
    if not await hunt_monster_quest(cmd, 10687,
                                    ("warwickforest", "Flame of Rubedo", True)):
        raise CustomError("quest 10687 could not be completed")


async def magnum_opus(cmd: Command, sea_voice: bool = False,
                      cold_thunder: bool = False) -> None:
    if await cmd.is_completed_before(10705):
        return
    await warwick_forest(cmd, True, True)
    await _hand_aor(cmd, 10703, "magnumopus", ((15703, 1),), ())
    if not await cmd.is_completed_before(10704):
        if await cmd.ensure_accept_quest(10704) is False:
            raise CustomError("quest 10704 could not be accepted")
        await equip_class(cmd, solo=True)

        def listener(message) -> None:
            data = parse_message(message)
            if not data or data.get("cmd") != "event":
                return
            if not cmd.is_player_alive():
                return
            args = data.get("args") or {}
            zone_set = str(args.get("zoneSet") or "")
            if not zone_set:
                return
            player = cmd.bot.player
            px = int(getattr(player, "X", 0) or 0)
            py = int(getattr(player, "Y", 0) or 0)
            upper = zone_set.upper()
            if upper == "A":
                if 550 <= px <= 678 and 339 <= py <= 465:
                    return
                target = (random.randint(550, 678),
                          random.randint(339, 465))
            elif upper == "B":
                if 211 <= px <= 426 and 359 <= py <= 445:
                    return
                target = (random.randint(211, 426),
                          random.randint(359, 445))
            else:
                return
            try:
                asyncio.create_task(cmd.walk_to(target[0], target[1]))
            except RuntimeError:
                pass

        cmd.subscribe(listener)
        try:
            while cmd.is_still_connected() and \
                    not cmd.is_in_inventory("Flame of the Beyond Defeated",
                                            1, isTemp=True):
                if cmd.is_not_in_map("magnumopus"):
                    await cmd.join_map("magnumopus")
                if cmd.is_not_in_cell("r2"):
                    await cmd.jump_cell("r2", "bottom")
                await cmd.use_next_skill([0, 1, 2, 3, 4], "*")
                await cmd.sleep(200)
        finally:
            cmd.unsubscribe(listener)
        if await cmd.ensure_turn_in_quest(10704) is False:
            raise CustomError("quest 10704 could not be turned in")


async def rubedo_peak(cmd: Command, sea_voice: bool = False,
                      cold_thunder: bool = False) -> None:
    if await cmd.is_completed_before(10714):
        return
    await magnum_opus(cmd, sea_voice, cold_thunder)
    await kill_quest(cmd, 10714, "rubedopeak", "Rubedo Match")


async def _forge_silica(cmd: Command, quest_id: int) -> None:
    if await cmd.is_completed_before(quest_id):
        return
    if await cmd.ensure_accept_quest(quest_id) is False:
        raise CustomError(f"quest {quest_id} could not be accepted")
    await cmd.join_map("forgecitrinitas")
    await equip_class(cmd, solo=True)
    await hunt_item(cmd, "Clematis' Blood Sample", 1, "forgecitrinitas",
                    monster_name="Clematis")
    await equip_class(cmd, solo=False)
    await hunt_item(cmd, "Lifeform's Hope", 12, "forgecitrinitas",
                    monster_name="Luma Lifeform")
    await hunt_item(cmd, "Droid's Battery Acid", 9, "forgecitrinitas",
                    monster_name="Defense Droid")
    if await cmd.ensure_turn_in_quest(quest_id) is False:
        raise CustomError(f"quest {quest_id} could not be turned in")


async def forge_citrinitas(cmd: Command, sea_voice: bool = False,
                           cold_thunder: bool = False) -> None:
    if await cmd.is_completed_before(10736):
        return
    await rubedo_peak(cmd, sea_voice, cold_thunder)
    if not await hunt_monster_quest(cmd, 10725,
                                    ("forgecitrinitas",
                                     "Citrinitas Elemental", False)):
        raise CustomError("quest 10725 could not be completed")
    await map_item_quest(cmd, 10726, "forgecitrinitas",
                         (15820, 15821), 1)
    if not await hunt_monster_quest(cmd, 10727,
                                    ("forgecitrinitas", "Defensive Turret",
                                     False)):
        raise CustomError("quest 10727 could not be completed")
    if not await hunt_monster_quest(cmd, 10728,
                                    ("forgecitrinitas", "Luma Lifeform",
                                     False)):
        raise CustomError("quest 10728 could not be completed")
    await map_item_quest(cmd, 10729, "forgecitrinitas", 15822, 1)
    if not await hunt_monster_quest(cmd, 10730,
                                    ("forgecitrinitas", "Defense Droid",
                                     False)):
        raise CustomError("quest 10730 could not be completed")
    if not await hunt_monster_quest(cmd, 10731,
                                    ("forgecitrinitas", "Citrinitas Match",
                                     False)):
        raise CustomError("quest 10731 could not be completed")
    if not await hunt_monster_quest(cmd, 10732,
                                    ("forgecitrinitas", "Luma Lifeform",
                                     False)):
        raise CustomError("quest 10732 could not be completed")
    await map_item_quest(cmd, 10733, "forgecitrinitas",
                         (15823, 15824, 15825), 1)
    if not await hunt_monster_quest(cmd, 10734,
                                    ("forgecitrinitas", "Clematis", True)):
        raise CustomError("quest 10734 could not be completed")
    if cmd.bot.player.is_member:
        await _forge_silica(cmd, 10735)
    else:
        await _forge_silica(cmd, 10736)


async def do_all(cmd: Command) -> None:
    await termina_temple(cmd, True, True)
    await ashray_village(cmd, False, False)
    await sunlight_zone(cmd, False, False)
    await twilight_zone(cmd, False, False)
    await yulgar_aria(cmd, False, False)
    await midnight_zone(cmd, False, False)
    await abyssal_zone(cmd, False, False)
    await deep_water(cmd, False, False)
    await sea_voice(cmd)
    await balemorale(cmd, False, False)
    await castleeblana(cmd, False, False)
    await loughshine(cmd, False, False)
    await naoise_grave(cmd, False, False)
    await lia_tara_hill(cmd, False, False)
    await castle_gaheris(cmd, False, False)
    await cold_thunder(cmd)
    await thelima_city(cmd, False, False)
    await mount_maleno(cmd, False, False)
    await sanctuary_aiwass(cmd, False, False)
    await forge_albedo(cmd, False, False)
    await fort_luma(cmd, False, False)
    await warwick_forest(cmd, False, False)
    await magnum_opus(cmd, False, False)
    await rubedo_peak(cmd, False, False)
    await forge_citrinitas(cmd, False, False)
