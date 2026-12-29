from typing import Any, Dict, Optional

from bot.core_advanced import enhance_equipped
from core.command import Command


async def do_enhance_equipped_select(cmd: Command, type_: str = "Lucky",
                                     c_special: str = "None",
                                     h_special: str = "None",
                                     w_special: str = "None") -> None:
    await enhance_equipped(cmd, type_, c_special, h_special, w_special)


async def main(cmd: Command, options: Optional[Dict[str, Any]] = None) -> None:
    options = options or {}
    type_ = str(options.get("type", "Lucky"))
    c_special = str(options.get("cSpecial", options.get("c_special", "None")))
    h_special = str(options.get("hSpecial", options.get("h_special", "None")))
    w_special = str(options.get("wSpecial", options.get("w_special", "None")))
    await do_enhance_equipped_select(cmd, type_, c_special, h_special, w_special)


if __name__ == "__main__":
    from bot.standalone import run_standalone

    run_standalone(main)
