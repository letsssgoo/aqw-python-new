from bot.script_log import ScriptLog
from bot.story.age_of_ruin.core_aor import mount_maleno as run_segment
from core.command import Command

TAG = "Age of Ruin: Mount Maleno"


async def main(cmd: Command):
    log = ScriptLog(cmd, TAG)
    log.info("Running Mount Maleno...")
    await run_segment(cmd)
    log.success("Mount Maleno done.")


if __name__ == "__main__":
    from bot.standalone import run_standalone

    run_standalone(main)
