import time

from core.bot import Bot, CustomError
import commands as cmd
from core.command import Command

# The standard rotation. Order only matters for the paths that replay it
# literally (the chrono branch and the non-async command list); the scheduler in
# Command.use_next_skill collapses the duplicate slot on entry.
DEFAULT_SKILL_LIST: list[int] = [0, 1, 2, 0, 3, 4]

#: How many times a hunt will ask for its map before giving up.  ``join_map``
#: already waits out a transfer that is still in flight, so more than a couple
#: of passes means the map itself cannot be reached -- and reporting that beats
#: retrying for the rest of the run.
JOIN_ATTEMPTS: int = 5

#: How many times a hunt will ask for its cell before giving up.  ``jump_cell``
#: lands in a second when the cell exists; a cell that is not there (or a
#: character stuck in the wrong instance) never will, and looping on it forever
#: is the "bot is stuck and never comes back" case.
CELL_ATTEMPTS: int = 5

#: How often a hunt re-looks for its monster while nothing is dropping, in
#: seconds, and how long it keeps that up before reporting and stopping.
STALL_CHECK_S: float = 60.0
STALL_GIVE_UP_S: float = 15 * 60.0
#: How many stall checks may end in "walk to the target" before the map itself
#: is re-joined.  One is enough when the player was merely displaced; a list
#: that keeps pointing at a cell with nothing in it only a fresh area packet
#: can fix.
REJOIN_AFTER_LOOKS: int = 3

#: Map+name pairs already reported as ambiguous, so the line appears once.
_AMBIGUOUS_SEEN: set = set()


def warn_ambiguous_target(cmd, target: str, map_name: str = "") -> None:
    """Say so when a plain name matches several monsters in the map.

    AQW reuses names across monster *types*: /junkyard has five "Wild ..." ones
    and the reference kills them by map id, as does the /finalbattle Drakath
    (ids 1, 14, 23) and Embersea's Blazebinder.  A name target picks whichever
    entry the server lists first -- the wrong monster when the quest wants one
    specific one -- so the ambiguity is reported once per map+name instead of
    being left to luck.

    Args:
        cmd: Facade to act through.
        target (str): The monster being hunted, by name.
        map_name (str): The map it is being hunted in.
    """
    if not target or target == "*" or target.startswith("id."):
        return
    where = str(map_name or getattr(cmd.bot, "strMapName", "") or "").lower()
    key = (where, target.lower())
    if key in _AMBIGUOUS_SEEN:
        return
    ids = {str(mon.mon_map_id) for mon in getattr(cmd.bot, "monsters", []) or []
           if (mon.mon_name or "").lower() == target.lower()}
    if len(ids) > 1:
        _AMBIGUOUS_SEEN.add(key)
        cmd.bot.log(f"[hunt] {target!r} matches {len(ids)} monsters in {where} "
                    f"(ids {', '.join(sorted(ids))}); a name target takes one of "
                    f"them. Hunt `id.N` when it has to be a specific one.")


def _held_count(cmd: Command, item_name: str, is_temp: bool) -> int:
    """How many of ``item_name`` the account holds, temp bag included."""
    total = cmd.get_quant_item(item_name)
    player = getattr(cmd.bot, "player", None)
    get_temp = getattr(player, "get_item_temp_inventory", None)
    if get_temp is not None:
        found = get_temp(item_name)
        if found is not None:
            total = max(total, int(getattr(found, "qty", 0) or 0))
    return total


def _fighting(cmd: Command, monster_name: str) -> bool:
    """Whether the hunt's *own* target is alive where the player is standing.

    Used by the stall timer: attacking the target is progress even when nothing
    drops, so a rare drop's dry spell must not look like a stuck bot.

    Two things must not count as a fight.  ``IS_IN_COMBAT`` alone used to: the
    flag is only refreshed by a combat tick (``ct``), so once the last fight
    ends it stays ``True`` and the stall timer never looked for the target
    again.  And so must not *any* monster sharing the player's cell: every map's
    Enter cell carries spawns of its own, so a bot that respawned there while
    hunting a cell-bound monster looked busy for as long as it stood there --
    /ashray's "stuck at Enter" after the fisherman's cell was done.  Only a live
    monster that matches the hunt's own name (or any monster, for ``*``) counts.
    """
    names = [t.strip().lower() for t in str(monster_name or "*").split(',')
             if t.strip()] or ["*"]
    try:
        cell = str(cmd.bot.player.CELL or "").lower()
        for mon in (getattr(cmd.bot, "monsters", None) or []):
            if not (getattr(mon, "is_alive", False) and mon.current_hp > 0):
                continue
            if str(getattr(mon, "frame", "") or "").lower() != cell:
                continue
            if "*" in names:
                return True
            mon_name = (mon.mon_name or "").lower()
            mon_id = str(mon.mon_map_id)
            for target in names:
                if target.startswith("id.") and target.split(".", 1)[-1] == mon_id:
                    return True
                if target in (mon_id, mon_name):
                    return True
    except Exception:
        return False
    return False


def _has_target(cmd: Command, monster_name: str) -> bool:
    """Whether the map's own monster list carries something to attack.

    ``jump_to_monster`` returns silently when it finds nothing, which is what
    leaves a hunt standing still; this is the same match, asked separately.
    """
    names = [t.strip().lower() for t in str(monster_name or "*").split(',')
             if t.strip()] or ["*"]
    for mon in getattr(cmd.bot, "monsters", []) or []:
        # ``jump_to_monster`` skips a monster without a frame, so a target that
        # only matches by name is not one this hunt can actually walk to.
        if not getattr(mon, "frame", ""):
            continue
        if "*" in names:
            return True
        mon_name = (mon.mon_name or "").lower()
        mon_id = str(mon.mon_map_id)
        for target in names:
            if target.startswith("id.") and target.split(".")[1] == mon_id:
                return True
            if target in (mon_id, mon_name):
                return True
    return False


async def _refresh_map(cmd: Command, map_name: str, room_number,
                       item_name: str, monster_name: str) -> bool:
    """Force a fresh area packet by leaving the map and coming back.

    ``join_map`` is a no-op when the caller is already in the map, and the area
    packet -- the only thing that lists a map's monsters with their cells -- is
    sent by the server on a join.  A hunt whose target cannot be found therefore
    has to bounce through another map to get one.  /shadowblast's "stuck at
    Enter" is exactly this: a guard respawned, the list still held its old cell,
    and the bot stood at the spawn casting at nothing.

    Returns:
        bool: True when the map was re-entered.
    """
    cmd.bot.log(f"[hunt] {item_name}: {monster_name} is not in {map_name}'s "
                f"monster list; leaving and re-entering to refresh it")
    bounce = "whitemap" if map_name.lower() == "battleon" else "battleon"
    await cmd.join_map(bounce)
    if not cmd.is_still_connected():
        return False
    return await _join_for_hunt(cmd, map_name, room_number, item_name)


async def move_to_cell(cmd: Command, cell: str, pad: str,
                        item_name: str = "") -> bool:
    """Stand in ``cell``/``pad``, bounded and reported.

    Args:
        cmd (Command): Facade to act through.
        cell (str): Cell the hunt needs.
        pad (str): Pad within that cell.
        item_name (str): What would have been farmed, for the message.

    Returns:
        bool: True once the cell is reached; False when it cannot be, after
        saying so -- the caller then skips the hunt instead of looping.
    """
    attempts = 0
    while cmd.is_still_connected() and cmd.is_not_in_cell(cell):
        attempts += 1
        if attempts > CELL_ATTEMPTS:
            cmd.bot.log(f"[hunt] cell {cell} was not reached after "
                        f"{CELL_ATTEMPTS} tries (in {cmd.bot.strMapName} at "
                        f"{cmd.bot.player.CELL}); {item_name or 'the item'} was "
                        f"not farmed.")
            return False
        if attempts > 1:
            cmd.bot.log(f"[hunt] {cmd.bot.strMapName}/{cell}: still not there, "
                        f"trying again ({attempts}/{CELL_ATTEMPTS})")
        await cmd.jump_cell(cell, pad)
        await cmd.sleep(1000)
    return cmd.is_still_connected() and not cmd.is_not_in_cell(cell)


async def _join_for_hunt(cmd: Command, map_name: str, room_number: int = None,
                         item_name: str = "") -> bool:
    """Join ``map_name`` for a hunt, bounded and reported.

    Args:
        cmd (Command): Facade to act through.
        map_name (str): Map the hunt needs.
        room_number (int | None): Room to ask for, or None for any.
        item_name (str): What would have been farmed, for the message.

    Returns:
        bool: True once the map is reached; False when it cannot be, after
        saying so -- the caller then skips the hunt instead of looping.
    """
    attempts = 0
    while cmd.is_still_connected() and cmd.is_not_in_map(map_name):
        attempts += 1
        if attempts > JOIN_ATTEMPTS:
            cmd.bot.log(f"[hunt] {map_name} could not be reached after "
                        f"{JOIN_ATTEMPTS} tries (still in "
                        f"{cmd.bot.strMapName}); {item_name or 'the item'} was "
                        f"not farmed.")
            return False
        if attempts > 1:
            cmd.bot.log(f"[hunt] {map_name}: join did not land, retrying "
                        f"({attempts}/{JOIN_ATTEMPTS})")
        await cmd.join_map(map_name, room_number)
        await cmd.sleep(1000)
    # "Did we get there", not "are we still connected": a client that dropped
    # while already standing in the map has nothing to join, and the hunt's own
    # loop ends on the disconnect by itself.
    return not cmd.is_not_in_map(map_name)

async def hunt_item(
        cmd: Command,
        item_name: str, 
        item_qty: int, 
        map_name: str, 
        cell: str = None, 
        pad: str = "Left", 
        room_number: int = None, 
        monster_name: str = "*",
        most_monster: bool = False,
        farming_logger: bool = False,
        hunt: bool = False,
        skill_list: list[int] = DEFAULT_SKILL_LIST,
        is_temp: bool = False,
    ):
    if cmd.is_in_bank(item_name):
        await cmd.bank_to_inv(item_name)

    if (cmd.is_in_inventory(item_name, item_qty, operator=">=") or cmd.is_in_inventory(item_name, item_qty, operator=">=", isTemp=True)):
        return

    # One line saying exactly what is being farmed, where, and how much is
    # already in hand -- every caller's log then reads the same way.
    warn_ambiguous_target(cmd, monster_name, map_name)
    if is_temp:
        found = cmd.bot.player.get_item_temp_inventory(item_name)
    else:
        found = cmd.bot.player.get_item_inventory(item_name)
    held = int(getattr(found, "qty", 0) or 0)
    where = map_name + (f"/{cell}" if cell else "")
    if monster_name and monster_name != "*":
        where += f" vs {monster_name}"
    cmd.bot.log(f"[farm] {item_name} x{item_qty} @ {where} "
                f"(held {held}/{item_qty})")

    cmd.add_drop(item_name)
    
    if not await _join_for_hunt(cmd, map_name, room_number, item_name):
        return

    if cell:
        hunt = False
        if not await move_to_cell(cmd, cell, pad, item_name):
            # A cell that is not there is usually a stale area: re-join once, so
            # the fresh moveToArea rebuilds the cell list, and try again before
            # giving the hunt up.  /shadowblast's "stuck at Enter" is this.
            cmd.bot.log(f"[hunt] {item_name}: {cell} was not reachable; "
                        f"re-joining {map_name} and trying once more")
            await cmd.join_map(map_name, room_number)
            if not await move_to_cell(cmd, cell, pad, item_name):
                return
    else:
        await cmd.jump_to_monster(monster_name, most_monster)
        if (getattr(cmd.bot, "monsters", None)
                and not _has_target(cmd, monster_name)):
            # The map knows its monsters and ours is not among them: a
            # dynamically spawned one (shadowblast's guards, which the server
            # announces with respawnMon) whose cell only a fresh area packet can
            # bring back -- and leaving and coming back is the only way to force
            # one from here.
            if not await _refresh_map(cmd, map_name, room_number, item_name,
                                      monster_name):
                return
            await cmd.jump_to_monster(monster_name, most_monster)

    if farming_logger:
        cmd.farming_logger(item_name, item_qty, is_temp)

    skill_list = skill_list
    skill_index = 0

    #: The loop below only stops on the item.  A bot that never reaches the
    #: monster -- standing at Enter because the map's monster list has no match,
    #: the case /shadowblast shows -- keeps casting at nothing and never says so.
    #: So: every STALL_CHECK_S without a single item gained, look for the target
    #: again (a fresh moveToArea is what refreshes the monster list), and after
    #: STALL_GIVE_UP_S of that, report and let the caller (or the session's stall
    #: watchdog) take over.
    last_progress = time.monotonic()
    last_count = _held_count(cmd, item_name, is_temp)
    last_look = last_progress
    looks = 0                       # stall checks since the last real progress

    while cmd.is_still_connected():
        if cmd.is_in_inventory(item_name, item_qty, operator=">=") or cmd.is_in_inventory(item_name, item_qty, operator=">=", isTemp=True):
            await cmd.leave_combat()
            break
        now = time.monotonic()
        held = _held_count(cmd, item_name, is_temp)
        if held != last_count:
            last_count = held
            last_progress = now
            looks = 0
        elif _fighting(cmd, monster_name):
            # Attacking something is progress even when nothing drops: the item
            # may be a rare drop, and a long dry spell while the fight is running
            # is exactly what the farm is supposed to look like.  Only standing
            # still with nothing to hit counts as stalled.
            last_progress = now
            last_look = now
            looks = 0
        elif now - last_progress >= STALL_GIVE_UP_S:
            cmd.bot.log(f"[hunt] {item_name}: no progress for "
                        f"{STALL_GIVE_UP_S / 60:.0f} min in {map_name} "
                        f"(cell {cmd.bot.player.CELL}) and nothing to attack; "
                        f"stopping the hunt.")
            return
        elif now - last_look >= STALL_CHECK_S:
            # Look for the target again.  Anything that moves the player behind
            # the hunt's back -- a death respawn back to Enter, a server move --
            # leaves the loop casting at an empty cell, so the spot is
            # re-taken here rather than only after giving up.
            last_look = now
            looks += 1
            cmd.bot.log(f"[hunt] {item_name}: still at "
                        f"{cmd.bot.player.CELL} with {held}/{item_qty} and no "
                        f"target; going back to the hunt's spot")
            if cell:
                if not await move_to_cell(cmd, cell, pad, item_name):
                    if not await _refresh_map(cmd, map_name, room_number,
                                              item_name, monster_name):
                        return
                    if not await move_to_cell(cmd, cell, pad, item_name):
                        return
            elif _has_target(cmd, monster_name) and looks < REJOIN_AFTER_LOOKS:
                # The map still lists the target, so the player is simply not
                # in its cell: walking is enough, no need to bounce the map.
                await cmd.jump_to_monster(monster_name, most_monster)
            else:
                # Either the list has no match, or walking to it twice did not
                # help -- the list itself is stale, and only a fresh area
                # packet rewrites it.
                if not await _refresh_map(cmd, map_name, room_number, item_name,
                                          monster_name):
                    return
                await cmd.jump_to_monster(monster_name, most_monster)
            continue
        playerclass = cmd.get_equipped_class()
        playerclass = playerclass.item_name if playerclass else ""
        if "chrono shadow" in playerclass.lower():
            # Chrono rotations are order-sensitive, so keep the fixed sequence.
            await cmd.wait_use_skill(skill_list[skill_index])
            skill_index += 1
            if skill_index >= len(skill_list):
                skill_index = 0
            await cmd.sleep(100)
        else:
            # Readiness scheduler: casts whichever listed slot is ready and
            # sleeps internally until the next one comes up. The old round-robin
            # plus a blind sleep(100) after every attempt wasted 1096 attempts
            # and 110 s of the baseline run (SKILL_ANALYSIS.md 3.1/3.2).
            await cmd.use_next_skill(skill_list, monster_name, hunt)
    return

async def hunt_item_by_id(
        cmd: Command,
        item_id: int,
        item_qty: int,
        map_name: str,
        cell: str = None,
        pad: str = "Left",
        monster_map_id: int = 0,
        is_temp: bool = True,
        hunt: bool = False,
    ):
    """Kill a monster *by its map id* until the item *by its id* is held.

    ``Core.KillMonster`` has an overload that names both by id rather than by
    name -- ``fiendshard``'s quest 7898 is one -- and ``hunt_item`` matches by
    name only.  The item is looked for in the temp bag when ``is_temp``, which is
    where quest progress items land.

    ``hunt`` is passed to ``use_next_skill``, so the bot walks to the monster's
    cell the way ``Core.HuntMonsterMapID`` does.
    """
    def held() -> bool:
        item = (cmd.bot.player.get_item_temp_inventory_by_id(item_id)
                if is_temp else None)
        item = item or cmd.bot.player.get_item_inventory_by_id(item_id)
        return bool(item and int(item.qty) >= item_qty)

    if held():
        return

    if not await _join_for_hunt(cmd, map_name, None, f"item {item_id}"):
        return

    if cell:
        if not await move_to_cell(cmd, cell, pad, f"item {item_id}"):
            return

    target = f"id.{monster_map_id}" if monster_map_id else "*"

    def count() -> int:
        item = (cmd.bot.player.get_item_temp_inventory_by_id(item_id)
                if is_temp else None)
        item = item or cmd.bot.player.get_item_inventory_by_id(item_id)
        return int(item.qty) if item is not None else 0

    # Same stall handling as ``hunt_item``: a hunt that never reaches its monster
    # -- the "stuck at Enter" case -- used to cast at nothing forever, because
    # this loop only ever stopped on the item.
    last_progress = time.monotonic()
    last_count = count()
    last_look = last_progress

    while cmd.is_still_connected():
        if held():
            await cmd.leave_combat()
            break
        now = time.monotonic()
        current = count()
        if current != last_count:
            last_count = current
            last_progress = now
            last_look = now
        elif _fighting(cmd, target):
            last_progress = now
            last_look = now
        elif now - last_progress >= STALL_GIVE_UP_S:
            cmd.bot.log(f"[hunt] item {item_id}: no progress for "
                        f"{STALL_GIVE_UP_S / 60:.0f} min in {map_name} "
                        f"(cell {cmd.bot.player.CELL}) and nothing to attack; "
                        f"stopping the hunt.")
            return
        elif now - last_look >= STALL_CHECK_S:
            last_look = now
            cmd.bot.log(f"[hunt] item {item_id}: still at "
                        f"{cmd.bot.player.CELL} with {current}/{item_qty} and no "
                        f"target; going back to the hunt's spot")
            if cell:
                await move_to_cell(cmd, cell, pad, f"item {item_id}")
            else:
                await cmd.jump_to_monster(target)
        await cmd.use_next_skill(DEFAULT_SKILL_LIST, target, hunt)


async def kill_quest(
        cmd: Command,
        quest_id: int,
        map_name: str, 
        monster_name: str = "*",
        room_number: int = None, 
        hunt: bool = False,
        skill_list: list[int] = DEFAULT_SKILL_LIST
    ):
    if await cmd.ensure_accept_quest(quest_id) is False:
        cmd.bot.log(f"[quest] {quest_id} could not be accepted; nothing is "
                    f"hunted for it.")
        raise CustomError(f"quest {quest_id} could not be accepted")
    cmd.add_quest_rewards(quest_id)     # QuestProgression(GetReward: true)
    
    if cmd.can_turnin_quest(quest_id):
        if await cmd.ensure_turn_in_quest(quest_id) is False:
            raise CustomError(f"quest {quest_id} could not be turned in")
        return

    if getattr(cmd, "accept_was_resumed", False):
        # A quest resumed after a relog keeps its progress on the server while
        # the client's temp items are gone, so hunting would never fill them.
        # One turn-in packet settles it instead of looping on nothing.
        if await cmd.ensure_turn_in_quest(quest_id):
            return

    if cmd.is_not_in_map(map_name):
        await cmd.join_map(map_name, room_number)
    
    await cmd.jump_to_monster(monster_name)

    while cmd.is_still_connected():
        if cmd.can_turnin_quest(quest_id):
            await cmd.leave_combat()
            if await cmd.ensure_turn_in_quest(quest_id) is False:
                raise CustomError(f"quest {quest_id} could not be turned in")
            return
        
        await attack_script(cmd, monster_name, hunt, skill_list)
        await cmd.sleep(200)

async def quest_item_req(cmd: Command, map_name: str, item_name: str, qty: int = 1, monster: str = "*", is_temp: bool = True):    
    if cmd.is_not_in_map(map_name):
        await cmd.join_map(map_name)

    while cmd.is_still_connected():
        if cmd.is_in_inventory(item_name, qty, operator=">=", isTemp=is_temp):
            cmd.leave_combat()
            return
        await attack_script(cmd, monster)

        
async def attack_script(cmd: Command, monster_name: str = "*", hunt: bool = False,
                        skill_list: list[int] = DEFAULT_SKILL_LIST):
    """One scheduler tick: cast whichever listed skill is ready.

    Callers already loop on this, so it deliberately performs a single cast
    instead of replaying the whole fixed rotation each pass -- replaying it
    meant every pass re-attempted skills that were still on cooldown.

    ``skill_list`` is the rotation to cast; the reference's advanced ``"1 | 4"``,
    for instance, is ``[0, 1, 4]`` here -- slot 0 is mandatory.
    """
    await cmd.use_next_skill(skill_list, monster_name, hunt)


def hunt_item_cmds(
        item_name: str, 
        item_qty: int, 
        map_name: str, 
        cell: str = None, 
        pad: str = "Left", 
        room_number: int = None, 
        monster_name: str = "*",
        most_monster: bool = False,
    ):
    label_done = f"Hunt for {item_name} [{item_qty}x] is done"
    lebel_farming = f"Farming for {item_name} [{item_qty}x]"
    if cell:
        jumpcmd = cmd.JumpCmd(cell, pad)
    else:
        jumpcmd = cmd.HuntMonsterCmd(monster_name, most_monster)
    return [
        # Check is item in bank
        cmd.IsInBankCmd(item_name),
        cmd.BankToInvCmd(item_name),
        
        # Check is item qty already fullfiled
        cmd.IsInInvCmd(item_name, item_qty, operator=">="),
        cmd.ToLabelCmd(label_done),
        cmd.IsInInvCmd(item_name, item_qty, operator=">=", isTemp=True),
        cmd.ToLabelCmd(label_done),
        
        # Farming items
        cmd.IsNotInMapCmd(map_name),
        cmd.JoinMapCmd(map_name, room_number),
        jumpcmd,
        cmd.LabelCmd(lebel_farming),
        cmd.IsInInvCmd(item_name, item_qty, operator=">="),
        cmd.ToLabelCmd(label_done),
        cmd.IsInInvCmd(item_name, item_qty, operator=">=", isTemp=True),
        cmd.ToLabelCmd(label_done),
        *attack(monster_name),
        cmd.ToLabelCmd(lebel_farming),
        
        cmd.LabelCmd(label_done),
        cmd.SleepCmd(1000)
    ]

def hunt_monster_quest_temp_item(
        quest_id: int,
        map_name: str, 
        room_number: int = None, 
        monster_name: str = "*",
        most_monster: bool = False,
    ):
    """this function is used to do a quest required only one kind of temp item"""
    label_done = f"Hunt for quest [{quest_id}] is done"
    lebel_farming = f"Hunt for quest [{quest_id}]"
    label_stop = f"stopping quest {quest_id}"
    return [
        cmd.AcceptQuestCmd(quest_id),
        cmd.SleepCmd(1000),
        cmd.QuestNotInProgressCmd(quest_id),
        cmd.ToLabelCmd(label_stop),
        
        # Check is item qty already fullfiled
        cmd.CanTurnInQuestCmd(quest_id),
        cmd.ToLabelCmd(label_done),
        
        # Farming items
        cmd.IsNotInMapCmd(map_name),
        cmd.JoinMapCmd(map_name, room_number),
        cmd.HuntMonsterCmd(monster_name, most_monster),
        cmd.LabelCmd(lebel_farming),
        cmd.CanTurnInQuestCmd(quest_id),
        cmd.ToLabelCmd(label_done),
        *attack(monster_name),
        cmd.ToLabelCmd(lebel_farming),
        
        cmd.LabelCmd(label_done),
        cmd.TurnInQuestCmd(quest_id),
        cmd.LabelCmd(label_stop),
        cmd.SleepCmd(1000)
    ]
    
def attack(monster_name = "*"):
    return [cmd.UseSkillCmd(slot, monster_name) for slot in DEFAULT_SKILL_LIST]

def attack_len():
    return len(attack())