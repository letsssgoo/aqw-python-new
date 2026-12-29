from bot.core_advanced import buy_item as adv_buy_item
from bot.core_bots import equip_class, wait_for_item
from core.command import Command
from templates.hunt import hunt_item

SHOP_MAP = "timeinn"
SHOP_ID = 2010
TARGET = "Exalted Apotheosis"
PAIRS = (
    ("Apostate Alpha", "Thaumaturgus Alpha"),
    ("Apostate Omega", "Thaumaturgus Omega"),
    ("Apostate Ultima", "Thaumaturgus Ultima"),
    ("Exalted Penultima", "Exalted Unity"),
)


def _requirements(entry):
    turnin = (getattr(entry, "raw", {}) or {}).get("turnin") or []
    if turnin:
        return [
            (str(req.get("sName", "") or ""), int(req.get("iQty", 0) or 0),
             bool(req.get("bTemp", False)))
            for req in turnin if isinstance(req, dict)
        ]
    return [(name, qty, False) for _item_id, name, qty in getattr(entry, "merge_requirements", [])]


async def pre_reqs(cmd: Command) -> None:
    await cmd.join_map(SHOP_MAP)
    if not await cmd.ensure_load_shop(SHOP_ID):
        cmd.bot.log(f"ExaltedApotheosisPreReqs: shop {SHOP_ID} could not be loaded.")
        return
    shop = cmd.get_loaded_shop(SHOP_ID)
    if shop is None:
        return
    by_name = {item.s_name.strip().lower(): item for item in shop.items}
    target_entry = by_name.get(TARGET.lower())
    await equip_class(cmd)
    missing = {}
    while cmd.is_still_connected() and not await cmd.has_item(TARGET):
        obtained = False
        for pair in PAIRS:
            if all(await cmd.has_item(wep) for wep in pair):
                cmd.bot.log(f"Pair already owned: {', '.join(pair)}")
                continue
            for wep in pair:
                if await cmd.has_item(wep):
                    cmd.bot.log(f"Already owned: {wep}")
                    continue
                cmd.bot.log(f"Working on: {wep}")
                wep_data = by_name.get(wep.lower())
                if wep_data is None:
                    continue
                reqs = _requirements(wep_data)
                if reqs:
                    can_buy = True
                    for req_name, req_qty, req_temp in reqs:
                        if await cmd.has_item(req_name, req_qty):
                            continue
                        if req_name == "Exalted Node":
                            await hunt_item(cmd, req_name, req_qty, SHOP_MAP, cell="r3", pad="Bottom", monster_name="*", is_temp=req_temp)
                        elif req_name == "Exalted Artillery Shard":
                            await hunt_item(cmd, req_name, req_qty, SHOP_MAP, monster_name="The Engineer", is_temp=req_temp)
                        elif req_name == "Exalted Relic Piece":
                            await hunt_item(cmd, req_name, req_qty, SHOP_MAP, monster_name="The Warden", is_temp=req_temp)
                        elif req_name == "Exalted Forgemetal":
                            await hunt_item(cmd, req_name, req_qty, SHOP_MAP, monster_name="Ezrajal", is_temp=req_temp)
                        else:
                            missing[req_name] = req_qty
                            can_buy = False
                    cmd.bot.log("Can complete: " + ("\u2713" if can_buy else "\u274c"))
                    if can_buy and all(await cmd.has_item(name, qty) for name, qty, _temp in reqs):
                        await adv_buy_item(cmd, SHOP_ID, wep, map_name=SHOP_MAP)
                    if await cmd.has_item(TARGET):
                        obtained = True
                        break
            if obtained or await cmd.has_item(TARGET):
                break
        if await cmd.has_item(TARGET):
            cmd.bot.log("Congratulations on completing the Exalted Apotheosis weapon!")
            break
        if not obtained and target_entry is not None:
            for name, qty, _temp in _requirements(target_entry):
                if not await cmd.has_item(name, qty):
                    missing[name] = qty
            break
        if not obtained:
            cmd.bot.log("Exalted Apotheosis item not found in shop.")
            break
    if missing:
        lines = "\n".join(f"\t{name}: x {qty}" for name, qty in missing.items())
        cmd.bot.log("Missing materials:\n" + lines)
    await wait_for_item(cmd, TARGET)


async def main(cmd: Command) -> None:
    await pre_reqs(cmd)
