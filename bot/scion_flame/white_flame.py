from core.bot import Bot
from core.command import Command
from core.task import FarmTask
from colorama import Fore
from bot.scion_flame._common import ensure_story, farm_quest_once

async def main(cmd: Command):
    await ensure_story(cmd)
    map_name = "forgealbedo"
    room_number = 9099
    item_name = "White Flame of Albedo"
    quest_id = 10424 if cmd.bot.player.is_member else 10423
    item_to_farm: list[FarmTask] = [
        FarmTask(
            item_name="Corrosive Sublimate",
            qty=9,
            map_name=map_name,
            room_number=room_number,
            cell="r3",
            pad="Left"
        ),
        FarmTask(
            item_name="Calx",
            qty=6,
            map_name=map_name,
            room_number=room_number,
            cell="r7",
            pad="Left"
        ),
        FarmTask(
            item_name="Albedo Flicker",
            qty=1,
            map_name=map_name,
            room_number=room_number,
            cell="r10",
            pad="Bottom",
            is_solo=True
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
    "White Flame of Albedo"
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
