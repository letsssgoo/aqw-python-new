from core.command import Command
from bot.core_bots import equip_class, wait_for_item
from bot.core_story import kill_quest, map_item_quest, quest_progression
from templates.hunt import hunt_item

CHARRED = "charredpath"
RIFT = "therift"
UNDERGLADE = "underglade"


async def _goto(cmd: Command, map_name: str) -> None:
    while cmd.is_still_connected() and cmd.is_not_in_map(map_name):
        await cmd.join_map(map_name)


async def _accept(cmd: Command, quest_id: int) -> None:
    await cmd.ensure_accept_quest(quest_id)


async def the_destroyer(cmd: Command) -> None:
    if await cmd.is_completed_before(5847):
        return

    await map_item_quest(cmd, 5791, RIFT, 5228)
    await map_item_quest(cmd, 5803, CHARRED, 5248)

    if not await quest_progression(cmd, 5804):
        await _accept(cmd, 5804)
        await _goto(cmd, "crashsite")
        await cmd.get_map_item(5249, 1)
        await hunt_item(cmd, "Purified Xenon", 6, "crashsite",
                        monster_name="Dwakel Warrior")
        await cmd.ensure_turn_in_quest(5804)

    if not await quest_progression(cmd, 5805):
        await _accept(cmd, 5805)
        await _goto(cmd, CHARRED)
        await cmd.get_map_item(5256, 1)
        await hunt_item(cmd, "Noxious Fumes Eradicated", 5, CHARRED,
                        cell="r3", pad="Left",
                        monster_name="Noxious Fumes")
        await hunt_item(cmd, "Toxic Bile Eradicated", 5, CHARRED,
                        cell="r3", pad="Left", monster_name="Toxic Bile")
        await cmd.ensure_turn_in_quest(5805)

    if not await quest_progression(cmd, 5806):
        await _accept(cmd, 5806)
        await _goto(cmd, CHARRED)
        await cmd.get_map_item(5250, 6)
        await hunt_item(cmd, "Monster Stilled", 7, CHARRED,
                        monster_name="Ragewing")
        await cmd.ensure_turn_in_quest(5806)

    if not await quest_progression(cmd, 5807):
        await _accept(cmd, 5807)
        await _goto(cmd, CHARRED)
        await cmd.get_map_item(5251, 3)
        await hunt_item(cmd, "Treeant Felled", 6, CHARRED,
                        monster_name="Toxic Treeant")
        await cmd.ensure_turn_in_quest(5807)

    await kill_quest(cmd, 5808, CHARRED, "Infected Hare")

    if not await quest_progression(cmd, 5809):
        await _accept(cmd, 5809)
        await _goto(cmd, CHARRED)
        await cmd.get_map_item(5252, 6)
        await hunt_item(cmd, "Plague Spreaders Slain", 7, CHARRED,
                        monster_name="Plague Spreader")
        await cmd.ensure_turn_in_quest(5809)

    await map_item_quest(cmd, 5810, CHARRED, 5255)

    if not await quest_progression(cmd, 5811):
        await _accept(cmd, 5811)
        await _goto(cmd, RIFT)
        await cmd.get_map_item(5253, 4)
        await hunt_item(cmd, "Mana Bomb", 8, RIFT,
                        monster_name="Mana Chest")
        await cmd.ensure_turn_in_quest(5811)

    await kill_quest(cmd, 5812, CHARRED, "Toxic Wisteria")
    await map_item_quest(cmd, 5813, CHARRED, 5254)

    if not await quest_progression(cmd, 5819):
        await _accept(cmd, 5819)
        await hunt_item(cmd, "Toxin Destroyed", 10, CHARRED,
                        monster_name="Noxious Fumes")
        await cmd.ensure_turn_in_quest(5819)

    await kill_quest(cmd, 5820, CHARRED, "Plague Spreader")
    await kill_quest(cmd, 5821, CHARRED, "Infected Hare")
    await kill_quest(cmd, 5822, "farm", "Treeant")

    if not await quest_progression(cmd, 5823):
        await _accept(cmd, 5823)
        await hunt_item(cmd, 'Absorbent "Sand"', 8, "baconcat",
                        cell="r8", pad="Left",
                        monster_name="Litter Elemental")
        await cmd.ensure_turn_in_quest(5823)

    await equip_class(cmd, solo=True)
    await kill_quest(cmd, 5824, CHARRED, "Zognax")
    await kill_quest(cmd, 5830, CHARRED, "Ravenous Parasite")

    if not await quest_progression(cmd, 5831):
        await _accept(cmd, 5831)
        await hunt_item(cmd, "Sunstone", 3, "skytower", cell="r3",
                        pad="Bottom", monster_name="Sunstone")
        await hunt_item(cmd, "Moonstone", 3, "skytower", cell="r3",
                        pad="Bottom", monster_name="Moonstone")
        await hunt_item(cmd, "Star Sapphire", 3, "skytower", cell="r3",
                        pad="Bottom", monster_name="Star Sapphire")
        await cmd.ensure_turn_in_quest(5831)

    await kill_quest(cmd, 5832, "sewerpink", "Cutie Grumbley")

    if not await quest_progression(cmd, 5833):
        await _accept(cmd, 5833)
        if not await cmd.has_item("Black Metal Cold Brew"):
            cmd.add_drop("Black Metal Cold Brew")
            await _accept(cmd, 5834)
            await hunt_item(cmd, "Liquid Mana", 4, RIFT,
                            monster_name="Mana Chest")
            await hunt_item(cmd, 'Parasite "Spice"', 4, RIFT,
                            monster_name="Ravenous Parasite")
            await cmd.ensure_turn_in_quest(5834)
            await wait_for_item(cmd, "Black Metal Cold Brew")
        await cmd.ensure_turn_in_quest(5833)

    await map_item_quest(cmd, 5835, CHARRED, 5270)
    await kill_quest(cmd, 5836, CHARRED, "Pustulisk")
    await map_item_quest(cmd, 5837, UNDERGLADE, 5271)
    await kill_quest(cmd, 5838, UNDERGLADE,
                     ["Tree Nymph", "Forest Spirit"])
    await kill_quest(cmd, 5839, UNDERGLADE, "Slime Spore")

    if not await quest_progression(cmd, 5840):
        await _accept(cmd, 5840)
        await _goto(cmd, UNDERGLADE)
        await cmd.get_map_item(5272, 8)
        await hunt_item(cmd, "Essence of Nature", 8, UNDERGLADE,
                        monster_name="Forest Spirit")
        await cmd.ensure_turn_in_quest(5840)

    await kill_quest(cmd, 5841, UNDERGLADE, "Blackened Earth")
    await kill_quest(cmd, 5842, UNDERGLADE, "Luminous Fungus")

    if not await quest_progression(cmd, 5843):
        await _accept(cmd, 5843)
        await _goto(cmd, UNDERGLADE)
        await cmd.get_map_item(5273, 6)
        await hunt_item(cmd, "Elemental Earth", 6, UNDERGLADE,
                        monster_name="Forest Spirit")
        await cmd.ensure_turn_in_quest(5843)

    await kill_quest(cmd, 5844, UNDERGLADE, "Twisted Goblin")
    await kill_quest(cmd, 5845, UNDERGLADE, "Gemstone Elemental")
    await kill_quest(cmd, 5846, UNDERGLADE, "Lunamoss")
    await kill_quest(cmd, 5847, "extriki", "Extriki")


async def main(cmd: Command) -> None:
    await the_destroyer(cmd)


if __name__ == "__main__":
    from bot.standalone import run_standalone

    run_standalone(main)
