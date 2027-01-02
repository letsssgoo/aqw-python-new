from bot.script_log import ScriptLog
from bot.story.age_of_ruin.core_aor import forge_albedo as run_segment
from core.command import Command

TAG = "Age of Ruin: Forge Albedo"


async def main(cmd: Command):
    log = ScriptLog(cmd, TAG)
    log.info("Running Forge Albedo...")
    await run_segment(cmd)
    log.success("Forge Albedo done.")


if __name__ == "__main__":
    from bot.standalone import run_standalone

    run_standalone(main)
