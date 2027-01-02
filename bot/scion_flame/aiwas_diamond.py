from core.bot import Bot
from core.command import Command
from core.task import FarmTask
from colorama import Fore
from bot.scion_flame._common import ensure_story, farm_quest_once

async def main(cmd: Command):
    await ensure_story(cmd)
    map_name = "sanctuaryaiwass"
    room_number = 9099
    item_name = "Aiwass Diamond"
    quest_id = 10387 if cmd.bot.player.is_member else 10385
    item_to_farm: list[FarmTask] = [
        FarmTask(
            item_name="Sal Alembroth",
            qty=1,
            map_name=map_name,
            room_number=room_number,
            cell="r9",
            pad="Top",
            monster_name="Mercury Prima"
        ),
        FarmTask(
            item_name="Milk of Sulfur",
            qty=1,
            map_name=map_name,
            room_number=room_number,
            cell="r9",
            pad="Top",
            monster_name="Sulfur Prima"
        ),
        FarmTask(
            item_name="Aeon Dream",
            qty=1,
            map_name=map_name,
            room_number=room_number,
            cell="r11",
            pad="Left"
        ),
    ]
    complete_count = 0
    cmd.add_drop(item_name)

    while cmd.is_still_connected() and complete_count < 1000:
        if not await farm_quest_once(cmd, quest_id, item_to_farm):
            break
        complete_count = complete_count + 1
        cmd.bot.log(Fore.GREEN + f"Complete count : {complete_count}" + Fore.RESET)


item_to_farm: list[str] = [
    "Aiwass Diamond"
]

if __name__ == "__main__":
    import asyncio
    bot = Bot(itemsDropWhiteList=item_to_farm,
              cmdDelay=600,
              showDebug=False,
              autoRelogin=True,
              isScriptable=True)
    run = Command(bot)

    login = input("Login (username,pass): ").split(",")
    bot.set_login_info(login[0], login[1], "Gravelyn")

    asyncio.run(bot.start_bot(main))
