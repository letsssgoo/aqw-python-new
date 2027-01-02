import importlib

from bot.script_log import ScriptLog
from core.command import Command

TAG = "Age of Ruin"

CHAPTERS = (
    "bot.story.age_of_ruin.01_termina_temple",
    "bot.story.age_of_ruin.02_ashray_village",
    "bot.story.age_of_ruin.03_sunlight_zone",
    "bot.story.age_of_ruin.04_twilight_zone",
    "bot.story.age_of_ruin.05_yulgar_aria",
    "bot.story.age_of_ruin.06_midnight_zone",
    "bot.story.age_of_ruin.07_abyssal_zone",
    "bot.story.age_of_ruin.08_deep_water",
    "bot.story.age_of_ruin.09_sea_voice",
    "bot.story.age_of_ruin.10_balemorale",
    "bot.story.age_of_ruin.11_castleeblana",
    "bot.story.age_of_ruin.12_loughshine",
    "bot.story.age_of_ruin.13_naoise_grave",
    "bot.story.age_of_ruin.14_lia_tara_hill",
    "bot.story.age_of_ruin.15_castle_gaheris",
    "bot.story.age_of_ruin.16_cold_thunder",
    "bot.story.age_of_ruin.17_thelima_city",
    "bot.story.age_of_ruin.18_mount_maleno",
    "bot.story.age_of_ruin.19_sanctuary_aiwass",
    "bot.story.age_of_ruin.20_forge_albedo",
    "bot.story.age_of_ruin.21_fort_luma",
    "bot.story.age_of_ruin.22_warwick_forest",
    "bot.story.age_of_ruin.23_magnum_opus",
    "bot.story.age_of_ruin.24_rubedo_peak",
    "bot.story.age_of_ruin.25_forge_citrinitas",
)


async def main(cmd: Command):
    log = ScriptLog(cmd, TAG)
    for module_path in CHAPTERS:
        name = module_path.rsplit(".", 1)[-1]
        log.info(f"--- {name} ---")
        module = importlib.import_module(module_path)
        try:
            await module.main(cmd)
        except Exception as error:
            log.error(f"{name} stopped: {type(error).__name__}: {error}")
            return
    log.success(f"{len(CHAPTERS)} chapters done.")


if __name__ == "__main__":
    from bot.standalone import run_standalone

    run_standalone(main)
