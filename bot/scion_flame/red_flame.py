from core.bot import Bot
from core.command import Command
from core.task import FarmTask, do_farm_tasks
from colorama import Fore


async def main(cmd: Command):
    item_name = "Red Flame of Rubedo"
    quest_id = 10689 if cmd.get_player().is_member else 10688
    room_number = 9099
    map_name = "warwickforest"
    tasks = [
        FarmTask(item_name="Rubedo Flicker", qty=1, map_name=map_name, room_number=room_number, cell="r10", pad="Bottom", monster_name="Flame of Rubedo", is_solo=True),
        FarmTask(item_name="Kolr's Needle", qty=1, map_name=map_name, room_number=room_number, cell="r9", pad="Right", monster_name="Idea of a Champion", is_solo=True),
        FarmTask(item_name="Alkahest", qty=100, map_name=map_name, room_number=room_number, cell="r4", pad="Right", monster_name="Rubedo Match", is_solo=True),
    ]
    await cmd.register_quest(quest_id)
    while cmd.is_still_connected() and cmd.get_quant_item(item_name) < 1000:
        await do_farm_tasks(cmd, tasks)
        cmd.bot.log(Fore.GREEN + f"Complete count : {cmd.get_quant_item(item_name)}" + Fore.RESET)
    cmd.cancel_registered_quests()


if __name__ == "__main__":
    import asyncio
    bot = Bot(itemsDropWhiteList=["Red Flame of Rubedo"], cmdDelay=600, showDebug=False, autoRelogin=True, isScriptable=True)
    Command(bot)
    login = input("Login (username,pass): ").split(",")
    bot.set_login_info(login[0], login[1], "Gravelyn")
    asyncio.run(bot.start_bot(main))
