from colorama import Fore
from core.command import Command
from core.task import FarmTask, do_farm_tasks


async def ensure_story(cmd: Command) -> None:
    if getattr(cmd.bot, "_scion_story_ready", False):
        return
    from bot.story.shadows_of_war.core_sow import complete_core_sow
    from bot.story.age_of_ruin.core_aor import do_all
    await complete_core_sow(cmd)
    await do_all(cmd)
    cmd.bot._scion_story_ready = True


async def farm_quest_once(cmd: Command, quest_id: int, tasks: list[FarmTask]) -> bool:
    if not cmd.is_still_connected():
        return False
    if not await cmd.ensure_accept_quest(quest_id):
        cmd.bot.log(Fore.YELLOW + f"Could not accept quest {quest_id}" + Fore.RESET)
        return False
    await do_farm_tasks(cmd, tasks)
    if not cmd.is_still_connected():
        return False
    if not await cmd.ensure_turn_in_quest(quest_id):
        cmd.bot.log(Fore.YELLOW + f"Could not turn in quest {quest_id}" + Fore.RESET)
        return False
    return True
