from bot.core_advanced import enhance_item
from core.command import Command

EXCLUDED_GROUPS = ("None", "am", "mi", "co", "pe")
ENHANCEABLE_GROUPS = ("Weapon", "he", "ba", "ar")


async def enhance_inventory(cmd: Command, type_: str = "Lucky") -> None:
    player = cmd.get_player()
    level = int(player.LEVEL or 0)
    inventory_items = []
    for item in cmd.bot.player.INVENTORY:
        if int(item.enh_level or 0) >= level:
            continue
        group = item.s_es or item.s_type
        if group in EXCLUDED_GROUPS:
            continue
        if group not in ENHANCEABLE_GROUPS:
            continue
        inventory_items.append(item.s_name)
    if not inventory_items:
        cmd.bot.log("[Enhancement] The bot couldn't find any items in your inventory that need enhancing.")
        return
    await enhance_item(cmd, inventory_items, type_)


async def main(cmd: Command) -> None:
    await enhance_inventory(cmd)


if __name__ == "__main__":
    from bot.standalone import run_standalone

    run_standalone(main)
