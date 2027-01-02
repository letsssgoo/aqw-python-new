from bot.script_log import ScriptLog
from bot.story.age_of_ruin.core_aor import castle_gaheris as run_segment
from core.command import Command

TAG = "Age of Ruin: Castle Gaheris"


async def main(cmd: Command):
    log = ScriptLog(cmd, TAG)
    log.info("Running Castle Gaheris...")
    await run_segment(cmd)
    log.success("Castle Gaheris done.")


if __name__ == "__main__":
    from bot.standalone import run_standalone

    run_standalone(main)
