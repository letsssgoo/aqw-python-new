from core.command import Command
from bot.core_story import kill_quest, map_item_quest, quest_progression
from templates.hunt import hunt_item

CROWN = "dragoncrown"
MALOTH = "maloth"


async def _goto(cmd: Command, map_name: str) -> None:
    while cmd.is_still_connected() and cmd.is_not_in_map(map_name):
        await cmd.join_map(map_name)


async def envy(cmd: Command) -> None:
    if await cmd.is_completed_before(6005):
        return

    await map_item_quest(cmd, 5983, CROWN, 5420)
    await map_item_quest(cmd, 5984, CROWN, 5421)

    if not await quest_progression(cmd, 5985):
        await cmd.ensure_accept_quest(5985)
        await _goto(cmd, CROWN)
        await cmd.get_map_item(5422, 6)
        await hunt_item(cmd, "Fire Sprites Slain", 6, CROWN,
                        monster_name="Fire Sprite")
        await cmd.ensure_turn_in_quest(5985)

    if not await quest_progression(cmd, 5986):
        await cmd.ensure_accept_quest(5986)
        await hunt_item(cmd, "Llamas Rustled", 5, CROWN,
                        monster_name="Llama")
        await hunt_item(cmd, "Boars Rustled", 5, CROWN,
                        monster_name="Rampaging Boar")
        await cmd.ensure_turn_in_quest(5986)

    if not await quest_progression(cmd, 5987):
        await cmd.ensure_accept_quest(5987)
        await hunt_item(cmd, "Strong Rocks", 10, CROWN,
                        monster_name="Rock Elemental")
        await hunt_item(cmd, "Sticky Mud", 5, CROWN,
                        monster_name="Earth Elemental")
        await cmd.ensure_turn_in_quest(5987)

    await map_item_quest(cmd, 5988, CROWN, 5423)
    await map_item_quest(cmd, 5989, CROWN, 5424)

    for quest_id, monster in (
        (5990, "Torgat"),
        (5991, "Fressa"),
        (5992, "Radroth"),
        (5993, "Nizex"),
        (5994, "Tathu"),
        (5995, "Lanshen"),
        (5996, "Ashax"),
        (5997, "Letori"),
        (5998, "Nayzol"),
        (5999, "Zathas"),
        (6000, "Argo"),
    ):
        await kill_quest(cmd, quest_id, CROWN, monster)

    for quest_id, monster in (
        (6001, "Ukki"),
        (6002, "Kagan"),
        (6003, "Golgar"),
    ):
        await kill_quest(cmd, quest_id, MALOTH, monster)

    if not await quest_progression(cmd, 6004):
        await cmd.ensure_accept_quest(6004)
        await hunt_item(cmd, "Final Word", 1, MALOTH,
                        monster_name="Golgar")
        await hunt_item(cmd, "First Word", 1, MALOTH,
                        monster_name="Castle Guard")
        await hunt_item(cmd, "Second Word", 1, MALOTH,
                        monster_name="Scroll Keeper")
        await hunt_item(cmd, "Third Word", 1, MALOTH,
                        monster_name="Nervous Serf")
        await hunt_item(cmd, "Fourth Word", 1, MALOTH,
                        monster_name="Locked Chest")
        await cmd.ensure_turn_in_quest(6004)

    await kill_quest(cmd, 6005, MALOTH, "Maloth")


async def main(cmd: Command) -> None:
    await envy(cmd)


if __name__ == "__main__":
    from bot.standalone import run_standalone

    run_standalone(main)
