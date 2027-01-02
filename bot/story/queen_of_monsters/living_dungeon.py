from core.command import Command
from bot.core_bots import wait_for_item
from bot.core_story import chain_quest, kill_quest, quest_progression
from templates.hunt import hunt_item

MAP = "livingdungeon"
DROPS = (
    "Wooden Ring",
    "Salad!",
    "Weeping Widowmaker Bone",
    "Chia in a pot!",
    "Fairy Phone",
    "Vulchurion Quill",
    "Drayko's Medallion",
    "Giant Dakka Fang",
)


async def _manual(cmd: Command, quest_id: int, item: str, qty: int,
                  monster: str) -> None:
    if await quest_progression(cmd, quest_id):
        return
    await cmd.ensure_accept_quest(quest_id)
    await hunt_item(cmd, item, qty, MAP, monster_name=monster)
    await cmd.ensure_turn_in_quest(quest_id)


async def living_dungeon_story(cmd: Command) -> None:
    if await cmd.is_completed_before(4384):
        return

    await chain_quest(cmd, 4348)
    await kill_quest(cmd, 4349, MAP, "Root of Evil")
    await kill_quest(cmd, 4350, MAP, "Seed Spitter")
    await _manual(cmd, 4351, "It's a CLUE!", 10, "Evil Plant Horror")
    await kill_quest(cmd, 4352, MAP, "Weeping Widowmaker")
    await kill_quest(cmd, 4353, MAP, "Chia Warrior")

    if not await quest_progression(cmd, 4354):
        await cmd.ensure_accept_quest(4354)
        await hunt_item(cmd, "Titan Decay defeated", 5, MAP,
                        monster_name="Titan Decay")
        await hunt_item(cmd, "Seed Spitter de-seeded", 5, MAP,
                        monster_name="Seed Spitter")
        await hunt_item(cmd, "Evil Plant Horror defeated", 5, MAP,
                        monster_name="Evil Plant Horror")
        await cmd.ensure_turn_in_quest(4354)

    await kill_quest(cmd, 4355, MAP, "Evil Tree Faerie")
    await kill_quest(cmd, 4356, MAP, "Vulchurion")
    await _manual(cmd, 4357, "Magic Tree Bark", 10, "Evil Plant Horror")
    await _manual(cmd, 4358, "Titan's Heart", 1, "Evil Plant Horror")
    await kill_quest(cmd, 4359, MAP, "Drayko")
    await _manual(cmd, 4360, "Monsters defeated", 15, "Evil Plant Horror")
    await _manual(cmd, 4361, "Tree Titan Brain Chunk", 10, "Evil Plant Horror")
    await kill_quest(cmd, 4362, "treetitanbattle", "Dakka the Dire Dragon")
    await kill_quest(cmd, 4363, MAP, "Lil' Poot")
    await kill_quest(cmd, 4364, MAP, "Epic Drop")

    cmd.add_drop(DROPS)

    if not await cmd.has_item("Drayko's Medallion"):
        await cmd.ensure_accept_quest(4383)
        if not await cmd.has_item("Vulchurion Quill"):
            await cmd.ensure_accept_quest(4382)
            if not await cmd.has_item("Fairy Phone"):
                await cmd.ensure_accept_quest(4381)
                if not await cmd.has_item("Chia in a pot!"):
                    await cmd.ensure_accept_quest(4380)
                    if not await cmd.has_item("Weeping Widowmaker Bone"):
                        await cmd.ensure_accept_quest(4379)
                        if not await cmd.has_item("Salad!"):
                            await cmd.ensure_accept_quest(4378)
                            if not await cmd.has_item("Wooden Ring"):
                                await cmd.ensure_accept_quest(4377)
                                await hunt_item(cmd, "Wooden Ring Piece", 5, MAP,
                                                monster_name="Root of Evil")
                                await cmd.ensure_turn_in_quest(4377)
                                await wait_for_item(cmd, "Wooden Ring")
                                await cmd.sleep(1000)
                            await hunt_item(cmd, "Evil Plant Horror Leaf", 6, MAP,
                                            monster_name="Evil Plant Horror")
                            await cmd.ensure_turn_in_quest(4378)
                            await wait_for_item(cmd, "Salad!")
                            await cmd.sleep(1000)
                        await hunt_item(cmd, "Widowmaker deboned", 5, MAP,
                                        monster_name="Weeping Widowmaker")
                        await cmd.ensure_turn_in_quest(4379)
                        await wait_for_item(cmd, "Weeping Widowmaker Bone")
                        await cmd.sleep(1000)
                    await hunt_item(cmd, "Chia Warrior defeated", 3, MAP,
                                    monster_name="Chia Warrior")
                    await cmd.ensure_turn_in_quest(4380)
                    await wait_for_item(cmd, "Chia in a pot!")
                    await cmd.sleep(1000)
                await hunt_item(cmd, "Fairy Purse", 5, MAP,
                                monster_name="Evil Tree Faerie")
                await cmd.ensure_turn_in_quest(4381)
                await wait_for_item(cmd, "Fairy Phone")
                await cmd.sleep(1000)
            await hunt_item(cmd, "Vulchurion Feather", 3, MAP,
                            monster_name="Vulchurion")
            await cmd.ensure_turn_in_quest(4382)
            await wait_for_item(cmd, "Vulchurion Quill")
            await cmd.sleep(1000)
        await hunt_item(cmd, "Drayko Defeated... again", 1, MAP,
                        monster_name="Drayko")
        await cmd.ensure_turn_in_quest(4383)
        await wait_for_item(cmd, "Drayko's Medallion")
        await cmd.sleep(1000)

    if not await quest_progression(cmd, 4384):
        await cmd.ensure_accept_quest(4384)
        await hunt_item(cmd, "Dakka Defeated... again", 1, "treetitanbattle",
                        monster_name="Dakka the Dire Dragon")
        await cmd.ensure_turn_in_quest(4384)


async def main(cmd: Command) -> None:
    await living_dungeon_story(cmd)


if __name__ == "__main__":
    from bot.standalone import run_standalone

    run_standalone(main)
