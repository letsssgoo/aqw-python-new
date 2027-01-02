from core.command import Command
from bot.core_bots import equip_class
from bot.core_story import kill_quest, map_item_quest, quest_progression
from templates.hunt import hunt_item

MAP = "dagerecruit"
WAR = "darkwarlegion"


async def _active(cmd: Command, map_name: str) -> bool:
    if not cmd.is_in_map(map_name):
        await cmd.join_map(map_name)
    if cmd.is_in_map(map_name):
        return True
    cmd.bot.log(f"[{map_name}] the seasonal map is not active right now.")
    return False


async def dage_recruit(cmd: Command) -> None:
    if not await _active(cmd, MAP):
        return
    if await cmd.is_completed_before(8575):
        return

    await kill_quest(cmd, 8556, MAP, "Dark Makai")

    if not await quest_progression(cmd, 8557):
        await cmd.ensure_accept_quest(8557)
        await hunt_item(cmd, "Fiend Energy Collected", 4, MAP,
                        cell="Enter", pad="Spawn",
                        monster_name="Dreadfiend")
        await map_item_quest(cmd, 8557, MAP, 9883, 4)

    if not await quest_progression(cmd, 8558):
        await cmd.ensure_accept_quest(8558)
        await hunt_item(cmd, "Dreadfiend Defeated", 6, MAP,
                        cell="Enter", pad="Spawn",
                        monster_name="Dreadfiend")
        await cmd.ensure_turn_in_quest(8558)

    await map_item_quest(cmd, 8559, MAP, 9884)

    if not await quest_progression(cmd, 8560):
        await equip_class(cmd, solo=True)
        await cmd.ensure_accept_quest(8560)
        await hunt_item(cmd, "Graython Defeated", 1, MAP, cell="r3",
                        pad="Left", monster_name="Graython")
        await cmd.ensure_turn_in_quest(8560)

    if not await quest_progression(cmd, 8561):
        await cmd.ensure_accept_quest(8561)
        if cmd.is_not_in_map(MAP):
            await cmd.join_map(MAP)
        await cmd.get_map_item(9885, 1)
        await hunt_item(cmd, "Wildlife Cleared", 10, MAP,
                        monster_name="Scared Wildcat")
        await cmd.ensure_turn_in_quest(8561)

    if not await quest_progression(cmd, 8562):
        await cmd.ensure_accept_quest(8562)
        await hunt_item(cmd, "Void Crystals", 3, MAP,
                        cell="Enter", pad="Spawn",
                        monster_name="Dreadfiend")
        await cmd.ensure_turn_in_quest(8562)

    await kill_quest(cmd, 8563, MAP, "Scared Wildcat")
    await map_item_quest(cmd, 8564, MAP, 9886)
    await kill_quest(cmd, 8565, MAP, "Nuckelavee")
    await kill_quest(cmd, 8566, MAP, "Bloodfiend")
    await kill_quest(cmd, 8567, MAP, "Bloodfiend")
    await map_item_quest(cmd, 8568, MAP, 9887, 4)
    await kill_quest(cmd, 8569, MAP, "Infernal Fiend")
    await kill_quest(cmd, 8570, MAP, "Smaras")
    await kill_quest(cmd, 8571, MAP, "Funa-yurei")

    if not await quest_progression(cmd, 8572):
        await equip_class(cmd)
        await cmd.ensure_accept_quest(8572)
        await hunt_item(cmd, "Yokai Energy", 4, MAP,
                        monster_name="Funa-yurei")
        await map_item_quest(cmd, 8572, MAP, 9888, 4)
        await equip_class(cmd, solo=True)

    await kill_quest(cmd, 8573, MAP, "Shadow Clone")
    await kill_quest(cmd, 8574, MAP, "Shadow Clone")

    if not await quest_progression(cmd, 8575):
        await equip_class(cmd, solo=True)
        await cmd.ensure_accept_quest(8575)
        await hunt_item(cmd, "Hebimaru Defeated", 1, MAP,
                        monster_name="Hebimaru")
        await cmd.ensure_turn_in_quest(8575)

    if not await quest_progression(cmd, 8576):
        await cmd.ensure_accept_quest(8576)
        await hunt_item(cmd, "Dreadfiend Defeated", 6, MAP,
                        cell="Enter", pad="Spawn",
                        monster_name="Dreadfiend")
        await hunt_item(cmd, "Dark Makai Defeated", 6, MAP,
                        monster_name="Dark Makai")
        await hunt_item(cmd, "Bloodfiend Defeated", 6, MAP,
                        monster_name="Bloodfiend")
        await hunt_item(cmd, "Infernal Fiend Defeated", 6, MAP,
                        monster_name="Infernal Fiend")
        await cmd.ensure_turn_in_quest(8576)

    if not await quest_progression(cmd, 8585):
        await cmd.ensure_accept_quest(8585)
        await hunt_item(cmd, "Dreadfiend Defeated", 6, WAR,
                        cell="Enter", pad="Spawn",
                        monster_name="Dreadfiend")
        await cmd.ensure_turn_in_quest(8585)

    if not await quest_progression(cmd, 8586):
        await cmd.ensure_accept_quest(8586)
        await hunt_item(cmd, "Nation's Dread", 5, WAR,
                        cell="Enter", pad="Spawn",
                        monster_name="Dreadfiend")
        await cmd.ensure_turn_in_quest(8586)

    await kill_quest(cmd, 8587, WAR, "Manslayer Fiend")
    await kill_quest(cmd, 8588, WAR, "Dirtlicker")


async def main(cmd: Command) -> None:
    await dage_recruit(cmd)


if __name__ == "__main__":
    from bot.standalone import run_standalone

    run_standalone(main)
