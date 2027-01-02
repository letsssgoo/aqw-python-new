from bot.script_log import ScriptLog
from bot.story.age_of_ruin.core_aor import loughshine as run_segment
from core.command import Command

TAG = "Age of Ruin: Loughshine"


async def main(cmd: Command):
    log = ScriptLog(cmd, TAG)
    log.info("Running Loughshine...")
    await run_segment(cmd)
    log.success("Loughshine done.")


if __name__ == "__main__":
    from bot.standalone import run_standalone

    run_standalone(main)
