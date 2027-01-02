from core.command import Command
from bot.core_story import (CustomError, item_id_by_name, map_item_quest,
                            quest_progression)
from templates.hunt import hunt_item, hunt_item_by_id

MAP = "necrodungeon"


async def _goto(cmd: Command, map_name: str) -> None:
    while cmd.is_still_connected() and cmd.is_not_in_map(map_name):
        await cmd.join_map(map_name)


async def necropolis_dungeon(cmd: Command) -> None:
    if await cmd.is_completed_before(2061):
        return

    if not await quest_progression(cmd, 2044):
        await cmd.ensure_accept_quest(2044)
        await hunt_item(cmd, "1 Floor Descended", 10, MAP, cell="r6",
                        pad="Down", monster_name="*")
        await cmd.ensure_turn_in_quest(2044)

    if not await quest_progression(cmd, 2045):
        await cmd.ensure_accept_quest(2045)
        await _goto(cmd, MAP)
        await cmd.get_map_item(1001, 1)
        await hunt_item(cmd, "Necropolis Soldier Slain", 7, MAP,
                        monster_name="Necropolis Soldier")
        await cmd.ensure_turn_in_quest(2045)

    await map_item_quest(cmd, 2046, MAP, [(1015, 5), (1002, 1)])

    if not await quest_progression(cmd, 2047):
        await cmd.ensure_accept_quest(2047)
        await _goto(cmd, MAP)
        await cmd.get_map_item(1003, 1)
        await hunt_item(cmd, "Slime Sentry Squished", 8, MAP,
                        monster_name="Slimeskull")
        await cmd.ensure_turn_in_quest(2047)

    if not await quest_progression(cmd, 2048):
        await cmd.ensure_accept_quest(2048)
        await _goto(cmd, MAP)
        await cmd.get_map_item(1004, 1)
        await hunt_item(cmd, "Slimed Elevator Key", 1, MAP,
                        monster_name="Necropolis Soldier")
        await hunt_item(cmd, "Ghoul Guardian Slain", 4, MAP,
                        monster_name="Ghoul")
        await cmd.ensure_turn_in_quest(2048)

    if not await quest_progression(cmd, 2049):
        await cmd.ensure_accept_quest(2049)
        await hunt_item(cmd, "1 Floor Descended", 10, MAP, cell="r11",
                        pad="Down", monster_name="*")
        await cmd.ensure_turn_in_quest(2049)

    if not await quest_progression(cmd, 2050):
        await cmd.ensure_accept_quest(2050)
        await _goto(cmd, MAP)
        await cmd.get_map_item(1005, 1)
        await cmd.get_map_item(1016, 3)
        await hunt_item(cmd, "Suspicious Slime Bribed", 3, MAP,
                        monster_name="Slimeskull")
        await hunt_item(cmd, "Suspicious Soldier Bribed", 4, MAP,
                        monster_name="Necropolis Soldier")
        await cmd.ensure_turn_in_quest(2050)

    await map_item_quest(cmd, 2051, MAP, [(1017, 5), (1006, 1)])

    if not await quest_progression(cmd, 2052):
        await cmd.ensure_accept_quest(2052)
        await _goto(cmd, MAP)
        await cmd.get_map_item(1007, 1)
        await hunt_item(cmd, "Vial of Slime Scent", 9, MAP,
                        monster_name="Slimeskull")
        await cmd.ensure_turn_in_quest(2052)

    if not await quest_progression(cmd, 2053):
        await cmd.ensure_accept_quest(2053)
        await _goto(cmd, MAP)
        await cmd.get_map_item(1008, 1)
        await hunt_item(cmd, "Doomcrawler Destroyed", 1, MAP,
                        monster_name="Doom Crawler")
        await cmd.ensure_turn_in_quest(2053)

    if not await quest_progression(cmd, 2054):
        await cmd.ensure_accept_quest(2054)
        await _goto(cmd, MAP)
        await cmd.get_map_item(1009, 1)
        await cmd.get_map_item(1018, 8)
        await hunt_item(cmd, "Chunk of Crawler Food", 8, MAP,
                        monster_name="Ghoul")
        await cmd.ensure_turn_in_quest(2054)

    if not await quest_progression(cmd, 2055):
        await cmd.ensure_accept_quest(2055)
        await _goto(cmd, MAP)
        await cmd.get_map_item(1010, 1)
        await hunt_item(cmd, "Bony Elevator Key", 1, MAP,
                        monster_name="Necropolis Soldier")
        await cmd.ensure_turn_in_quest(2055)

    if not await quest_progression(cmd, 2056):
        await cmd.ensure_accept_quest(2056)
        await hunt_item(cmd, "1 Floor Descended", 10, MAP, cell="r18",
                        pad="Down", monster_name="*")
        await cmd.ensure_turn_in_quest(2056)

    await map_item_quest(cmd, 2057, MAP, [(1016, 5), (1011, 1)])

    if not await quest_progression(cmd, 2058):
        await cmd.ensure_accept_quest(2058)
        await _goto(cmd, MAP)
        await cmd.get_map_item(1012, 1)
        await hunt_item(cmd, "Soldier Swayed", 7, MAP,
                        monster_name="Necropolis Soldier")
        await cmd.ensure_turn_in_quest(2058)

    await map_item_quest(cmd, 2059, MAP, [(1019, 5), (1013, 1)])

    if not await cmd.is_completed_before(2060):
        await cmd.ensure_accept_quest(2060)
        for monster_map_id, item in (
            (49, "Dracolich Head 1 Defeated!"),
            (50, "Dracolich Head 2 Defeated!"),
            (46, "Dracolich Head 3 Defeated!"),
            (47, "Dracolich Head 4 Defeated!"),
            (48, "Dracolich Head 5 Defeated!"),
        ):
            item_id = item_id_by_name(cmd, 2060, item)
            if item_id is None:
                raise CustomError(f"quest 2060 does not name {item!r}")
            await hunt_item_by_id(cmd, item_id, 1, MAP,
                                  monster_map_id=monster_map_id)
        await cmd.ensure_turn_in_quest(2060)

    await map_item_quest(cmd, 2061, MAP, 1020)


async def main(cmd: Command) -> None:
    await necropolis_dungeon(cmd)


if __name__ == "__main__":
    from bot.standalone import run_standalone

    run_standalone(main)
