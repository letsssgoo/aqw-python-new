from bot.darkon_mats.core_darkon_mats import teeth
from core.command import Command


async def main(cmd: Command):
    await teeth(cmd, 300)
