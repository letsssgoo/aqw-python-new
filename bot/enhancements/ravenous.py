








































from __future__ import annotations

from typing import Optional

from bot.core_farms import farm_experience
from bot.nation.various.prime_fiend_shard import storyline as pfs_storyline
from core.command import Command


RAVENOUS_QUEST = 9560

GLUTTONOUS_MAW_SHOP = 2411
GLUTTONOUS_MAW = "Gluttonous Maw"
ROENTGENIUM = "Roentgenium of Nulgath"
ROENTGENIUM_REQUIRED = 10


async def unlock(cmd: Command) -> bool:

    if await cmd.has_item(GLUTTONOUS_MAW):
        return await _complete(cmd)

    from bot.core_bots import buy_item as core_buy

    cmd.bot.log("[forge] unlocking enhancement: Ravenous")



    await farm_experience(cmd)
    if not await pfs_storyline(cmd):
        return False



    await core_buy(cmd, GLUTTONOUS_MAW_SHOP, GLUTTONOUS_MAW, 1)

    if await cmd.has_item(GLUTTONOUS_MAW):
        return await _complete(cmd)

    held = await _quantity(cmd, ROENTGENIUM)
    cmd.bot.log(
        f"[forge] cannot complete Ravenous: it needs {GLUTTONOUS_MAW}, which "
        f"needs {ROENTGENIUM_REQUIRED} {ROENTGENIUM} (daily); the account "
        f"holds {held}. Try again tomorrow.")
    return False


async def _complete(cmd: Command) -> bool:

    if not await cmd.ensure_accept_quest(RAVENOUS_QUEST):
        cmd.bot.log(f"[forge] quest {RAVENOUS_QUEST} could not be accepted "
                    f"(already completed, or its requirements are unmet).")
        return False
    if not await cmd.ensure_turn_in_quest(RAVENOUS_QUEST):
        cmd.bot.log(f"[forge] quest {RAVENOUS_QUEST} could not be turned in.")
        return False
    cmd.bot.log("[forge] enhancement unlocked: Ravenous")
    return True


async def _quantity(cmd: Command, name: str) -> int:
    item = cmd.bot.player.get_item_inventory(name)
    return int(getattr(item, "qty", 0) or 0) if item else 0


async def main(cmd: Command, options: Optional[dict] = None) -> None:

    okay = await unlock(cmd)
    if not okay:
        cmd.bot.log("[forge] Ravenous is not unlocked yet.")
