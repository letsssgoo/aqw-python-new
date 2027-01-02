from core.bot import Bot
from core.command import Command
from bot.core_bots import equip_class
from bot.core_story import quest_progression
from bot.story.legion.dage_recruit import dage_recruit
from templates.hunt import kill_quest, quest_item_req, hunt_item

async def Trygve(cmd: Command):

    while cmd.is_not_in_map("trygve"):
        await cmd.join_map("trygve")

    if cmd.bot.farmClass:
        await cmd.equip_item(cmd.bot.farmClass)

    # preload quest for faster story
    quest = 8289
    await cmd.accept_quest_bulk(quest, 10)

    # Wunjo, Reversed (8289)
    if await cmd.is_green_quest(8289):
        await kill_quest(cmd, 8289, "trygve", "Vindicator Recruit")

    # Berkana (8290)
    if await cmd.is_green_quest(8290):
        await cmd.ensure_accept_quest(8290)
        await hunt_item(cmd, map_name="trygve", item_name="Blood Eagle Feather", item_qty=9, monster_name="Blood Eagle")
        await cmd.get_map_item(9036)
        await cmd.ensure_turn_in_quest(8290)

    # Algiz, Reversed (8291)
    if await cmd.is_green_quest(8291):
        await cmd.ensure_accept_quest(8291)
        await hunt_item(cmd, map_name="trygve", item_name="Armor Chunk", item_qty=9, monster_name="Vindicator Recruit")
        await cmd.get_map_item(9037)
        await cmd.ensure_turn_in_quest(8291)

    # Gebo (8292)
    if await cmd.is_green_quest(8292):
        await cmd.ensure_accept_quest(8292)
        await hunt_item(cmd, map_name="trygve", item_name="Patch of Boar Hide", item_qty=8, monster_name="Rune Boar")
        await cmd.get_map_item(9038)
        await cmd.ensure_turn_in_quest(8292)

    # Eihwaz (8293)
    if await cmd.is_green_quest(8293):
        await cmd.ensure_accept_quest(8293)
        await cmd.get_map_item(9039, 3)
        await hunt_item(cmd, map_name="trygve", item_name="Soldiers Pacified", item_qty=9, monster_name="Vindicator Recruit")
        await cmd.ensure_turn_in_quest(8293)

    # Hagalaz (8294)
    if await cmd.is_green_quest(8294):
        await cmd.ensure_accept_quest(8294)
        await cmd.get_map_item(9040, 8)
        await cmd.ensure_turn_in_quest(8294)

    # Mannaz (8295)
    if await cmd.is_green_quest(8295):
        await cmd.ensure_accept_quest(8295)
        await hunt_item(cmd, map_name="trygve", item_name="Boar Bone", item_qty=9, monster_name="Rune Boar")
        await hunt_item(cmd, map_name="trygve", item_name="Eagle Talon", item_qty=9, monster_name="Blood Eagle")
        await cmd.ensure_turn_in_quest(8295)

    # Thurisaz (8296)
    if await cmd.is_green_quest(8296):
        await kill_quest(cmd, 8296, map_name="trygve", item_name="Vindicator Recruit")

    # Othala (8297)
    if await cmd.is_green_quest(8297):
        await cmd.ensure_accept_quest(8297)
        await hunt_item(cmd, map_name="trygve", item_name="Creature Bones", item_qty=7, monster_name="Blood Eagle")
        await hunt_item(cmd, map_name="trygve", item_name="Vindicator Defeated", item_qty=7, monster_name="Vindicator Recruit")
        await cmd.ensure_turn_in_quest(8297)

    # Isa, Reversed (8298)
    if await cmd.is_green_quest(8298):
        await kill_quest(cmd, 8298, map_name="trygve", monster_name="Gramiel")

async def NeoFortress(cmd: Command):

    while cmd.is_not_in_map("neofortress"):
        await cmd.join_map("neofortress")

    if cmd.bot.farmClass:
        await cmd.equip_item(cmd.bot.farmClass)

    # preload quest for faster story
    quest = 9281
    await cmd.accept_quest_bulk(quest, 10)

    # Watch the Light (9281)
    if await cmd.is_green_quest(9281):
        await cmd.get_map_item(11806, 9)

    # Uprootment Recruitment (9282)
    if await cmd.is_green_quest(9282):
        await kill_quest(cmd, 9282, "neofortress", "Vindicator Recruit")

    # Endless Hounding (9283)
    if await cmd.is_green_quest(9283):
        await kill_quest(cmd, 9283, "neofortress", "Vindicator Hound")

    # Mystery Creature (9284)
    if await cmd.is_green_quest(9284):
        await kill_quest(cmd, 9284, "neofortress", "Vindicator Beast")

    # Retrieve the Keys (9285)
    if await cmd.is_green_quest(9285):
        await kill_quest(cmd, 9285, "neofortress", "Vindicator Soldier")

    # Free the Prisoners (9286)
    if await cmd.is_green_quest(9286):
        await cmd.accept_quest(9286)
        await cmd.get_map_item(11807, 5)
        await cmd.turn_in_quest(9286)

    # Vindicator General (9287)
    if await cmd.is_green_quest(9287):
        await kill_quest(cmd, 9287, "neofortress", "Vindicator General")

    # De-dicated (9288)
    if await cmd.is_green_quest(9288):
        await kill_quest(cmd, 9288, "neofortress", "Vindicator Recruit")

    # Get into the Chambers (9289)
    if await cmd.is_green_quest(9289):
        await kill_quest(cmd, 9289, "neofortress", "Vindicator General")

    # Tales from the Past (9290)
    if await cmd.is_green_quest(9290):
        await cmd.accept_quest(9290)
        await cmd.get_map_item(11808)
        await cmd.turn_in_quest(9290)

async def ShadowslayerD(cmd: Command):
    while cmd.is_not_in_map("hbchallenge"):
        await cmd.join_map("hbchallenge")

async def Shadowrealm(cmd: Command):

    while cmd.is_not_in_map("shadowrealm"):
        await cmd.join_map("shadowrealm")

    quest = 9783
    await cmd.accept_quest_bulk(quest, 10)

    if await cmd.is_green_quest(9783):
        await kill_quest(cmd, 9783, "bonecastle", "Undead Guard")

    if await cmd.is_green_quest(9784):
        await kill_quest(cmd, 9784, "lycan", "Sanguine")

    if await cmd.is_green_quest(9785):
        await kill_quest(cmd, 9785, "umbral", "Rapaxi")

    if await cmd.is_green_quest(9786):
        await kill_quest(cmd, 9786, "battleundera", "Bone Terror")

    if await cmd.is_green_quest(9787):
        await cmd.ensure_accept_quest(9787)
        await hunt_item(cmd, "Marred Armor Piece", 1, "shadowrise",
                        cell="r15", pad="Left",
                        monster_name="Infernal Warrior")
        await cmd.ensure_turn_in_quest(9787)

    if await cmd.is_green_quest(9788):
        await dage_recruit(cmd)
        await equip_class(cmd, solo=True)
        await kill_quest(cmd, 9788, "dagerecruit", "Nuckelavee")

    if await cmd.is_green_quest(9790):
        await equip_class(cmd, solo=True)
        await kill_quest(cmd, 9790, "darkally", "Underfiend")

    if await cmd.is_green_quest(9791):
        await equip_class(cmd, solo=True)
        await kill_quest(cmd, 9791, "yasaris", "Avatar of Anubyx")

    if await cmd.is_green_quest(9792):
        await equip_class(cmd, solo=True)
        await kill_quest(cmd, 9792, "wrath", "Gorgorath")

    if await cmd.is_green_quest(9793):
        await cmd.ensure_accept_quest(9793)
        while cmd.is_not_in_map("greed"):
            await cmd.join_map("greed")
        await cmd.get_map_item(13314)
        await cmd.ensure_turn_in_quest(9793)


async def _goto(cmd: Command, map_name: str) -> None:
    while cmd.is_still_connected() and cmd.is_not_in_map(map_name):
        await cmd.join_map(map_name)


async def NeoTower(cmd: Command):
    if await cmd.is_completed_before(9864):
        return
    await NeoFortress(cmd)
    await equip_class(cmd, solo=True)

    for quest_id, monster in (
        (9855, "Dawn Vindicator Soldier"),
        (9856, "Vindicator Beast"),
        (9857, "Vindicator Draconian"),
    ):
        if not await quest_progression(cmd, quest_id):
            await kill_quest(cmd, quest_id, "neotower", monster)

    if not await quest_progression(cmd, 9858):
        await cmd.ensure_accept_quest(9858)
        await _goto(cmd, "neotower")
        await cmd.get_map_item(13581, 1)
        await hunt_item(cmd, "Tower Key", 1, "neotower",
                        monster_name="Vindicator Draconian")
        await cmd.ensure_turn_in_quest(9858)

    for quest_id, monster in (
        (9859, "Vindicator Assassin"),
        (9860, "Vindicator BeastTamer"),
        (9861, "Vindicator Beast"),
        (9862, "Dawn Vindicator Soldier"),
    ):
        if not await quest_progression(cmd, quest_id):
            await kill_quest(cmd, quest_id, "neotower", monster)

    if not await quest_progression(cmd, 9863):
        await cmd.ensure_accept_quest(9863)
        await hunt_item(cmd, "Soldier's Grace", 8, "neotower",
                        monster_name="Dawn Vindicator Soldier")
        await hunt_item(cmd, "Beast's Grace", 8, "neotower",
                        monster_name="Vindicator Beast")
        await cmd.ensure_turn_in_quest(9863)

    if not await quest_progression(cmd, 9864):
        await kill_quest(cmd, 9864, "neotower", "Vindicator Priest")


async def DawnSanctum(cmd: Command):
    if await cmd.is_completed_before(9986):
        return
    await NeoTower(cmd)
    await equip_class(cmd)

    for quest_id, monster in (
        (9977, "Vindicator Soldier"),
        (9978, "Hollowborn Soldier"),
    ):
        if not await quest_progression(cmd, quest_id):
            await kill_quest(cmd, quest_id, "dawnsanctum", monster)

    if not await quest_progression(cmd, 9979):
        await cmd.ensure_accept_quest(9979)
        await _goto(cmd, "dawnsanctum")
        await cmd.get_map_item(13853, 1)
        await hunt_item(cmd, "Recruit's Brand", 5, "dawnsanctum",
                        monster_name="Vindicator Recruit")
        await cmd.ensure_turn_in_quest(9979)

    for quest_id, monster in (
        (9980, "Vindicator Hound"),
        (9982, "Vindicator Draconian"),
        (9983, "Hollowborn Draconian"),
    ):
        if not await quest_progression(cmd, quest_id):
            await kill_quest(cmd, quest_id, "dawnsanctum", monster)

    if not await quest_progression(cmd, 9981):
        await cmd.ensure_accept_quest(9981)
        await _goto(cmd, "dawnsanctum")
        await cmd.get_map_item(13854, 1)
        await hunt_item(cmd, "Hollowborn Collar", 6, "dawnsanctum",
                        monster_name="Hollowborn Hound")
        await cmd.ensure_turn_in_quest(9981)

    if not await quest_progression(cmd, 9984):
        await cmd.ensure_accept_quest(9984)
        await hunt_item(cmd, "Vindicator Talon", 6, "dawnsanctum",
                        monster_name="Vindicator Draconian")
        await hunt_item(cmd, "Hollowborn Talon", 6, "dawnsanctum",
                        monster_name="Hollowborn Draconian")
        await cmd.ensure_turn_in_quest(9984)

    await equip_class(cmd, solo=True)
    for quest_id, monster in (
        (9985, "Grandmaster Gramiel"),
        (9986, "Celestial Gramiel"),
    ):
        if not await quest_progression(cmd, quest_id):
            await kill_quest(cmd, quest_id, "dawnsanctum", monster)
