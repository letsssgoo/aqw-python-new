from bot.core_advanced import smart_enhance
from core.command import Command


async def do_smart_enhance(cmd: Command) -> None:
    equipped = cmd.get_equipped_class()
    class_name = equipped.s_name if equipped else ""
    await smart_enhance(cmd, class_name, True)


async def main(cmd: Command) -> None:
    await do_smart_enhance(cmd)


if __name__ == "__main__":
    from bot.standalone import run_standalone

    run_standalone(main)
