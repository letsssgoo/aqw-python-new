from bot.script_log import ScriptLog
from bot.story.shadows_of_war.core_sow import junkhoard as run_segment
from core.command import Command

TAG = "Shadows of War: Junkhoard"


async def main(cmd: Command):
    log = ScriptLog(cmd, TAG)
    log.info("Running Junkhoard...")
    await run_segment(cmd)
    log.success("Junkhoard done.")


if __name__ == "__main__":
    from bot.standalone import run_standalone

    run_standalone(main)
