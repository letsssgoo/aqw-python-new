from core.bot import Bot
from core.command import Command
from core.task import FarmTask, do_farm_tasks
from colorama import Fore


async def main(cmd: Command):
    item_name = "Aiwass Diamond"
    quest_id = 10387 if cmd.get_player().is_member else 10385
    room_number = 9099
    map_name = "sanctuaryaiwass"
    tasks = [
        FarmTask(item_name="Sal Alembroth", qty=1, map_name=map_name, room_number=room_number, cell="r9", pad="Top", monster_name="Mercury Prima", is_solo=False),
        FarmTask(item_name="Milk of Sulfur", qty=1, map_name=map_name, room_number=room_number, cell="r9", pad="Top", monster_name="Sulfur Prima", is_solo=False),
        FarmTask(item_name="Aeon Dream", qty=1, map_name=map_name, room_number=room_number, cell="r11", pad="Left", monster_name="Anima Animus Aiwass", is_solo=False),
    ]
    await cmd.register_quest(quest_id)
    while cmd.is_still_connected() and cmd.get_quant_item(item_name) < 1000:
        await do_farm_tasks(cmd, tasks)
        cmd.bot.log(Fore.GREEN + f"Complete count : {cmd.get_quant_item(item_name)}" + Fore.RESET)
    cmd.cancel_registered_quests()


if __name__ == "__main__":
    import asyncio
    bot = Bot(itemsDropWhiteList=["Aiwass Diamond"], cmdDelay=600, showDebug=False, autoRelogin=True, isScriptable=True)
    Command(bot)
    login = input("Login (username,pass): ").split(",")
    bot.set_login_info(login[0], login[1], "Gravelyn")
    asyncio.run(bot.start_bot(main))
