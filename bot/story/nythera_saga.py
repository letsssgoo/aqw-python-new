from core.command import Command
from bot.core_story import kill_quest, map_item_quest, quest_progression
from templates.hunt import hunt_item

NORTHLANDS = "northlands"
KING_COAL = "kingcoal"
SWALLOWED = "swallowed"
BLINDING_SNOW = "blindingsnow"
VOID = "void"


async def _goto(cmd: Command, map_name: str) -> None:
    while cmd.is_still_connected() and cmd.is_not_in_map(map_name):
        await cmd.join_map(map_name)


async def northlands(cmd: Command) -> None:
    if await cmd.is_completed_before(444):
        return

    if not await quest_progression(cmd, 437):
        await cmd.ensure_accept_quest(437)
        await _goto(cmd, NORTHLANDS)
        await cmd.get_map_item(77, 1)
        await hunt_item(cmd, "Code Notes", 1, NORTHLANDS,
                        monster_name="Snow Golem")
        await cmd.ensure_turn_in_quest(437)

    await kill_quest(cmd, 438, NORTHLANDS, "Snow Golem")

    if not await quest_progression(cmd, 439):
        await cmd.ensure_accept_quest(439)
        await hunt_item(cmd, "Second Combination Number 3", 1, NORTHLANDS,
                        monster_name="Snow Golem")
        await hunt_item(cmd, "Third Combination Number 4", 1, NORTHLANDS,
                        monster_name="Snow Golem")
        await hunt_item(cmd, "Fourth Combination Number 7", 1, NORTHLANDS,
                        monster_name="Snow Golem")
        await cmd.ensure_turn_in_quest(439)

    await kill_quest(cmd, 440, NORTHLANDS, "Snow Golem")
    await map_item_quest(cmd, 8690, NORTHLANDS, 80)
    await map_item_quest(cmd, 8689, NORTHLANDS, 10205)
    await kill_quest(cmd, 443, NORTHLANDS, "Water Draconian")
    await kill_quest(cmd, 444, NORTHLANDS, "Aisha's Drake")


async def king_coal(cmd: Command) -> None:
    if await cmd.is_completed_before(449):
        return

    if not await quest_progression(cmd, 447):
        await cmd.ensure_accept_quest(447)
        await hunt_item(cmd, "Yellow Snow Syrup Bottle", 2, KING_COAL,
                        monster_name="Snow Golem")
        await hunt_item(cmd, "Shaved Ice Bundle", 8, KING_COAL,
                        monster_name="Snow Golem")
        await cmd.ensure_turn_in_quest(447)

    await kill_quest(cmd, 448, KING_COAL, "Snow Golem")
    await kill_quest(cmd, 449, KING_COAL, "Snow Golem")


async def swallowed(cmd: Command) -> None:
    if await cmd.is_completed_before(455):
        return

    for quest_id in (450, 451, 452, 453, 454):
        await kill_quest(cmd, quest_id, SWALLOWED, "Germs")
    await kill_quest(cmd, 455, SWALLOWED, "Rhinovirus")


async def blinding_snow(cmd: Command) -> None:
    if await cmd.is_completed_before(900):
        return

    if not await quest_progression(cmd, 898):
        await cmd.ensure_accept_quest(898)
        if not await cmd.has_item("C.P.S."):
            cmd.add_drop("C.P.S.")
            await _goto(cmd, BLINDING_SNOW)
            await cmd.get_map_item(233, 10)
            await _goto(cmd, NORTHLANDS)
            await cmd.get_map_item(235, 1)
        await cmd.ensure_turn_in_quest(898)

    await kill_quest(cmd, 899, BLINDING_SNOW, "Nythera")
    await kill_quest(cmd, 900, BLINDING_SNOW, "Chaorrupted Wolf")


async def void(cmd: Command) -> None:
    if await cmd.is_completed_before(904):
        return

    await kill_quest(cmd, 901, VOID, "Void Larva")
    await kill_quest(cmd, 902, VOID, "Void Elemental")

    if not await quest_progression(cmd, 903):
        await cmd.ensure_accept_quest(903)
        for item in ("Red Void Sphere", "Blue Void Sphere",
                     "Green Void Sphere", "Yellow Void Sphere"):
            await hunt_item(cmd, item, 1, "palooza",
                            monster_name="Discordia", is_temp=False)
        await cmd.ensure_turn_in_quest(903)

    await kill_quest(cmd, 904, VOID, "Void Dragon")


async def do_all(cmd: Command) -> None:
    if await cmd.is_completed_before(904):
        return
    await northlands(cmd)
    await king_coal(cmd)
    await swallowed(cmd)
    await blinding_snow(cmd)
    await void(cmd)


async def main(cmd: Command) -> None:
    await do_all(cmd)


if __name__ == "__main__":
    from bot.standalone import run_standalone

    run_standalone(main)
