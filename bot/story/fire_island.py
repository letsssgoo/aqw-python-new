from core.command import Command
from bot.core_story import quest_progression
from templates.hunt import hunt_item


async def embersea(cmd: Command) -> None:
    if await cmd.is_completed_before(4055):
        return

    if not await quest_progression(cmd, 4054):
        await cmd.ensure_accept_quest(4054)
        await hunt_item(cmd, "Flame Soldier slain", 3, "embersea",
                        monster_name="Flame Soldier")
        await hunt_item(cmd, "Storm Scout slain", 3, "embersea",
                        monster_name="Storm Scout")
        await cmd.ensure_turn_in_quest(4054)

    if not await quest_progression(cmd, 4055):
        await cmd.ensure_accept_quest(4055)
        await cmd.join_map("embersea")
        await cmd.get_map_item(3153, 22)
        await hunt_item(cmd, "Living Lava slain", 4, "embersea",
                        monster_name="Living Lava")
        await cmd.ensure_turn_in_quest(4055)

    if cmd.get_player().is_member:
        if not await quest_progression(cmd, 4056):
            await cmd.ensure_accept_quest(4056)
            await hunt_item(cmd, "Coal Creeper slain", 5, "embersea",
                            monster_name="Coal Creeper")
            await hunt_item(cmd, "Pyradon slain", 2, "embersea",
                            monster_name="Pyradon")
            await hunt_item(cmd, "Fyresyn slain", 1, "embersea",
                            monster_name="Fyresyn")
            await cmd.ensure_turn_in_quest(4056)


async def main(cmd: Command) -> None:
    await embersea(cmd)


if __name__ == "__main__":
    from bot.standalone import run_standalone

    run_standalone(main)
