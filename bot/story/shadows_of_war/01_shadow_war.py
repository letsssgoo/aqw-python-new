from bot.script_log import ScriptLog
from bot.story.shadows_of_war.core_sow import shadow_war as run_segment
from core.command import Command

TAG = "Shadows of War: ShadowWar"


async def main(cmd: Command):
    log = ScriptLog(cmd, TAG)
    log.info("Running ShadowWar...")
    await run_segment(cmd)
    log.success("ShadowWar done.")


if __name__ == "__main__":
    from bot.standalone import run_standalone

    run_standalone(main)
