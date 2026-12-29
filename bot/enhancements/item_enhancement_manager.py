from typing import Any, Dict, Optional

from bot.core_advanced import (
    CAPE_SPECIALS,
    ENHANCEMENT_TYPES,
    HELM_SPECIALS,
    WEAPON_SPECIALS,
    enhance_equipped,
    enhance_item,
    enhancement_unlocked,
)
from core.command import Command

WEAPON_ENHANCEMENTS = (
    "None", "Forge", "Lacerate", "Smite", "Valiance", "Arcanas_Concerto",
    "Acheron", "Elysium", "Praxis", "Dauntless", "Ravenous", "Spiral_Carve",
    "Awe_Blast", "Health_Vamp", "Mana_Vamp", "Powerword_Die", "Fighter",
    "Thief", "Hybrid", "Wizard", "Healer", "SpellBreaker", "Lucky",
)
HELM_ENHANCEMENTS = (
    "None", "Forge", "Vim", "Examen", "Anima", "Pneuma", "Hearty", "Fighter",
    "Thief", "Hybrid", "Wizard", "Healer", "SpellBreaker", "Lucky",
)
CAPE_ENHANCEMENTS = (
    "None", "Forge", "Absolution", "Avarice", "Vainglory", "Penitence",
    "Lament", "Fighter", "Thief", "Hybrid", "Wizard", "Healer",
    "SpellBreaker", "Lucky",
)


def _option(options: Optional[Dict[str, Any]], category: str, key: str,
            default: Any = "") -> Any:
    if not options:
        return default
    section = options.get(category)
    if isinstance(section, dict) and key in section:
        return section[key]
    return options.get(key, default)


def _find_item(cmd: Command, name: str):
    lowered = name.strip().lower()
    for item in cmd.bot.player.INVENTORY:
        if item.s_name.strip().lower() == lowered:
            return item
    for item in cmd.bot.player.BANK:
        if item.s_name.strip().lower() == lowered:
            return item
    return None


def _item_by_id(cmd: Command, item_id: int):
    for item in cmd.bot.player.INVENTORY:
        if str(item.item_id) == str(item_id):
            return item
    return None


def _type_from_pattern(pattern: int) -> str:
    for name, value in ENHANCEMENT_TYPES.items():
        if value == pattern:
            return name
    return "Lucky"


async def _verify(cmd: Command, item_id: int, type_: str, cape: str,
                  helm: str, weapon: str) -> bool:
    for _ in range(20):
        updated = _item_by_id(cmd, item_id)
        if updated is not None and updated.enh_level > 0:
            if weapon != "None":
                return updated.item_proc_id == WEAPON_SPECIALS.get(weapon, 0)
            if helm != "None":
                return updated.enh_pattern_id == HELM_SPECIALS.get(helm, 0)
            if cape != "None":
                return updated.enh_pattern_id == CAPE_SPECIALS.get(cape, 0)
            return updated.enh_pattern_id == ENHANCEMENT_TYPES.get(type_, 0)
        await cmd.sleep(500)
    return False


async def run(cmd: Command, options: Optional[Dict[str, Any]] = None) -> None:
    for category in ("Weapon", "Helm", "Cape"):
        for index in range(1, 6):
            if not cmd.is_still_connected():
                return
            item_name = str(_option(options, category, f"{category}Item{index}")).strip()
            if not item_name:
                continue
            selection = str(_option(options, category,
                                    f"{category}Enhancement{index}", "None")).strip()
            if selection == "None":
                continue

            item = _find_item(cmd, item_name)
            if item is None:
                cmd.bot.log(f"[ItemEnhancementManager] {category} item {index} - {item_name} was not found in inventory or bank. Check the configured name.")
                continue
            category_ok = (
                (category == "Weapon" and item.s_es == "Weapon")
                or (category == "Helm" and item.s_es == "he")
                or (category == "Cape" and item.s_es == "ba")
            )
            if not category_ok:
                cmd.bot.log(f"[ItemEnhancementManager] {category} item {index} - {item.s_name} [ID {item.item_id}] is in the wrong equipment section. Skipping.")
                continue

            regular = selection in ENHANCEMENT_TYPES
            type_ = selection if regular else "Lucky"
            weapon = helm = cape = "None"
            if not regular:
                if category == "Weapon":
                    if selection not in WEAPON_ENHANCEMENTS:
                        continue
                    if selection == "Forge":
                        cmd.bot.log(f"[ItemEnhancementManager] Weapon item {index} - {item.s_name} [ID {item.item_id}]: Forge is not supported by the current Core enhancement route. Skipping.")
                        continue
                    special = WEAPON_SPECIALS.get(selection, 0)
                    if 2 <= special <= 6 and not await enhancement_unlocked(cmd, "Awe"):
                        cmd.bot.log(f"[ItemEnhancementManager] Weapon item {index} - {item.s_name} [ID {item.item_id}] requires unlocked Awe enhancements. Skipping.")
                        continue
                    weapon = selection
                    type_ = _type_from_pattern(item.enh_pattern_id)
                elif category == "Helm":
                    if selection not in HELM_ENHANCEMENTS:
                        continue
                    helm = selection
                else:
                    if selection not in CAPE_ENHANCEMENTS:
                        continue
                    cape = selection

            if item in cmd.bot.player.BANK:
                await cmd.bank_to_inv(item.s_name)
                item = _find_item(cmd, item_name)
                if item is None or item not in cmd.bot.player.INVENTORY:
                    item = next((candidate for candidate in cmd.bot.player.INVENTORY
                                 if candidate.s_name.strip().lower() == item_name.lower()), None)
            if item is None:
                cmd.bot.log(f"[ItemEnhancementManager] {category} item {index} - {item_name} could not be moved into inventory. Skipping.")
                continue

            item_id = int(item.item_id)
            cmd.bot.log(f"[ItemEnhancementManager] Applying {selection.replace('_', ' ')} to {category} item {index} - {item.s_name} [ID {item_id}].")
            await enhance_item(cmd, item.s_name, type_, cape, helm, weapon,
                               logging=True, bypass_disable_auto_enhance=True)
            if await _verify(cmd, item_id, type_, cape, helm, weapon):
                cmd.bot.log(f"[ItemEnhancementManager] Verified {category} item {index} - {item.s_name} [ID {item_id}]. The item remains in inventory.")
            else:
                cmd.bot.log(f"[ItemEnhancementManager] Could not verify the selected enhancement for {category} item {index} - {item.s_name} [ID {item_id}]. Check the Core enhancement logs.")
    cmd.bot.log("[ItemEnhancementManager] Item enhancement pass finished.")


async def main(cmd: Command, options: Optional[Dict[str, Any]] = None) -> None:
    await run(cmd, options)


if __name__ == "__main__":
    from bot.standalone import run_standalone

    run_standalone(main)
