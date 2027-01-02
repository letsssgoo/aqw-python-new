"""``CoreSoW`` -- Shadows of War, starting with RuinedCrown.

Port of ``Story/ShadowsOfWar/CoreSoW.cs``.  ``AOR.TerminaTemple`` needs
``SoW.ManaCradle``, whose chain runs RuinedCrown -> Timekeep -> TimestreamWar ->
DeadLines -> ShadowFlame -> ManaCradle; the regions are ported from the base of
that chain outwards, so this file starts at ``RuinedCrown``.

``Story.PreLoad`` has no counterpart here (the guards do its work), and
``Adv.GearStore`` is skipped, as everywhere else in this port.
"""
from typing import Sequence, Tuple, Union

from bot.core_bots import equip_class
from bot.core_story import kill_quest, map_item_quest
from core.bot import CustomError
from core.command import Command
from templates.hunt import hunt_item


async def _hand(cmd: Command, quest_id: int, map_name: str,
                map_items=(), hunts=()) -> None:
    if await cmd.is_completed_before(quest_id):
        return
    if await cmd.ensure_accept_quest(quest_id) is False:
        raise CustomError(f"quest {quest_id} could not be accepted")
    await cmd.join_map(map_name)
    for item_id, qty in map_items:
        await cmd.get_map_item(item_id, qty)
    for entry in hunts:
        if len(entry) == 3:
            item, monster, qty = entry
            cell = None
            pad = "Left"
        else:
            item, monster, qty, cell, pad = entry
        await hunt_item(cmd, item, qty, map_name, cell=cell, pad=pad,
                        monster_name=monster)
    if await cmd.ensure_turn_in_quest(quest_id) is False:
        raise CustomError(f"quest {quest_id} could not be turned in")


async def shadow_war(cmd: Command) -> None:
    if await cmd.is_completed_before(6852):
        return

    await kill_quest(cmd, 6846, "shadowwar", "Shadowflame Slasher")
    await kill_quest(cmd, 6847, "shadowwar", "Seed Spitter")
    await _hand(cmd, 6848, "shadowwar", (),
                (("Mega Shadow Medal", "Shadowflame Slasher", 3),))
    await _hand(cmd, 6849, "shadowwar", (),
                (("Shadow Samples", "Umbral Goo", 5),))
    await _hand(cmd, 6850, "shadowwar", (),
                (("Shadow Medal", "*", 5, "r2", "Left"),))
    await _hand(cmd, 6851, "shadowwar", (),
                (("Useful Clue", "Shadowflame Scout", 3),))
    await _hand(cmd, 6852, "malgor", (),
                (("Defeat Malgor", "Malgor", 1),))
    await cmd.join_map("whitemap", 100000)


async def shadowlord_keep(cmd: Command) -> None:
    if await cmd.is_completed_before(6864):
        return

    await _hand(cmd, 6856, "shadowlordkeep", ((6390, 1),),
                (("Shadow Minion Defeated", "Shadow Gunner", 10),))
    await kill_quest(cmd, 6857, "shadowlordkeep", "Shadow Gunner")
    await _hand(cmd, 6858, "shadowlordkeep", (),
                (("Torch", "Shadow Mage", 1),
                 ("Scrap of Cloth", "Shadow Mage", 8)))
    await map_item_quest(cmd, 6859, "shadowlordkeep", 6391, 1)
    await kill_quest(cmd, 6860, "shadowlordkeep", "Shadow Imp")
    await kill_quest(cmd, 6861, "shadowlordkeep", "Shadow Mage")
    await _hand(cmd, 6862, "shadowlordkeep", ((6392, 1),),
                (("Stray Energy", "Stray Energy", 8),))
    await kill_quest(cmd, 6863, "shadowlordkeep", "Portal Guard")
    await map_item_quest(cmd, 6864, "timestream", 6393, 1)


async def timestream(cmd: Command) -> None:
    if await cmd.is_completed_before(6867):
        return
    await shadowlord_keep(cmd)
    await kill_quest(cmd, 6865, "timestream", "Spacetime Energy")
    await map_item_quest(cmd, 6866, "timestream", 6394, 1)
    await kill_quest(cmd, 6867, "timestream", "ShadowKnight Gar")


async def granite_cove(cmd: Command) -> None:
    if await cmd.is_completed_before(6883):
        return
    await kill_quest(cmd, 6873, "granitecove", "Blacksea Pirate")
    await map_item_quest(cmd, 6874, "granitecove", 6433, 1)
    await map_item_quest(cmd, 6875, "granitecove", (6434, 6435, 6436), 1)
    await kill_quest(cmd, 6876, "granitecove", "Jungle Treeant")
    await kill_quest(cmd, 6877, "granitecove", "Island Monkey")
    await kill_quest(cmd, 6878, "granitecove", "Jungle Treeant")
    await kill_quest(cmd, 6879, "granitecove", "Blacksea Pirate")
    await map_item_quest(cmd, 6880, "granitecove", 6438, 10)
    await kill_quest(cmd, 6881, "granitecove", "Tattersail Pirate")
    await kill_quest(cmd, 6882, "granitecove", "Blacktooth Bill")
    await kill_quest(cmd, 6883, "granitecove", "Pirate Queen Teja")


async def blacksea_keep(cmd: Command) -> None:
    if await cmd.is_completed_before(6896):
        return
    await kill_quest(cmd, 6886, "blackseakeep", "Blacksea Scallywag")
    await _hand(cmd, 6887, "blackseakeep", ((6446, 6),),
                (("Shadow Slain", "Pure Darkness", 6),))
    await kill_quest(cmd, 6888, "blackseakeep", "Blacksea Privateer")
    await kill_quest(cmd, 6889, "blackseakeep", "Blacksea Scallywag")
    await map_item_quest(cmd, 6890, "blackseakeep", 6448, 1)
    await kill_quest(cmd, 6891, "blackseakeep", "Blacksea Privateer")
    await _hand(cmd, 6892, "blackseakeep", (),
                (("Spell Reagents", "BlackSea Pirate Mage", 8),
                 ("Compliant Mage", "BlackSea Pirate Mage", 1)))
    await map_item_quest(cmd, 6893, "blackseakeep", 6449, 7)
    await kill_quest(cmd, 6894, "blackseakeep", "Blacksea Privateer")
    await map_item_quest(cmd, 6895, "blackseakeep", 6450, 8)
    await kill_quest(cmd, 6896, "blackseakeep", "First Mate Bloodbone")


async def junkhoard(cmd: Command) -> None:
    if await cmd.is_completed_before(6960):
        return
    await kill_quest(cmd, 6949, "junkhoard", "Magpie")
    await kill_quest(cmd, 6950, "junkhoard", "Junk Golem")
    await kill_quest(cmd, 6951, "junkhoard", "Portal Manifestation")
    await kill_quest(cmd, 6952, "junkhoard", "Junk Golem")
    await kill_quest(cmd, 6953, "junkhoard", "Portal Manifestation")
    await map_item_quest(cmd, 6954, "junkhoard", 6497, 1)
    await kill_quest(cmd, 6955, "junkhoard", "Magpie")
    await kill_quest(cmd, 6956, "junkhoard", "Coal Elemental")
    await kill_quest(cmd, 6957, "junkhoard", "Magpie")
    await kill_quest(cmd, 6958, "junkhoard", "Junk Golem")
    await map_item_quest(cmd, 6959, "junkhoard", 6498, 1)
    await kill_quest(cmd, 6960, "junkhoard", "Magpie Junk Heap")


async def junkheap(cmd: Command) -> None:
    if await cmd.is_completed_before(6974):
        return
    await junkhoard(cmd)
    await map_item_quest(cmd, 6961, "junkheap", 6500, 5)
    await kill_quest(cmd, 6962, "junkheap", "Magpie")
    await _hand(cmd, 6963, "junkheap", ((6501, 1),),
                (("Tiny Energy", "Tiny Manifestation", 8),))
    await map_item_quest(cmd, 6964, "junkheap", 6502, 1)
    await _hand(cmd, 6965, "junkheap", ((6503, 1),),
                (("Niknak's Key", "Shadowflame Scout", 1),))
    await kill_quest(cmd, 6966, "junkheap", "Shadow Imp")
    await kill_quest(cmd, 6967, "junkheap", "Dark Treeant")
    await _hand(cmd, 6968, "junkheap", (),
                (("Salve Weed", "Shadow Imp", 2),
                 ("Healing Potion", "Shadow Imp", 3)))
    await map_item_quest(cmd, 6969, "junkheap", 6504, 1)
    await _hand(cmd, 6970, "junkheap", (),
                (("Questionable Fruit", "Dark Treeant", 5),
                 ("Canteen", "Shadowflame Scout", 5)))
    await kill_quest(cmd, 6971, "junkheap", "Shadow Imp")
    await kill_quest(cmd, 6972, "junkheap", "Shadowflame Bruiser")
    await kill_quest(cmd, 6973, "junkheap", "Shadowflame Yulgar")
    await map_item_quest(cmd, 6974, "junkhoard", 6505, 1)


async def shadowgrove(cmd: Command) -> None:
    if await cmd.is_completed_before(6999):
        return
    await kill_quest(cmd, 6993, "shadowgrove", "Shadow Dragonlord")
    await kill_quest(cmd, 6994, "shadowgrove", "Shadow Wyvern")
    await kill_quest(cmd, 6995, "shadowgrove", "Shadow Dragonlord")
    await kill_quest(cmd, 6996, "shadowgrove", "Shadow Wyvern")
    await kill_quest(cmd, 6997, "shadowgrove", "Mutant Shadow Dragon")
    await _hand(cmd, 6998, "shadowgrove", (),
                (("Mutant Dragon Oil", "Mutant Shadow Dragon", 3,
                  "r9", "Left"),))
    await kill_quest(cmd, 6999, "shadowgrove", "Titan Shadow Dragonlord")


async def aozora_hills(cmd: Command) -> None:
    if await cmd.is_completed_before(7062):
        return
    await _hand(cmd, 7050, "aozorahills", ((6643, 5), (6644, 5)),
                (("Fresh Truffles", "Reishi", 5),))
    await map_item_quest(cmd, 7051, "aozorahills", 6645, 1)
    await kill_quest(cmd, 7052, "aozorahills", "Aozora Kijimuna")
    await kill_quest(cmd, 7053, "aozorahills", "Osanshouo")
    await kill_quest(cmd, 7054, "aozorahills", "Kosenjobi")
    await _hand(cmd, 7055, "aozorahills", ((6646, 1),),
                (("Fuyurei Ki", "Fuyurei", 8),))
    await map_item_quest(cmd, 7056, "aozorahills", 6647, 3)
    await _hand(cmd, 7057, "aozorahills", ((6648, 1),),
                (("Kijimuna Ki", "Aozora Kijimuna", 8),))
    await map_item_quest(cmd, 7058, "aozorahills", 6649, 3)
    await _hand(cmd, 7059, "aozorahills", ((6650, 1),),
                (("Reishi Ki", "Reishi", 8),))
    await map_item_quest(cmd, 7060, "aozorahills", 6651, 3)
    await kill_quest(cmd, 7061, "aozorahills", "Kosenjobi")
    await kill_quest(cmd, 7062, "aozorahills", "Ghostly Hasu")


async def ghost_nexus(cmd: Command) -> None:
    if await cmd.is_completed_before(7118):
        return
    await aozora_hills(cmd)
    await map_item_quest(cmd, 7106, "ghostnexus", 6700, 1)
    await kill_quest(cmd, 7107, "ghostnexus", "Chaos Goat")
    await kill_quest(cmd, 7108, "ghostnexus", "Chaos Sp-eye")
    await map_item_quest(cmd, 7109, "ghostnexus", 6701, 1)
    await _hand(cmd, 7110, "ghostnexus", (),
                (("Goat Milk", "Chaos Goat", 5),
                 ("Wolf Meat", "Chaos Wolf", 5)))
    await kill_quest(cmd, 7111, "ghostnexus", "Gnarltooth")
    await kill_quest(cmd, 7112, "ghostnexus", "Infernal Knight")
    await kill_quest(cmd, 7113, "ghostnexus", "Abumi Guchi")
    await _hand(cmd, 7114, "ghostnexus", (),
                (("Spare Weapon", "Infernal Knight", 8),
                 ("Crate of Food", "Abumi Guchi", 8)))
    await kill_quest(cmd, 7115, "ghostnexus", "Nether Warlock")
    await kill_quest(cmd, 7116, "ghostnexus", "Manifestation of Grief")
    await kill_quest(cmd, 7117, "ghostnexus", "Manifestation of Rage")
    await kill_quest(cmd, 7118, "ghostnexus", "Mahou's Anguish")


async def shadowsong(cmd: Command) -> None:
    if await cmd.is_completed_before(7348):
        return
    if not await cmd.is_completed_before(7341):
        await _hand(cmd, 7340, "shadowsong", (),
                    (("Shadow Medal", "Shadowflame Troll", 5),))
    await kill_quest(cmd, 7341, "shadowsong", "Tune-A-Fish")
    await kill_quest(cmd, 7342, "shadowsong", "Beatle")
    await kill_quest(cmd, 7343, "shadowsong", "Shattered Crystal")
    await _hand(cmd, 7344, "shadowsong", (),
                (("Mega Shadow Medal", "Shadowflame Ur-Troll", 3),))
    await kill_quest(cmd, 7345, "shadowsong", "Mozard")
    await kill_quest(cmd, 7346, "shadowsong", "Pachelbel's Cannon")
    await kill_quest(cmd, 7347, "shadowsong", "Mozard")
    await kill_quest(cmd, 7348, "shadowsong", "Oh'Garr")


async def dark_ally(cmd: Command) -> None:
    if await cmd.is_completed_before(7428):
        return
    await _hand(cmd, 7419, "darkally", ((7179, 6),),
                (("Shadow Destroyed", "Shadow", 10, "r2", "Left"),))
    await _hand(cmd, 7420, "darkally", (),
                (("Underworld Granite", "Underworld Golem", 8),
                 ("Underworld Diamond", "Underworld Golem", 8)))
    await map_item_quest(cmd, 7421, "darkally", ((7180, 1), (7181, 8)), 1)
    await kill_quest(cmd, 7422, "darkally", "Dark Makai")
    await _hand(cmd, 7423, "darkally", (),
                (("Shredded Shadow", "Shadow", 9, "r2", "Left"),))
    await _hand(cmd, 7424, "darkally", (),
                (("Defectors Slain", "Legion Defector", 10),
                 ("Legion Soul", "Legion Defector", 5)))
    await kill_quest(cmd, 7425, "darkally", "Frozen Pyromancer")
    await kill_quest(cmd, 7426, "darkally", "Underworld Golem")
    await map_item_quest(cmd, 7427, "darkally", 7182, 1)
    await kill_quest(cmd, 7428, "darkally", "Underfiend")


async def dark_alliance(cmd: Command) -> None:
    if await cmd.is_completed_before(7460):
        return
    await dark_ally(cmd)
    await _hand(cmd, 7446, "darkalliance", ((7224, 8),),
                (("Shadow Slain", "Shadow", 8),))
    await _hand(cmd, 7447, "darkalliance", ((7225, 1),),
                (("Shadow Sword Slain", "Shadowblade", 7),))
    await kill_quest(cmd, 7448, "darkalliance", "Shadow Void")
    await kill_quest(cmd, 7449, "darkalliance", "Shadow Makai")
    await kill_quest(cmd, 7450, "darkalliance", "Shadow Void")
    await map_item_quest(cmd, 7451, "darkalliance", 7226, 8)
    await map_item_quest(cmd, 7452, "darkalliance", 7227, 1)
    await kill_quest(cmd, 7453, "darkalliance", "Underlava")
    await kill_quest(cmd, 7454, "darkalliance", "Underworld Imp")
    await map_item_quest(cmd, 7455, "darkalliance", 7228, 6)
    await kill_quest(cmd, 7456, "darkalliance", "Underflame Guardian")
    await map_item_quest(cmd, 7457, "darkalliance", 7229, 1)
    await kill_quest(cmd, 7458, "darkalliance", "Shadow")
    await map_item_quest(cmd, 7459, "darkalliance", 7230, 1)
    await kill_quest(cmd, 7460, "darkalliance", "ShadowFlame Nulgath")


async def inner_shadows(cmd: Command) -> None:
    if await cmd.is_completed_before(7472):
        return
    await dark_alliance(cmd)
    await kill_quest(cmd, 7461, "innershadows", "Infected Minion")
    await _hand(cmd, 7462, "innershadows", ((7271, 1),),
                (("Dry Bones", "Infected Minion", 8),))
    await kill_quest(cmd, 7463, "innershadows", "Infected Minion")
    await map_item_quest(cmd, 7464, "innershadows", 7272, 1)
    await map_item_quest(cmd, 7465, "innershadows", 7273, 8)
    await kill_quest(cmd, 7466, "innershadows", "Shadowcrow")
    await kill_quest(cmd, 7467, "innershadows", "Shadow ShadowScythe")
    await kill_quest(cmd, 7468, "innershadows", "Infected Minion")
    await map_item_quest(cmd, 7469, "innershadows", 7274, 5)
    await _hand(cmd, 7470, "innershadows", (),
                (("Blackened Herbs", "ShadowSpitter", 7),
                 ("Shadowy Feathers", "Shadowcrow", 7)))
    await map_item_quest(cmd, 7471, "innershadows", 7275, 5)
    await kill_quest(cmd, 7472, "innershadows", "Krahen")


async def tyndarius(cmd: Command, war_training_merge: bool = False) -> None:
    if await cmd.is_completed_before(8243):
        return
    await inner_shadows(cmd)
    await kill_quest(cmd, 8125, "fireplanewar", "Shadowflame Soldier")
    await kill_quest(cmd, 8126, "fireplanewar", "Shadowflame Soldier")
    await kill_quest(cmd, 8127, "fireplanewar", "Shadefire Onslaught")
    await kill_quest(cmd, 8128, "fireplanewar", "Shadowflame Soldier")
    await _hand(cmd, 8129, "fireplanewar", ((8523, 5),),
                (("Battles Turned", "Shadowflame Soldier", 5),))
    await kill_quest(cmd, 8130, "fireplanewar", "Shadefire Onslaught")
    await kill_quest(cmd, 8131, "fireplanewar", "ShadowClaw")
    await kill_quest(cmd, 8132, "fireplanewar", "Shadefire Elemental")
    await _hand(cmd, 8133, "fireplanewar", ((8524, 5),),
                (("Shadowflame Removed", "Living Shadowflame", 5),))
    await kill_quest(cmd, 8134, "fireplanewar", "Living Shadowflame")
    await kill_quest(cmd, 8135, "fireplanewar", "ShadowFlame Phedra")
    await kill_quest(cmd, 8136, "shadowfireplane", "Living Shadowflame")
    await map_item_quest(cmd, 8137, "shadowfireplane", 8544, 5)
    await kill_quest(cmd, 8138, "shadowfireplane", "Onslaught Knight")
    await map_item_quest(cmd, 8139, "shadowfireplane", 8542, 1)
    await cmd.sleep(5000)
    await _hand(cmd, 8140, "shadowfireplane", ((8543, 1),),
                (("Shadow Flamewing Defeated", "Shadow Wing", 2, "r6", "Left"),
                 ("Shadowfire Summoner Defeated", "Shadowfire Summoner", 1,
                  "r6", "Left")))
    await _hand(cmd, 8141, "shadowfireplane", (),
                (("Shadowfire Corporal Defeated", "Shadowfire Corporal", 5),
                 ("Onslaught Knight Defeated", "Onslaught Knight", 5)))
    await kill_quest(cmd, 8142, "shadowfireplane", "Shadowfire Tiger")
    await kill_quest(cmd, 8143, "shadowfireplane", "Shadowfire Corporal")
    await kill_quest(cmd, 8144, "shadowfireplane", "Elius")
    await kill_quest(cmd, 8179, "fireinvasion", "Onslaught Knight")
    await _hand(cmd, 8180, "fireinvasion", ((8728, 3),),
                (("Tiger Slain", "Shadowfire Tiger", 10),))
    await kill_quest(cmd, 8181, "fireinvasion", "Shadefire Cavalry")
    await kill_quest(cmd, 8182, "fireinvasion", "Shadowfire Corporal")
    await _hand(cmd, 8183, "fireinvasion", ((8729, 6),),
                (("Shadefire Elemental Slain", "Shadefire Elemental", 7),))
    await kill_quest(cmd, 8184, "fireinvasion", "Shadefire Major")
    await _hand(cmd, 8185, "fireinvasion", (),
                (("Elemental Slain", "Shadefire Elemental", 7, "r8", "Top"),
                 ("Tiger Slain", "Shadowfire Tiger", 7, "r7", "Top")))
    await kill_quest(cmd, 8186, "fireinvasion", "Living Shadowflame")
    await kill_quest(cmd, 8187, "fireinvasion", "Shadefire Colonel")
    await kill_quest(cmd, 8188, "fireinvasion", "Living Shadowflame")
    await kill_quest(cmd, 8189, "fireinvasion", "Onslaught Knight")
    await kill_quest(cmd, 8190, "fireinvasion", "Shadefire General")
    await kill_quest(cmd, 8191, "fireinvasion", "Shadowflame Kyron")
    await _hand(cmd, 8192, "fireinvasion", (),
                (("ShadowFlame Tag", "Living Shadowflame", 15),
                 ("Corrupted Badge", "Shadefire Cavalry", 3)))
    await kill_quest(cmd, 8193, "wartraining", "Simulated Shadefire")
    await map_item_quest(cmd, 8194, "wartraining", 8746, 4)
    await kill_quest(cmd, 8195, "wartraining", "Simulated Major")
    await kill_quest(cmd, 8196, "wartraining", "Simulated Elius")
    await kill_quest(cmd, 8197, "wartraining", "Simulated Fire")
    await kill_quest(cmd, 8198, "wartraining", "Simulated Elemental")
    await kill_quest(cmd, 8199, "wartraining", "Simulated Fire")
    await kill_quest(cmd, 8200, "wartraining", "Fire Champion")
    await kill_quest(cmd, 8201, "wartraining", "Warfury Soldier")
    await kill_quest(cmd, 8202, "wartraining", "Warfury Elite")
    await kill_quest(cmd, 8203, "wartraining", "Varga")
    if war_training_merge:
        return
    await kill_quest(cmd, 8204, "wartraining", "Warfury Soldier")
    await kill_quest(cmd, 8233, "fireavatar", "Shadefire Colonel")
    await kill_quest(cmd, 8234, "fireavatar", "Shadefire Major")
    await map_item_quest(cmd, 8235, "fireavatar", 8859, 4)
    await kill_quest(cmd, 8236, "fireavatar", "Shadefire Cavalry")
    await kill_quest(cmd, 8237, "fireavatar", "Shadefire Colonel")
    await kill_quest(cmd, 8238, "fireavatar", "Elius")
    await kill_quest(cmd, 8239, "fireavatar", "Living Shadowflame")
    await kill_quest(cmd, 8240, "fireavatar", "Shadefire Elemental")
    await _hand(cmd, 8241, "fireavatar", (),
                (("Shadow Lava Defeated", "Shadow Lava", 8, "r8", "Left"),))
    await _hand(cmd, 8242, "fireavatar", (),
                (("Power Restored", "Living Shadowflame", 10, "r7", "Left"),))
    await _hand(cmd, 8243, "fireavatar", (),
                (("Fire Orb Defeated", "Fire Orb", 2),
                 ("Avatar Tyndarius Defeated", "Avatar Tyndarius", 1)))


async def complete_core_sow(cmd: Command) -> None:
    await shadow_war(cmd)
    await shadowlord_keep(cmd)
    await timestream(cmd)
    await granite_cove(cmd)
    await blacksea_keep(cmd)
    await junkhoard(cmd)
    await junkheap(cmd)
    await shadowgrove(cmd)
    await aozora_hills(cmd)
    await ghost_nexus(cmd)
    await shadowsong(cmd)
    await dark_ally(cmd)
    await dark_alliance(cmd)
    await inner_shadows(cmd)
    await tyndarius(cmd)
    await ruined_crown(cmd)
    await timekeep(cmd)
    await timestream_war(cmd)
    await dead_lines(cmd)
    await shadow_flame(cmd)
    await mana_cradle(cmd)


RUINED_CROWN_LAST = 8787

#: The quests ``RuinedCrown`` writes out by hand: ``(quest, [(item, monster, qty)])``.
RUINED_CROWN_HANDS = (
    (8779, (("Busted Helmet", "Mana-Burdened Knight", 7),
            ("Brittle Bone", "Mana-Burdened Minion", 7))),
    (8782, (("Swordhaven Crest", "Mana-Burdened Knight", 7),
            ("Shadowscythe Crest", "Mana-Burdened Minion", 7))),
    (8786, (("Frienzied Mana Cleared", "Frenzied Mana", 6),)),
)
RUINED_CROWN_8786_MAP_ITEM = 10386

#: Quest 8788, the merge-shop quest the source runs *after* the gate quest.
RUINED_CROWN_MERGE_QUEST = 8788
RUINED_CROWN_MERGE_FARM = (("Mana Residue", "Frenzied Mana", 8),
                           ("Mage's Blood Sample", "Mana-Burdened Mage", 8))
RUINED_CROWN_MERGE_SOLO = ("Warlic's Favor", "Calamitous Warlic")


async def ruined_crown(cmd: Command) -> None:
    """``CoreSoW.RuinedCrown``: quests 8778-8788 in /ruinedcrown.

    Two source quirks are kept as they are:

    * 8784 runs *before* 8783 (the comment says so too);
    * 8788 sits after the 8787 gate, so it only runs on the pass that finishes
      8787 -- a call on an account that already has 8787 returns at the top and
      never reaches it.
    """
    if await cmd.is_completed_before(RUINED_CROWN_LAST):
        return

    await map_item_quest(cmd, 8778, "ruinedcrown", (10380, 10382, 10383), 1)

    for quest_id, hunts in RUINED_CROWN_HANDS:
        if await cmd.is_completed_before(quest_id):
            continue
        await cmd.ensure_accept_quest(quest_id)
        if quest_id == 8786:
            await cmd.join_map("ruinedcrown")
            await cmd.get_map_item(RUINED_CROWN_8786_MAP_ITEM)
        for item, monster, qty in hunts:
            await hunt_item(cmd, item, qty, "ruinedcrown", monster_name=monster)
        await cmd.ensure_turn_in_quest(quest_id)

    await map_item_quest(cmd, 8780, "ruinedcrown", 10384, 6)
    await kill_quest(cmd, 8781, "ruinedcrown", "Mana-Burdened Mage")
    await map_item_quest(cmd, 8784, "ruinedcrown", 10385, 6)   # before 8783
    await kill_quest(cmd, 8783, "ruinedcrown", "Frenzied Mana")
    await kill_quest(cmd, 8785, "ruinedcrown", "Mana-Burdened Mage")
    await kill_quest(cmd, RUINED_CROWN_LAST, "ruinedcrown", "Calamitous Warlic")

    # Em-pathetic Connection (Merge Shop Quest) 8788
    await cmd.ensure_accept_quest(RUINED_CROWN_MERGE_QUEST)
    await equip_class(cmd)
    for item, monster, qty in RUINED_CROWN_MERGE_FARM:
        await hunt_item(cmd, item, qty, "ruinedcrown", monster_name=monster)
    await equip_class(cmd, solo=True)
    await hunt_item(cmd, RUINED_CROWN_MERGE_SOLO[0], 1, "ruinedcrown",
                    monster_name=RUINED_CROWN_MERGE_SOLO[1])
    await cmd.ensure_turn_in_quest(RUINED_CROWN_MERGE_QUEST)


async def main(cmd: Command):
    await ruined_crown(cmd)


TIMEKEEP_LAST = 8813
TIMEKEEP_MAP = "timekeep"

#: ``Timekeep``'s hand-written quests: ``(quest, [(item, monster, qty)])``.
TIMEKEEP_HANDS = (
    (8810, (("Imp Bones", "Distorted Imp", 7),
            ("Mage Quelled", "Mana-Burdened Mage", 7))),
    (8811, (("Mumbler Crushed", "Mumbler", 7),
            ("Locust Smashed", "Decaying Locust", 7))),
    (8813, (("Gar's Resignation Letter", "Mal-formed Gar", 1),
            ("Mumbler Drool", "Mumbler", 8),
            ("Locust Wings", "Decaying Locust", 8))),
)


async def timekeep(cmd: Command) -> None:
    """``CoreSoW.Timekeep``: quests 8803-8813 in /timekeep.

    The source writes the map as ``"Timekeep"`` in the plain quest calls and
    ``"timekeep"`` in the hand-written ones; this engine compares map names
    without case, so one spelling is used throughout.
    """
    if await cmd.is_completed_before(TIMEKEEP_LAST):
        return

    await ruined_crown(cmd)

    await map_item_quest(cmd, 8803, TIMEKEEP_MAP, (10455, 10456, 10457), 1)
    await kill_quest(cmd, 8804, TIMEKEEP_MAP, "Decaying Locust")
    await kill_quest(cmd, 8805, TIMEKEEP_MAP, "Distorted Imp")
    await map_item_quest(cmd, 8806, TIMEKEEP_MAP, 10458, 6)
    await kill_quest(cmd, 8807, TIMEKEEP_MAP, "Mana-Burdened Mage")
    await map_item_quest(cmd, 8808, TIMEKEEP_MAP, (10459, 10460), 1)
    await kill_quest(cmd, 8809, TIMEKEEP_MAP, "Mumbler")

    for quest_id, hunts in TIMEKEEP_HANDS:
        if await cmd.is_completed_before(quest_id):
            continue
        await cmd.ensure_accept_quest(quest_id)
        for item, monster, qty in hunts:
            await hunt_item(cmd, item, qty, TIMEKEEP_MAP, monster_name=monster)
        await cmd.ensure_turn_in_quest(quest_id)

    await kill_quest(cmd, 8812, TIMEKEEP_MAP, "Mal-formed Gar")


TIMESTREAM_WAR_LAST = 8819
TIMESTREAM_WAR_MAP = "streamwar"
TIMESTREAM_MEDAL_QUEST = 8814
TIMESTREAM_MEDAL = ("Timestream Medal", "Decaying Locust", 5)


async def timestream_war(cmd: Command) -> None:
    """``CoreSoW.TimestreamWar``: quests 8814-8819 in /streamwar.

    The source guards 8814 with ``Bot.Quests.IsUnlocked(8816)`` -- a client-side
    slot value this engine has no way to read.  The same question is asked the
    server's way instead: if 8816 is already done, 8814's medals are not needed.
    """
    if await cmd.is_completed_before(TIMESTREAM_WAR_LAST):
        return

    await timekeep(cmd)

    if not await cmd.is_completed_before(8816):
        await cmd.ensure_accept_quest(TIMESTREAM_MEDAL_QUEST)
        await hunt_item(cmd, TIMESTREAM_MEDAL[0], TIMESTREAM_MEDAL[2],
                        TIMESTREAM_WAR_MAP, monster_name=TIMESTREAM_MEDAL[1])
        await cmd.ensure_turn_in_quest(TIMESTREAM_MEDAL_QUEST)

    await kill_quest(cmd, 8816, TIMESTREAM_WAR_MAP, "Mumbler")
    await kill_quest(cmd, 8817, TIMESTREAM_WAR_MAP, "Decaying Locust")
    await kill_quest(cmd, 8818, TIMESTREAM_WAR_MAP, "False Wyvern")
    await kill_quest(cmd, TIMESTREAM_WAR_LAST, TIMESTREAM_WAR_MAP, "Second Speaker")


DEADLINES_LAST = 8868
DEADLINES_MAP = "deadlines"

#: ``DeadLines``' hand-written quests: ``(quest, map items, hunts)``.  Seven of
#: the eight want map items *and* a drop before they can be turned in.
DEADLINES_HANDS = (
    (8860, (10602,), (("Mana Dispelled", "Frenzied Mana", 6),)),
    (8861, (10603, 10604), (("Shadowfall Helm", "Shadowfall Warrior", 7),)),
    (8862, (10605, 10606), (("Knight's Crest", "Swordhaven Knight", 7),)),
    (8863, (10607, 10608), (("Shadowfall Bones", "Shadowfall Warrior", 7),)),
    (8864, (10609, 10610), (("Knight's Armaments", "Swordhaven Knight", 7),)),
    (8865, (10611, 10612), (("Mana Dissipated", "Frenzied Mana", 6),)),
    (8866, (10613,), (("Mage Hoods", "Chaos Mage", 6),)),
    (8867, (10614,), (("Mana Cleared", "Frenzied Mana", 6),)),
)


async def dead_lines(cmd: Command) -> None:
    """``CoreSoW.DeadLines``: quests 8859-8868 in /deadlines.

    The last quest is fought in the solo class, which the source sets just before
    it; the map name is written ``"DeadLines"`` there and ``"deadlines"`` in the
    hand-written blocks, and one spelling is used here throughout.
    """
    if await cmd.is_completed_before(DEADLINES_LAST):
        return

    await timestream_war(cmd)

    await map_item_quest(cmd, 8859, DEADLINES_MAP, 10601, 6)

    for quest_id, map_items, hunts in DEADLINES_HANDS:
        if await cmd.is_completed_before(quest_id):
            continue
        await cmd.ensure_accept_quest(quest_id)
        await cmd.join_map(DEADLINES_MAP)
        for item_id in map_items:
            await cmd.get_map_item(item_id)
        for item, monster, qty in hunts:
            await hunt_item(cmd, item, qty, DEADLINES_MAP, monster_name=monster)
        await cmd.ensure_turn_in_quest(quest_id)

    await equip_class(cmd, solo=True)
    await kill_quest(cmd, DEADLINES_LAST, DEADLINES_MAP, "Eternal Dragon")


SHADOWFLAME_LAST = 8965
SHADOWFLAME_MAP = "worldscore"

#: ``ShadowFlame``'s hand-written quests: ``(quest, [(map item, qty)], hunts)``.
SHADOWFLAME_HANDS = (
    (8957, ((10878, 5),), (("Pulsating Mana Residue", "Elemental Attempt", 12),)),
    (8958, ((10879, 1),), (("Waxen Horns", "Infernal Mockery", 12),)),
    (8959, ((10880, 4),), (("Infernal Shoved", "Infernal Mockery", 10),)),
    (8960, ((10881, 1),), (("Vanquished Elemental", "Elemental Attempt", 14),)),
    (8963, ((10883, 1),), (("Rubbery Wings", "Infernal Mockery", 14),)),
    (8964, ((10884, 1),), (("Sterile Mana", "Elemental Attempt", 16),)),
)


async def shadow_flame(cmd: Command) -> None:
    """``CoreSoW.ShadowFlame``: quests 8956-8965 in /worldscore."""
    if await cmd.is_completed_before(SHADOWFLAME_LAST):
        return

    await dead_lines(cmd)
    await equip_class(cmd, solo=True)

    # Lies in Peace 8956 -- one quest, a map item and a kill.
    await map_item_quest(cmd, 8956, SHADOWFLAME_MAP, 10877, 1)
    await kill_quest(cmd, 8956, SHADOWFLAME_MAP, "False Wyvern")

    for quest_id, map_items, hunts in SHADOWFLAME_HANDS:
        if await cmd.is_completed_before(quest_id):
            continue
        await cmd.ensure_accept_quest(quest_id)
        await cmd.join_map(SHADOWFLAME_MAP)
        for item_id, qty in map_items:
            await cmd.get_map_item(item_id, qty)
        for item, monster, qty in hunts:
            await hunt_item(cmd, item, qty, SHADOWFLAME_MAP, monster_name=monster)
        await cmd.ensure_turn_in_quest(quest_id)

    await map_item_quest(cmd, 8961, SHADOWFLAME_MAP, 10882, 4)
    await kill_quest(cmd, 8962, SHADOWFLAME_MAP, "Crystalized Mana")
    await kill_quest(cmd, SHADOWFLAME_LAST, SHADOWFLAME_MAP, "Mask of Tranquility")


#: ``CoreSoW.MainyuDrops`` -- the Mainyu's drops, banked after the fight.
MAINYU_DROPS = ("Mainyu Rune", "Mainyu Tail", "Mainyu Wings")

#: ``CoreSoW.MalgorDrops`` -- Malgor's drops, banked with them.
MALGOR_DROPS = ("Shadow DragonMaster",
                "Shadow DragonMaster's Helm",
                "Shadow DragonMaster's Tail + Blades",
                "Shadow Dragonscale Blade",
                "Shadowflame Devastation",
                "ShadowFlame Dragon Blade",
                "Shadowflame Shroud",
                "Shadowflame Vanguard Armet",
                "Shadowflame Vanguard Armet Locks",
                "Shadowflame Vanguard Spear")

MANACRADLE_LAST = 9126
#: The last quest the port actually turns in.  9126/9127 are commented out in
#: the source, so ``MANACRADLE_LAST`` can never be completed here and the whole
#: region would be walked again on every run; either id means "region done".
MANACRADLE_DONE = 9125
MANACRADLE_MAP = "manacradle"

#: ``ManaCradle``'s hand-written quests, same shape as above.
MANACRADLE_HANDS = (
    (9119, (), (("Crystal Shard", "Crystalized Mana", 8),
                ("Elemental Drops", "Elemental Attempt", 8))),
    (9123, ((11271, 1),), (("Dark Shard", "Darkness Elemental", 10),
                           ("Dark Residue", "Dark Tainted Mana", 10))),
)
#: Malgor and The Mainyu, the two the source fights in its dodge class.
MANACRADLE_BOSSES = ((9124, "Malgor"), (9125, "The Mainyu"))


async def mana_cradle(cmd: Command) -> None:
    """``CoreSoW.ManaCradle``: quests 9116-9125 in /manacradle.

    This is the last link of the chain ``AOR.TerminaTemple`` needs.

    Where this engine cannot follow, it says so instead of guessing:
    ``Core.EquipClass(ClassType.Dodge)`` has no ``Dodge`` case here, so the solo
    class is equipped for the two bosses, and ``Adv.GearStore`` is skipped, as
    everywhere else in this port.  ``Core.ToBank(MainyuDrops + MalgorDrops)`` is
    here: those are plain name lists in the source, ported as
    :data:`MAINYU_DROPS` and :data:`MALGOR_DROPS`.  The last two quests
    (9126/9127) are commented out in the source and stay out.
    """
    if (await cmd.is_completed_before(MANACRADLE_LAST)
            or await cmd.is_completed_before(MANACRADLE_DONE)):
        return

    await shadow_flame(cmd)
    await equip_class(cmd, solo=True)

    await kill_quest(cmd, 9116, MANACRADLE_MAP, "Elemental Attempt")
    await kill_quest(cmd, 9117, MANACRADLE_MAP, "Crystalized Mana")
    await map_item_quest(cmd, 9118, MANACRADLE_MAP, ((11268, 3), (11269, 3)))

    for quest_id, map_items, hunts in MANACRADLE_HANDS:
        if await cmd.is_completed_before(quest_id):
            continue
        await cmd.ensure_accept_quest(quest_id)
        await cmd.join_map(MANACRADLE_MAP)
        for item_id, qty in map_items:
            await cmd.get_map_item(item_id, qty)
        for item, monster, qty in hunts:
            await hunt_item(cmd, item, qty, MANACRADLE_MAP, monster_name=monster)
        await cmd.ensure_turn_in_quest(quest_id)

    await kill_quest(cmd, 9120, MANACRADLE_MAP, "Dark Tainted Mana")
    await kill_quest(cmd, 9121, MANACRADLE_MAP, "Darkness Elemental")
    await map_item_quest(cmd, 9122, MANACRADLE_MAP, 11270, 5)

    # The reference swaps to its dodge class here; this engine has no Dodge case.
    await equip_class(cmd, solo=True)
    for quest_id, monster in MANACRADLE_BOSSES:
        await kill_quest(cmd, quest_id, MANACRADLE_MAP, monster)

    await cmd.inv_to_bank(MALGOR_DROPS + MAINYU_DROPS)
