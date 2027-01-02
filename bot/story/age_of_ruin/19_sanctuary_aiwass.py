from bot.script_log import ScriptLog
from bot.story.age_of_ruin.core_aor import sanctuary_aiwass as run_segment
from core.command import Command

TAG = "Age of Ruin: Sanctuary Aiwass"


async def main(cmd: Command):
    log = ScriptLog(cmd, TAG)
    log.info("Running Sanctuary Aiwass...")
    await run_segment(cmd)
    log.success("Sanctuary Aiwass done.")


if __name__ == "__main__":
    from bot.standalone import run_standalone

    run_standalone(main)
