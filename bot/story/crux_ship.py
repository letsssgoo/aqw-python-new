from core.command import Command
from bot.core_bots import equip_class
from bot.core_story import kill_quest, map_item_quest, quest_progression
from templates.hunt import hunt_item

MAP = "cruxship"


async def _goto(cmd: Command, map_name: str) -> None:
    while cmd.is_still_connected() and cmd.is_not_in_map(map_name):
        await cmd.join_map(map_name)


async def _wait_not_in_progress(cmd: Command, quest_id: int,
                                tries: int = 20) -> None:
    for _ in range(tries):
        if cmd.quest_not_in_progress(quest_id):
            return
        await cmd.sleep(500)


async def _cutscene_quest(cmd: Command, quest_id: int, cell: str) -> None:
    await cmd.join_map(MAP)
    await cmd.ensure_accept_quest(quest_id)
    await cmd.jump_cell(cell, "Left")
    await _wait_not_in_progress(cmd, quest_id)
    if cmd.quest_in_progress(quest_id):
        await cmd.ensure_turn_in_quest(quest_id)
    await cmd.jump_cell("Enter", "Spawn")


async def story_line(cmd: Command, badge: bool = False) -> None:
    if await cmd.is_completed_before(4614):
        return

    await equip_class(cmd)

    if not await quest_progression(cmd, 4598):
        await cmd.ensure_accept_quest(4598)
        await hunt_item(cmd, "Locusts Defeated", 10, MAP, cell="r2",
                        pad="Left", monster_name="Shadow Locust")
        await cmd.ensure_turn_in_quest(4598)

    if not await quest_progression(cmd, 4599):
        await cmd.ensure_accept_quest(4599)
        await _goto(cmd, MAP)
        await cmd.get_map_item(3901, 2)
        await hunt_item(cmd, "Locusts Defeated", 5, MAP, cell="r2",
                        pad="Left", monster_name="Shadow Locust")
        await cmd.ensure_turn_in_quest(4599)

    if not await quest_progression(cmd, 4600):
        await _cutscene_quest(cmd, 4600, "Cut1")

    if not await cmd.is_completed_before(4602):
        await cmd.ensure_accept_quest(4601)
        await cmd.ensure_accept_quest(4602)
        await cmd.join_map(MAP)
        await cmd.jump_cell("r5", "Left")
        await cmd.sleep(1500)
        await cmd.send_packet(
            f"%xt%zm%tryQuestComplete%{cmd.bot.areaId}%4601%-1%false%1%wvz%")
        await cmd.sleep(1500)
        await _wait_not_in_progress(cmd, 4601)
        await cmd.send_packet(
            f"%xt%zm%moveToCell%{cmd.bot.areaId}%Cut2%Left%")
        await cmd.sleep(1500)
        await cmd.send_packet(
            f"%xt%zm%tryQuestComplete%{cmd.bot.areaId}%4602%1%false%1%wvz%")
        await _wait_not_in_progress(cmd, 4602)
        await cmd.sleep(1500)
        await cmd.jump_cell("r6", "Left")

    await kill_quest(cmd, 4603, MAP, "Treasure Hunter")
    await map_item_quest(cmd, 4604, MAP, 3902, 3)

    if not await quest_progression(cmd, 4605):
        await _cutscene_quest(cmd, 4605, "Cut3")

    if not await quest_progression(cmd, 4606):
        await cmd.ensure_accept_quest(4606)
        await hunt_item(cmd, "Locusts Beaten", 12, MAP,
                        monster_name="Shadow Locust")
        await cmd.ensure_turn_in_quest(4606)

    if not await quest_progression(cmd, 4607):
        await cmd.ensure_accept_quest(4607)
        await hunt_item(cmd, "Nokris Plaguebringer Defeated", 1, MAP,
                        monster_name="Nokris Plaguebringer")
        await hunt_item(cmd, "Locusts Defeated", 3, MAP, cell="r2",
                        pad="Left", monster_name="Shadow Locust")
        await cmd.ensure_turn_in_quest(4607)

    if not await quest_progression(cmd, 4610):
        await cmd.ensure_accept_quest(4610)
        await hunt_item(cmd, "Mummy Defeated", 12, MAP,
                        monster_name="Ancient Mummy")
        await hunt_item(cmd, "Treasure Hunter Defeated", 8, MAP,
                        monster_name="Treasure Hunter")
        await cmd.ensure_turn_in_quest(4610)

    if not await quest_progression(cmd, 4611):
        await cmd.ensure_accept_quest(4611)
        await hunt_item(cmd, "Captain Defeated", 1, MAP,
                        monster_name="Treasure Hunter Captain")
        await hunt_item(cmd, "Treasure Hunter Defeated", 8, MAP,
                        monster_name="Treasure Hunter")
        await cmd.ensure_turn_in_quest(4611)

    if not await quest_progression(cmd, 4612):
        await _cutscene_quest(cmd, 4612, "Cut4")

    if not await quest_progression(cmd, 4613):
        await equip_class(cmd, solo=True)
        await cmd.ensure_accept_quest(4613)
        await hunt_item(cmd, "Apephryx Defeated", 1, MAP,
                        monster_name="Apephryx")
        await cmd.ensure_turn_in_quest(4613)

    if not await quest_progression(cmd, 4614):
        await _cutscene_quest(cmd, 4614, "Cut5")

    if not badge:
        return

    if not await quest_progression(cmd, 4616):
        await equip_class(cmd)
        await cmd.ensure_accept_quest(4616)
        await hunt_item(cmd, "Mummy Defeated", 100, "mummies",
                        monster_name="Mummy")
        await cmd.sleep(2500)
        await cmd.ensure_turn_in_quest(4616)


async def main(cmd: Command) -> None:
    await story_line(cmd)


if __name__ == "__main__":
    from bot.standalone import run_standalone

    run_standalone(main)
