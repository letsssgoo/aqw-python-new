from bot.core_farms import dreadfire_rep
from bot.script_log import ScriptLog
from core.command import Command

RANK = 10

TAG = "Dreadfire REP"


async def main(cmd: Command):
    log = ScriptLog(cmd, TAG)
    log.info(f"Farming Dreadfire reputation to rank {RANK}...")
    await dreadfire_rep(cmd, RANK)
    log.success(f"Dreadfire reputation done (rank {RANK}).")


if __name__ == "__main__":
    from bot.standalone import run_standalone

    run_standalone(main)
