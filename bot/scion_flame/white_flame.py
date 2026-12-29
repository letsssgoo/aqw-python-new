from core.bot import Bot
from core.command import Command
from core.task import FarmTask, do_farm_tasks
from colorama import Fore


async def main(cmd: Command):
    item_name = "White Flame of Albedo"
    quest_id = 10424 if cmd.get_player().is_member else 10423
    room_number = 9099
    map_name = "forgealbedo"
    tasks = [
        FarmTask(item_name="Corrosive Sublimate", qty=9, map_name=map_name, room_number=room_number, cell="r3", pad="Left", monster_name="Defensive Turret", is_solo=False),
        FarmTask(item_name="Calx", qty=6, map_name=map_name, room_number=room_number, cell="r7", pad="Left", monster_name="Defense Droid", is_solo=False),
        FarmTask(item_name="Albedo Flicker", qty=1, map_name=map_name, room_number=room_number, cell="r10", pad="Bottom", monster_name="Flame of Albedo", is_solo=True),
    ]
    await cmd.register_quest(quest_id)
    while cmd.is_still_connected() and cmd.get_quant_item(item_name) < 1000:
        await do_farm_tasks(cmd, tasks)
        cmd.bot.log(Fore.GREEN + f"Complete count : {cmd.get_quant_item(item_name)}" + Fore.RESET)
    cmd.cancel_registered_quests()


if __name__ == "__main__":
    import asyncio
    bot = Bot(itemsDropWhiteList=["White Flame of Albedo"], cmdDelay=600, showDebug=False, autoRelogin=True, isScriptable=True)
    Command(bot)
    login = input("Login (username,pass): ").split(",")
    bot.set_login_info(login[0], login[1], "Gravelyn")
    asyncio.run(bot.start_bot(main))
