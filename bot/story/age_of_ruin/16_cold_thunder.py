from bot.script_log import ScriptLog
from bot.story.age_of_ruin.core_aor import cold_thunder as run_segment
from core.command import Command

TAG = "Age of Ruin: Cold Thunder"


async def main(cmd: Command):
    log = ScriptLog(cmd, TAG)
    log.info("Running Cold Thunder...")
    await run_segment(cmd)
    log.success("Cold Thunder done.")


if __name__ == "__main__":
    from bot.standalone import run_standalone

    run_standalone(main)
