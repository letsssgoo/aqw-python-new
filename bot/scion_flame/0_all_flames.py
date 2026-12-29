from core.bot import Bot
from core.command import Command
from core.task import FarmTask, do_farm_tasks
from colorama import Fore
import asyncio


async def main(cmd: Command):
    is_member = bool(cmd.get_player().is_member)
    target_qty = 100
    targets = [
        {
            "name": "Black Flame of Maleno",
            "quest_id": 10369,
            "quest_id_member": 10370,
            "tasks": [
                FarmTask(item_name="Lapis Infernalis", qty=9, map_name="mountmaleno", cell="r9", pad="Right", monster_name="Draconian Bandit", is_solo=False, room_number=9099),
                FarmTask(item_name="Plumbago", qty=3, map_name="mountmaleno", cell="r6", pad="Right", monster_name="Maleno Elemental", is_solo=True, room_number=9099),
                FarmTask(item_name="Powder of Algaroth", qty=1, map_name="mountmaleno", cell="r10", pad="Bottom", monster_name="Idalion", is_solo=True, room_number=9099),
            ],
        },
        {
            "name": "White Flame of Albedo",
            "quest_id": 10423,
            "quest_id_member": 10424,
            "tasks": [
                FarmTask(item_name="Corrosive Sublimate", qty=9, map_name="forgealbedo", cell="r3", pad="Left", monster_name="Defensive Turret", is_solo=False, room_number=9099),
                FarmTask(item_name="Calx", qty=6, map_name="forgealbedo", cell="r7", pad="Left", monster_name="Defense Droid", is_solo=False, room_number=9099),
                FarmTask(item_name="Albedo Flicker", qty=1, map_name="forgealbedo", cell="r10", pad="Bottom", monster_name="Flame of Albedo", is_solo=True, room_number=9099),
            ],
        },
        {
            "name": "Red Flame of Rubedo",
            "quest_id": 10688,
            "quest_id_member": 10689,
            "tasks": [
                FarmTask(item_name="Rubedo Flicker", qty=1, map_name="warwickforest", cell="r10", pad="Bottom", monster_name="Flame of Rubedo", is_solo=True, room_number=9099),
                FarmTask(item_name="Kolr's Needle", qty=1, map_name="warwickforest", cell="r9", pad="Right", monster_name="Idea of a Champion", is_solo=True, room_number=9099),
                FarmTask(item_name="Alkahest", qty=100, map_name="warwickforest", cell="r4", pad="Right", monster_name="Rubedo Match", is_solo=True, room_number=9099),
            ],
        },
        {
            "name": "Yellow Flame of Citrinitas",
            "quest_id": 10619,
            "quest_id_member": 10620,
            "tasks": [
                FarmTask(item_name="Citrinitas Flicker", qty=1, map_name="fortluma", cell="r11", pad="Right", monster_name="Flame of Citrinitas", is_solo=True, room_number=9099),
                FarmTask(item_name="Draconic Contrasoul", qty=1, map_name="fortluma", cell="r9", pad="Left", monster_name="Luma Dragon Twins", is_solo=True, room_number=9099),
                FarmTask(item_name="King's Yellow", qty=1, map_name="fortluma", cell="r5", pad="Left", monster_name="id.10", is_solo=True, room_number=9099),
            ],
        },
    ]
    cmd.add_drop([target["name"] for target in targets])
    for target in targets:
        item_name = target["name"]
        quest_id = target["quest_id_member"] if is_member else target["quest_id"]
        cmd.bot.log(Fore.CYAN + f"Starting farm for {item_name} (Quest: {quest_id})..." + Fore.RESET)
        await cmd.register_quest(quest_id)
        qty = cmd.get_quant_item(item_name)
        while cmd.is_still_connected() and qty < target_qty:
            cmd.farming_logger(item_name, target_qty)
            await do_farm_tasks(cmd, target["tasks"])
            await asyncio.sleep(1)
            qty = cmd.get_quant_item(item_name)
        cmd.cancel_registered_quests()
        if qty >= target_qty:
            cmd.bot.log(Fore.GREEN + f"Target reached: {target_qty}x {item_name}" + Fore.RESET)
        else:
            cmd.bot.log(Fore.YELLOW + f"Stopped early at {qty}/{target_qty}x {item_name} (no longer connected)" + Fore.RESET)
    cmd.bot.log(Fore.GREEN + "All farming tasks completed!" + Fore.RESET)


if __name__ == "__main__":
    item_to_farm = [
        "Black Flame of Maleno",
        "White Flame of Albedo",
        "Red Flame of Rubedo",
        "Yellow Flame of Citrinitas",
    ]
    bot = Bot(itemsDropWhiteList=item_to_farm, cmdDelay=600, showDebug=False, autoRelogin=True, isScriptable=True)
    login = input("Login (username,pass): ").split(",")
    bot.set_login_info(login[0], login[1], "Gravelyn")
    asyncio.run(bot.start_bot(main))
