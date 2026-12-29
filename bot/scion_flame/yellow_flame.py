from core.bot import Bot
from core.command import Command
from core.task import FarmTask, do_farm_tasks
from colorama import Fore


async def main(cmd: Command):
    item_name = "Yellow Flame of Citrinitas"
    quest_id = 10620 if cmd.get_player().is_member else 10619
    room_number = 9099
    map_name = "fortluma"
    tasks = [
        FarmTask(item_name="Citrinitas Flicker", qty=1, map_name=map_name, room_number=room_number, cell="r11", pad="Right", monster_name="Flame of Citrinitas", is_solo=True),
        FarmTask(item_name="Draconic Contrasoul", qty=1, map_name=map_name, room_number=room_number, cell="r9", pad="Left", monster_name="Luma Dragon Twins", is_solo=True),
        FarmTask(item_name="King's Yellow", qty=1, map_name=map_name, room_number=room_number, cell="r5", pad="Left", monster_name="id.10", is_solo=True),
    ]
    await cmd.register_quest(quest_id)
    while cmd.is_still_connected() and cmd.get_quant_item(item_name) < 1000:
        await do_farm_tasks(cmd, tasks)
        cmd.bot.log(Fore.GREEN + f"Complete count : {cmd.get_quant_item(item_name)}" + Fore.RESET)
    cmd.cancel_registered_quests()


if __name__ == "__main__":
    import asyncio
    bot = Bot(itemsDropWhiteList=["Yellow Flame of Citrinitas"], cmdDelay=600, showDebug=False, autoRelogin=True, isScriptable=True)
    Command(bot)
    login = input("Login (username,pass): ").split(",")
    bot.set_login_info(login[0], login[1], "Gravelyn")
    asyncio.run(bot.start_bot(main))
