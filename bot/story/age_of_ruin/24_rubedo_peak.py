from bot.script_log import ScriptLog
from bot.story.age_of_ruin.core_aor import rubedo_peak as run_segment
from core.command import Command

TAG = "Age of Ruin: Rubedo Peak"


async def main(cmd: Command):
    log = ScriptLog(cmd, TAG)
    log.info("Running Rubedo Peak...")
    await run_segment(cmd)
    log.success("Rubedo Peak done.")


if __name__ == "__main__":
    from bot.standalone import run_standalone

    run_standalone(main)
