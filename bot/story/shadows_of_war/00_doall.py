import importlib

from bot.script_log import ScriptLog
from core.command import Command

TAG = "Shadows of War"

CHAPTERS = (
    "bot.story.shadows_of_war.01_shadow_war",
    "bot.story.shadows_of_war.02_shadowlord_keep",
    "bot.story.shadows_of_war.03_timestream",
    "bot.story.shadows_of_war.04_granite_cove",
    "bot.story.shadows_of_war.05_blacksea_keep",
    "bot.story.shadows_of_war.06_junkhoard",
    "bot.story.shadows_of_war.07_junkheap",
    "bot.story.shadows_of_war.08_shadowgrove",
    "bot.story.shadows_of_war.09_aozora_hills",
    "bot.story.shadows_of_war.10_ghost_nexus",
    "bot.story.shadows_of_war.11_shadowsong",
    "bot.story.shadows_of_war.12_dark_ally",
    "bot.story.shadows_of_war.13_dark_alliance",
    "bot.story.shadows_of_war.14_inner_shadows",
    "bot.story.shadows_of_war.15_tyndarius",
    "bot.story.shadows_of_war.16_ruined_crown",
    "bot.story.shadows_of_war.17_timekeep",
    "bot.story.shadows_of_war.18_timestream_war",
    "bot.story.shadows_of_war.19_dead_lines",
    "bot.story.shadows_of_war.20_shadow_flame",
    "bot.story.shadows_of_war.21_mana_cradle",
)


async def main(cmd: Command):
    log = ScriptLog(cmd, TAG)
    for module_path in CHAPTERS:
        name = module_path.rsplit(".", 1)[-1]
        log.info(f"--- {name} ---")
        module = importlib.import_module(module_path)
        try:
            await module.main(cmd)
        except Exception as error:
            log.error(f"{name} stopped: {type(error).__name__}: {error}")
            return
    log.success(f"{len(CHAPTERS)} chapters done.")


if __name__ == "__main__":
    from bot.standalone import run_standalone

    run_standalone(main)
