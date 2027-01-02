from bot.script_log import ScriptLog
from bot.story.age_of_ruin.core_aor import warwick_forest as run_segment
from core.command import Command

TAG = "Age of Ruin: Warwick Forest"


async def main(cmd: Command):
    log = ScriptLog(cmd, TAG)
    log.info("Running Warwick Forest...")
    await run_segment(cmd)
    log.success("Warwick Forest done.")


if __name__ == "__main__":
    from bot.standalone import run_standalone

    run_standalone(main)
