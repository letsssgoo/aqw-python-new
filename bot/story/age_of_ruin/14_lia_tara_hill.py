from bot.script_log import ScriptLog
from bot.story.age_of_ruin.core_aor import lia_tara_hill as run_segment
from core.command import Command

TAG = "Age of Ruin: Lia Tara Hill"


async def main(cmd: Command):
    log = ScriptLog(cmd, TAG)
    log.info("Running Lia Tara Hill...")
    await run_segment(cmd)
    log.success("Lia Tara Hill done.")


if __name__ == "__main__":
    from bot.standalone import run_standalone

    run_standalone(main)
