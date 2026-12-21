from core.command import Command
from templates.hunt import hunt_item


async def _farm_quest(
    cmd: Command,
    item_name: str,
    qty: int,
    quest_id: int,
    item_to_farm: list[dict],
) -> bool:
    while cmd.is_still_connected():
        if await cmd.has_item(item_name, qty):
            return True
        if not await cmd.ensure_accept_quest(quest_id):
            return False
        await farm_mats(cmd, item_to_farm)
        if not cmd.is_still_connected():
            return False
        if not await cmd.ensure_turn_in_quest(quest_id):
            return False
    return False


async def a_melody(cmd: Command, qty: int = 300):
    item_name = "A Melody"
    map_name = "astraviajudge"

    if await cmd.has_item(item_name, qty):
        await cmd.inv_to_bank(item_name)
        return

    cmd.add_drop(item_name)
    cmd.farming_logger(item_name, qty)

    if cmd.is_not_in_map(map_name):
        await cmd.join_map(map_name)

    item_to_farm = [
        {"item_name": "Brass", "qty": 10, "map_name": map_name, "cell": "r3", "pad": "Left", "monster_name": "*"},
        {"item_name": "Sinew", "qty": 10, "map_name": map_name, "cell": "r2", "pad": "Left", "monster_name": "*"},
        {"item_name": "Knight's Favor", "qty": 1, "map_name": map_name, "cell": "r11", "pad": "Left", "monster_name": "La", "is_solo": True},
    ]

    await _farm_quest(cmd, item_name, qty, 8396, item_to_farm)
    await cmd.inv_to_bank(item_name)


async def ancient_remnant(cmd: Command, qty: int = 300):
    item_name = "Ancient Remnant"
    map_name = "firstobservatory"

    if await cmd.has_item(item_name, qty):
        await cmd.inv_to_bank(item_name)
        return

    cmd.add_drop(item_name)
    cmd.farming_logger(item_name, qty)

    if cmd.is_not_in_map(map_name):
        await cmd.join_map(map_name)

    item_to_farm = [
        {"item_name": "Creature Samples", "qty": 6, "map_name": map_name, "cell": "r7", "pad": "Left", "monster_name": "Ancient Creature"},
        {"item_name": "Turret Pieces", "qty": 12, "map_name": map_name, "cell": "r6", "pad": "Left", "monster_name": "Ancient Turret"},
        {"item_name": "Alprecha Observed", "qty": 1, "map_name": map_name, "cell": "r10a", "pad": "Left", "monster_name": "id.13", "is_solo": True},
    ]

    await _farm_quest(cmd, item_name, qty, 8641, item_to_farm)
    await cmd.inv_to_bank(item_name)


async def astravian_medal(cmd: Command, qty: int = 300):
    item_name = "Astravian Medal"
    map_name = "astraviacastle"

    if await cmd.has_item(item_name, qty):
        await cmd.inv_to_bank(item_name)
        return

    cmd.add_drop(item_name)
    cmd.farming_logger(item_name, qty)

    if cmd.is_not_in_map(map_name):
        await cmd.join_map(map_name)

    item_to_farm = [
        {"item_name": "Defaced Portrait", "qty": 10, "map_name": map_name, "cell": "r3", "pad": "Left", "monster_name": "Creature 27"},
        {"item_name": "Smashed Sculpture", "qty": 4, "map_name": map_name, "cell": "r6", "pad": "Left", "monster_name": "Creature 20"},
        {"item_name": "Burned Banana", "qty": 1, "map_name": map_name, "cell": "r11", "pad": "Left", "monster_name": "The Sun", "is_solo": True},
    ]

    await _farm_quest(cmd, item_name, qty, 8257, item_to_farm)
    await cmd.inv_to_bank(item_name)


async def bounty_hunter_dubloon(cmd: Command, qty: int = 300):
    item_name = "Bounty Hunter Dubloon"
    map_name = "dreadspace"

    if await cmd.has_item(item_name, qty):
        await cmd.inv_to_bank(item_name)
        return

    cmd.add_drop(item_name)
    cmd.farming_logger(item_name, qty)

    if cmd.is_not_in_map(map_name):
        await cmd.join_map(map_name)

    item_to_farm = [
        {"item_name": "Trobble Captured", "qty": 1, "map_name": map_name, "cell": None, "pad": "Left", "monster_name": "id.48", "is_solo": True},
    ]

    await _farm_quest(cmd, item_name, qty, 9394, item_to_farm)
    await cmd.inv_to_bank(item_name)


async def darkons_receipts_binky(cmd: Command, qty: int = 222, escape_while: bool = False):
    item_name = "Darkon's Receipt"
    map_name = "doomvault"

    if await cmd.has_item(item_name, qty):
        await cmd.inv_to_bank(item_name)
        return

    cmd.add_drop(item_name)
    cmd.farming_logger(item_name, qty)

    if cmd.is_not_in_map(map_name):
        await cmd.join_map(map_name)

    if cmd.is_in_bank("Ingredients?"):
        await cmd.bank_to_inv("Ingredients?")
    cmd.add_drop("Ingredients?")

    solo_class = cmd.get_solo_class()
    enough_people = False
    member = bool(cmd.get_player().is_member)

    await cmd.jump_cell("r5", "Left")

    while cmd.is_still_connected():
        if await cmd.has_item(item_name, qty):
            break

        if cmd.bot.strMapName.lower() == map_name:
            while cmd.is_still_connected() and cmd.bot.player.CELL != "r5":
                await cmd.jump_cell("r5", "Left")
                await cmd.sleep(5000)
            enough_people = cmd.wait_count_player(3)

        if not enough_people and not member and escape_while:
            return

        if not await cmd.ensure_accept_quest(7325):
            return

        if not enough_people and member:
            if solo_class:
                await cmd.equip_item(solo_class)
            await hunt_item(
                cmd=cmd,
                item_name="Ingredients?",
                item_qty=22,
                map_name="ultravoid",
                cell=None,
                pad="Left",
                monster_name="Ultra Kathool",
                farming_logger=True,
                is_temp=True,
            )
        else:
            if solo_class:
                await cmd.equip_item(solo_class)
            await hunt_item(
                cmd=cmd,
                item_name="Ingredients?",
                item_qty=22,
                map_name=map_name,
                cell="r5",
                pad="Left",
                monster_name="Binky",
                farming_logger=True,
                is_temp=True,
            )

        if not await cmd.ensure_turn_in_quest(7325):
            return

    await cmd.inv_to_bank(item_name)


async def darkons_receipts_tower_of_doom(cmd: Command, qty: int = 222):
    item_name = "Darkon's Receipt"
    map_name = "towerofdoom7"

    if await cmd.has_item(item_name, qty):
        await cmd.inv_to_bank(item_name)
        return

    cmd.add_drop(item_name)
    cmd.farming_logger(item_name, qty)

    if cmd.is_not_in_map(map_name):
        await cmd.join_map(map_name)

    if cmd.is_in_bank("Banana"):
        await cmd.bank_to_inv("Banana")
    cmd.add_drop("Banana")

    item_to_farm = [
        {"item_name": "Banana", "qty": 22, "map_name": map_name, "cell": "r5", "pad": "Left", "monster_name": "*", "is_solo": False},
    ]

    await _farm_quest(cmd, item_name, qty, 7324, item_to_farm)
    await cmd.inv_to_bank(item_name)


async def darkons_receipts_arcangrove(cmd: Command, qty: int = 222):
    item_name = "Darkon's Receipt"
    map_name = "arcangrove"

    if await cmd.has_item(item_name, qty):
        await cmd.inv_to_bank(item_name)
        return

    cmd.add_drop(item_name)
    cmd.farming_logger(item_name, qty)

    if cmd.is_not_in_map(map_name):
        await cmd.join_map(map_name)

    farm_class = cmd.get_farm_class()
    if farm_class:
        await cmd.equip_item(farm_class)

    banana_item = cmd.bot.player.get_item_inventory_by_id(52924)
    if banana_item:
        await cmd.sell_item(banana_item.item_name, qty=banana_item.qty)

    if cmd.is_in_bank("Banana"):
        await cmd.bank_to_inv("Banana")
    cmd.add_drop("Banana")

    item_to_farm = [
        {"item_name": "Banana", "qty": 22, "map_name": map_name, "cell": "LeftBack", "pad": "Left", "monster_name": "*", "is_solo": False},
    ]

    await _farm_quest(cmd, item_name, qty, 7324, item_to_farm)
    await cmd.inv_to_bank(item_name)


async def las_gratitude(cmd: Command, qty: int = 300):
    item_name = "La's Gratitude"
    map_name = "astravia"

    if await cmd.has_item(item_name, qty):
        await cmd.inv_to_bank(item_name)
        return

    cmd.add_drop(item_name)
    cmd.farming_logger(item_name, qty)

    if cmd.is_not_in_map(map_name):
        await cmd.join_map(map_name)

    item_to_farm = [
        {"item_name": "Broken Dog Tag", "qty": 20, "map_name": map_name, "cell": "r6", "pad": "Left", "monster_name": "Creature 27", "is_solo": True},
        {"item_name": "Intact Dog Tag", "qty": 5, "map_name": map_name, "cell": "r6", "pad": "Left", "monster_name": "Creature 27", "is_solo": True},
    ]

    await _farm_quest(cmd, item_name, qty, 8001, item_to_farm)
    await cmd.inv_to_bank(item_name)


async def mourning_flower(cmd: Command, qty: int = 1000, scale_qty: int = 1000):
    item_name = "Mourning Flower"
    scale_name = "Jus Divinum Scale"
    map_name = "genesisgarden"

    if await cmd.has_item(item_name, qty) and await cmd.has_item(scale_name, scale_qty):
        await cmd.inv_to_bank([item_name, scale_name])
        return

    cmd.add_drop([item_name, scale_name])
    cmd.farming_logger(item_name, qty)
    cmd.farming_logger(scale_name, scale_qty)

    if cmd.is_not_in_map(map_name):
        await cmd.join_map(map_name)

    item_to_farm = [
        {"item_name": "Beast Subject", "qty": 7, "map_name": map_name, "cell": "r5", "pad": "Left", "monster_name": "Long-eared Beast"},
        {"item_name": "Humanoid Subject", "qty": 7, "map_name": map_name, "cell": "r9", "pad": "Left", "monster_name": "Undead Humanoid"},
        {"item_name": "Replacement Parts", "qty": 7, "map_name": map_name, "cell": "r11", "pad": "Left", "monster_name": "Ancient Mecha", "is_solo": True},
    ]

    while cmd.is_still_connected():
        if await cmd.has_item(item_name, qty) and await cmd.has_item(scale_name, scale_qty):
            break
        if not await cmd.ensure_accept_quest(8688):
            return
        await farm_mats(cmd, item_to_farm)
        if not cmd.is_still_connected():
            return
        if not await cmd.ensure_turn_in_quest(8688):
            return

    await cmd.inv_to_bank([item_name, scale_name])


async def sukis_prestige(cmd: Command, qty: int = 300):
    item_name = "Suki's Prestige"
    map_name = "astraviapast"

    if await cmd.has_item(item_name, qty):
        await cmd.inv_to_bank(item_name)
        return

    cmd.add_drop(item_name)
    cmd.farming_logger(item_name, qty)

    if cmd.is_not_in_map(map_name):
        await cmd.join_map(map_name)

    item_to_farm = [
        {"item_name": "Regulus' Rematch Won", "qty": 1, "map_name": map_name, "cell": "r6", "pad": "Left", "monster_name": "Regulus", "is_solo": True},
        {"item_name": "Titania's Rematch Won", "qty": 1, "map_name": map_name, "cell": "r7", "pad": "Left", "monster_name": "Titania", "is_solo": True},
        {"item_name": "Aurola's Rematch Won", "qty": 1, "map_name": map_name, "cell": "r8", "pad": "Left", "monster_name": "Aurola", "is_solo": True},
        {"item_name": "Soldiers Trained", "qty": 8, "map_name": map_name, "cell": "r4", "pad": "Left", "monster_name": "Astravian Soldier"},
    ]

    await _farm_quest(cmd, item_name, qty, 8602, item_to_farm)
    await cmd.inv_to_bank(item_name)


async def unfinished_musical_score(cmd: Command, qty: int = 300):
    item_name = "Unfinished Musical Score"
    map_name = "theworld"

    if await cmd.has_item(item_name, qty):
        await cmd.inv_to_bank(item_name)
        return

    cmd.add_drop(item_name)
    cmd.farming_logger(item_name, qty)

    if cmd.is_not_in_map(map_name):
        await cmd.join_map(map_name)

    solo_class = cmd.get_solo_class()
    if solo_class:
        await cmd.equip_item(solo_class)

    await hunt_item(
        cmd=cmd,
        item_name=item_name,
        item_qty=qty,
        map_name=map_name,
        cell="r9",
        pad="Left",
        monster_name="Encore Darkon",
        farming_logger=True,
        is_temp=False,
    )

    await cmd.inv_to_bank(item_name)


async def bandits_correspondence(cmd: Command, qty: int = 3000):
    item_name = "Bandit's Correspondence"
    map_name = "eridanipast"

    if await cmd.has_item(item_name, qty):
        await cmd.inv_to_bank(item_name)
        return

    cmd.add_drop(item_name)
    cmd.farming_logger(item_name, qty)

    if cmd.is_not_in_map(map_name):
        await cmd.join_map(map_name)

    item_to_farm = [
        {"item_name": "Dogs Confiscated", "qty": 12, "map_name": map_name, "cell": "r3", "pad": "Left", "monster_name": "Dog"},
        {"item_name": "Bandit Contraband", "qty": 12, "map_name": map_name, "cell": "r9", "pad": "Left", "monster_name": "Bandit"},
        {"item_name": "Seraphic Sparred", "qty": 1, "map_name": map_name, "cell": "r10", "pad": "Left", "monster_name": "id.19", "is_solo": True},
    ]

    await _farm_quest(cmd, item_name, qty, 8531, item_to_farm)
    await cmd.inv_to_bank(item_name)


async def teeth(cmd: Command, qty: int = 300):
    item_name = "Teeth"
    map_name = "eridani"

    if await cmd.has_item(item_name, qty):
        await cmd.inv_to_bank(item_name)
        return

    cmd.add_drop(item_name)
    cmd.farming_logger(item_name, qty)

    if cmd.is_not_in_map(map_name):
        await cmd.join_map(map_name)

    item_to_farm = [
        {"item_name": "Tooth", "qty": 28, "map_name": map_name, "cell": None, "pad": "Left", "monster_name": "Wolf-Like Creature", "is_solo": True},
        {"item_name": "Wisdom Tooth", "qty": 4, "map_name": map_name, "cell": "r4", "pad": "Left", "monster_name": "Creature 15", "is_solo": True},
    ]

    await _farm_quest(cmd, item_name, qty, 7780, item_to_farm)
    await cmd.inv_to_bank(item_name)


async def farm_mats(cmd: Command, item_to_farm: list[dict]):
    for item in item_to_farm:
        if not cmd.is_still_connected():
            return
        is_solo = item.get("is_solo", False)
        if is_solo:
            solo_class = cmd.get_solo_class()
            if solo_class:
                await cmd.equip_item(solo_class)
        else:
            farm_class = cmd.get_farm_class()
            if farm_class:
                await cmd.equip_item(farm_class)
        await hunt_item(
            cmd=cmd,
            item_name=item["item_name"],
            item_qty=item["qty"],
            cell=item.get("cell"),
            pad=item.get("pad", "Left"),
            map_name=item["map_name"],
            monster_name=item.get("monster_name", "*"),
            farming_logger=True,
            is_temp=item.get("is_temp", True),
        )
