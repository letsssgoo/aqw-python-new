from bot.script_log import ScriptLog
from bot.story.shadows_of_war.core_sow import junkheap as run_segment
from core.command import Command

TAG = "Shadows of War: Junkheap"


async def main(cmd: Command):
    log = ScriptLog(cmd, TAG)
    log.info("Running Junkheap...")
    await run_segment(cmd)
    log.success("Junkheap done.")


if __name__ == "__main__":
    from bot.standalone import run_standalone

    run_standalone(main)
