from bot.core_advanced import buy_item as adv_buy_item
from bot.core_advanced import rank_up_class
from bot.core_bots import buy_item, equip_class, wait_for_item
from bot.core_farms import farm_experience
from bot.nation.core_nation import (
    BAG_DROPS,
    approval_and_favor,
    farm_blood_gem,
    farm_dark_crystal_shard,
    farm_gem_of_nulgath,
    farm_tainted_gem,
    farm_totem_of_nulgath,
    farm_uni13_quest,
)
from bot.nation.various.void_paladin import void_auras
from core.command import Command
from templates.hunt import hunt_item

ARCHFIEND = "ArchFiend"
ABYSSAL_CONTRACT = "Abyssal Contract"


async def abyssal_contract(cmd: Command) -> None:
    if await cmd.has_item(ABYSSAL_CONTRACT):
        return
    cmd.add_drop(list(BAG_DROPS) + [ABYSSAL_CONTRACT])
    await farm_experience(cmd, 50)
    await cmd.ensure_accept_quest(8476)
    await farm_uni13_quest(cmd, 3)
    await adv_buy_item(cmd, 1951, "Pink Star Diamond of Nulgath", map_name="tercessuinotlim")
    await hunt_item(cmd, "Immortal Joe's Black Star", 1, "mercutio", monster_name="Mercutio", is_temp=False)
    if not await cmd.has_item("Abyssal Star"):
        await farm_dark_crystal_shard(cmd, 200)
        await farm_tainted_gem(cmd, 300)
        await farm_gem_of_nulgath(cmd, 200)
        await buy_item(cmd, 456, "Abyssal Star", map_name="evilwarnul")
    await adv_buy_item(cmd, 1951, "Gold Star of Avarice", map_name="tercessuinotlim")
    if not await cmd.has_item("Blood Star of the Archfiend"):
        await farm_blood_gem(cmd, 20)
        await farm_totem_of_nulgath(cmd, 8)
        if not await cmd.has_item("Sepulchure's DoomKnight Armor"):
            await void_auras(cmd, 2)
        else:
            await void_auras(cmd, 2)
        await approval_and_favor(cmd, 0, 999)
        await buy_item(cmd, 1206, "Blood Star of the Archfiend", map_name="shadowblast")
    await equip_class(cmd, solo=True)
    await hunt_item(cmd, "Dirtlicker Demoted", 1, "fiendshard", monster_name="Dirtlicker", is_temp=False)
    await cmd.ensure_turn_in_quest(8476)
    await wait_for_item(cmd, ABYSSAL_CONTRACT)


async def get_archfiend(cmd: Command, rank_up: bool = True) -> None:
    if await cmd.has_item(ARCHFIEND):
        if rank_up:
            await rank_up_class(cmd, ARCHFIEND)
        return
    await abyssal_contract(cmd)
    await buy_item(cmd, 695, 18894, map_name="tercessuinotlim", shop_item_id=1925)
    if rank_up:
        await rank_up_class(cmd, ARCHFIEND)


async def main(cmd: Command) -> None:
    await get_archfiend(cmd)
