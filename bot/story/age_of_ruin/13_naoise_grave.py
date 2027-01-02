from bot.script_log import ScriptLog
from bot.story.age_of_ruin.core_aor import naoise_grave as run_segment
from core.command import Command

TAG = "Age of Ruin: Naoise Grave"


async def main(cmd: Command):
    log = ScriptLog(cmd, TAG)
    log.info("Running Naoise Grave...")
    await run_segment(cmd)
    log.success("Naoise Grave done.")


if __name__ == "__main__":
    from bot.standalone import run_standalone

    run_standalone(main)
