






from core.command import Command
from bot.other.farm_joe_kits.core_farmer_joe import do_all


async def main(cmd: Command):
    await do_all(cmd)
