from bot.script_log import ScriptLog
from bot.story.age_of_ruin.core_aor import thelima_city as run_segment
from core.command import Command

TAG = "Age of Ruin: Thelima City"


async def main(cmd: Command):
    log = ScriptLog(cmd, TAG)
    log.info("Running Thelima City...")
    await run_segment(cmd)
    log.success("Thelima City done.")


if __name__ == "__main__":
    from bot.standalone import run_standalone

    run_standalone(main)
