from bot.script_log import ScriptLog
from bot.story.age_of_ruin.core_aor import fort_luma as run_segment
from core.command import Command

TAG = "Age of Ruin: Fort Luma"


async def main(cmd: Command):
    log = ScriptLog(cmd, TAG)
    log.info("Running Fort Luma...")
    await run_segment(cmd)
    log.success("Fort Luma done.")


if __name__ == "__main__":
    from bot.standalone import run_standalone

    run_standalone(main)
