from bot.script_log import ScriptLog
from bot.story.age_of_ruin.core_aor import magnum_opus as run_segment
from core.command import Command

TAG = "Age of Ruin: Magnum Opus"


async def main(cmd: Command):
    log = ScriptLog(cmd, TAG)
    log.info("Running Magnum Opus...")
    await run_segment(cmd)
    log.success("Magnum Opus done.")


if __name__ == "__main__":
    from bot.standalone import run_standalone

    run_standalone(main)
