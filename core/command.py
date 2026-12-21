import asyncio
import json
import time
from datetime import datetime
from functools import wraps
from inspect import iscoroutinefunction
from typing import List, Optional, Sequence, Tuple, Union
from colorama import Fore
from enum import Enum

from core.player import Player
from core.utils import normalize
from model.inventory import ItemInventory, ItemType, ScrollType
from model.faction import Faction, MAX_REP
from model.quest import Quest, normalize_quest_id
from model.monster import Monster
from model.player_area import PlayerArea
from model.shop import Shop

def check_alive(func):
    """Wait for the player to come back, then run the function.

    Respawn is owned by ``handlers.death_handler`` (fired on ``playerDeath``)
    and by the queue loop.  This decorator must never respawn and must never
    block:

    * the old **sync** path looped on ``time.sleep(1)`` inside the event loop,
      so a dead player hitting a sync method (``get_monster_hp`` is called on
      every fight tick) froze the whole bot -- the async death handler could not
      tick and the respawn looked "stopped";
    * both paths also sent their own ``resPlayerTimed``, racing that handler.
    """

    @wraps(func)
    def sync_wrapper(self: 'Command', *args, **kwargs):
        if not self.is_still_connected():
            return
        return func(self, *args, **kwargs)

    @wraps(func)
    async def async_wrapper(self: 'Command', *args, **kwargs):
        start_time = time.time()
        while (not self.is_player_alive() and self.is_still_connected()
               and time.time() - start_time <= 11):
            await asyncio.sleep(0.2)   # non-blocking; the death handler respawns
        if not self.is_still_connected():
            return
        return await func(self, *args, **kwargs)

    # Check if the function is async and use the appropriate wrapper
    return async_wrapper if iscoroutinefunction(func) else sync_wrapper

#: How many passes a farm loop may change nothing before it gives up.
QUIET_PASSES = 3


def world_signature(cmd: 'Command') -> tuple:
    """Cheap fingerprint of a farm pass: carried stock, temp items, gold, rep."""
    player = getattr(getattr(cmd, "bot", None), "player", None)
    if player is None:
        player = getattr(cmd, "player", None)
    if player is None:
        return ()
    carried = sum(int(getattr(item, "qty", 0) or 0)
                  for item in getattr(player, "INVENTORY", []) or [])
    temp = sum(int(getattr(item, "qty", 0) or 0)
               for item in getattr(player, "TEMPINVENTORY", []) or [])
    # Reputation is the only progress a rep quest gives, so a farm that turns
    # its quest in for rep alone would otherwise look like it changed nothing.
    rep = sum(int(getattr(faction, "rep", 0) or 0)
              for faction in getattr(player, "FACTIONS", []) or [])
    return (carried, temp, int(getattr(player, "GOLD", 0) or 0),
            int(getattr(player, "LEVEL", 0) or 0), rep)


class StopRequested(BaseException):
    """Raised inside a running script when there is no point going on.

    A script is a straight line of steps, and every step used to just return
    quietly once the connection flag dropped -- so pressing stop made the run
    walk all the way to its end, printing each "Daily: ..." and "[farm] ..."
    line on the way.  One raise unwinds the chain, so a stopped run says only
    that it was stopped.

    It derives from :class:`BaseException`, like ``CancelledError``, so the
    ``except Exception`` wrappers that steps use for "this shop was missing"
    cannot swallow the stop and carry on.
    """


class PassGuard:
    """Stops a farm loop that is no longer changing anything.

    A loop built only from calls that return before their first ``await`` never
    yields: the whole event loop stops with it -- the packet reader, every task,
    the auto quest turn-in and the session watchdog included.  Nothing is
    printed, no packet moves and the character stands where it was, which is the
    "stuck at Enter with no sign of life".  ``tick`` is called once per pass: it
    yields, and after ``max_quiet_passes`` passes with no change at all it says
    so and reports False, so the loop ends instead of freezing.

    Use :meth:`Command.pass_guard` to build one.
    """

    def __init__(self, cmd: 'Command', label: str,
                 max_quiet_passes: int = QUIET_PASSES):
        self.cmd = cmd
        self.label = label
        self.max_quiet_passes = max_quiet_passes
        self.quiet = 0
        self.seen = world_signature(cmd)

    async def tick(self) -> bool:
        """Yield once and report whether the loop should keep going."""
        # A full second, not just a yield: the auto quest turn-in runs on this
        # same loop and needs the pass to give it room before the next one.
        await self.cmd.sleep(1000)
        now = world_signature(self.cmd)
        if now == self.seen:
            self.quiet += 1
            if self.quiet >= self.max_quiet_passes:
                self.cmd.bot.log(f"[farm] {self.label}: {self.quiet} passes "
                                 f"changed nothing; stopping instead of "
                                 f"spinning without yielding.")
                return False
        else:
            self.quiet = 0
            self.seen = now
        return True


class SkillMode(Enum):
    BUFF_ONLY = 1    # using buff type skill only 
    ATTACK_ONLY = 2  # using attack type skill only
    ALL = 3    # using both type skills
    NONE = 4    # pause attack
    
class Command:
    """Facade that exposes quest, item, map, combat, player, and utility helpers."""
        
    quest_to_check: Optional[int] = None
    is_green_quest_var: Optional[bool] = None
    is_completed_before_var: Optional[bool] = None

    # Pacing floors between two consecutive skill packets, in ms.
    #
    # The server has *two independent* action tracks, measured live on Twilly,
    # Twig, Alteon and Yorumi on 2026-12-21 with the same Legion Revenant
    # loadout (raw captures and analysis under ``real-test/``):
    #
    #   slots 1-5 at 700 / 850 / 950 ms -> "Please slow down. Last action was
    #                                      too soon!" (the packet is rejected)
    #   slots 1-5 at 1000 / 1050 / 1100 ms -> accepted on all four servers
    #   slot 0 <-> slots 1-5 at ~0 ms -> second action silently dropped;
    #                                     100 ms -> accepted both ways
    #   slot 0 recast at 1000 ms -> silently dropped; 1203 ms -> accepted
    #
    # So slots 1-5 share one ~1 s server action cooldown, while slot 0
    # (auto-attack) only obeys its own sAct cooldown. The old code used a
    # single timestamp for both tracks, which made a main skill wait after an
    # auto-attack and vice versa. 1050 ms leaves 50 ms of jitter headroom over
    # the observed 1000 ms boundary; MIN_ACTION_GAP_MS only guards the server's
    # same-tick silent drop between the two independent tracks.
    MIN_SKILL_GAP_MS: int = 1050
    MIN_ACTION_GAP_MS: int = 150
    # Safety floor only: slot 0's own cooldown (sAct cd reduced by CDR, then
    # Player.updateNextUse's latency allowance) is the real constraint.
    AUTO_ATTACK_MIN_GAP_MS: int = 300
    # Latency allowance handed to Player.updateNextUse -- see its docstring.
    CD_START_DELAY_MS: int = 200

    #: How many times ``ensure_accept_quest`` / ``ensure_turn_in_quest`` will
    #: retry before giving up and saying so.  One second per pass, so the
    #: default is about a minute.
    #:
    #: These loops used to be unbounded, which is fine while the server is
    #: merely slow and fatal when it is never going to answer: a quest whose
    #: requirements cannot be met stays in progress forever, so the loop hangs
    #: the bot with no error at all.  Nothing else would have ended it --
    #: "Missing Turn In Item" only fills ``bot.missing_turn_in_item_questid``,
    #: which no bail-out consults.
    ENSURE_MAX_ATTEMPTS: int = 60

    #: Pause after each quest check.  A story guard walks its dependency chain
    #: one quest at a time (Ashray -> Termina Temple -> Mana Cradle -> ...), and
    #: back to back those probes read as a burst of ``ccqr`` lines rather than
    #: as steps.  This is pacing for the log's sake only, so set it to 0 when
    #: speed matters more than reading the run.
    QUEST_GAP_MS: int = 1500

    #: How long ``join_map`` waits for the client to report the new map before
    #: giving up and letting the caller's own loop retry.  A transfer normally
    #: lands in about two seconds; the bound only covers a server that never
    #: answers.
    MAP_JOIN_TIMEOUT_MS: int = 10000

    #: How many times ``ensure_load_shop`` asks for a shop before giving up and
    #: saying so.  One second per pass; a shop packet normally lands at once.
    SHOP_LOAD_MAX_ATTEMPTS: int = 10

    def __init__(self, bot, init_handler = False):
        from core.bot import Bot
        self.bot: Bot = bot
        self.last_skill_cast_ms: int = 0
        self.last_auto_attack_cast_ms: int = 0
        #: Set by ``_socket_enhancement``: True only when the worn item's
        #: enhancement id actually changed to the requested one after the
        #: packet.  False means "sent, could not confirm" -- never "applied".
        self.last_enhancement_verified: bool = False
        #: Set by ``ensure_accept_quest`` when the accept was refused only
        #: because the quest was already in progress from an earlier session --
        #: the case whose server-side progress the client cannot see.
        self.accept_was_resumed: bool = False

        if init_handler:
            self.bot.subscribe(self._message_handler)

    def is_still_connected(self) -> bool:
        """Check whether the client connection is still active."""
        self.bot.accept_quest
        return self.bot.is_client_connected

    def check_stop(self) -> None:
        """Raise :class:`StopRequested` when the run is being stopped.

        Every helper used to return quietly once the connection flag dropped,
        which let the script walk to its own end printing step by step -- the
        reason a stopped run still scrolled a whole Farmer Joe log past the
        stop button.  One raise unwinds the whole chain instead.

        Raises:
            StopRequested: when the bot is stopping (someone pressed stop) or
            the session has already ended.
        """
        if getattr(self.bot, "stop_requested", False):
            raise StopRequested("the bot was stopped")
        # ``getattr`` default True: a test stub without the flag is "running",
        # not "disconnected".
        if not getattr(self.bot, "is_client_connected", True):
            raise StopRequested("the connection ended")

    def is_valid_json(self, s: str) -> bool:
        """Return True when the provided string parses as JSON."""
        try:
            json.loads(s)
            return True
        except json.JSONDecodeError:
            return False

    @check_alive
    async def ensure_accept_quest(self, quest_id: int,
                                  max_attempts: int = ENSURE_MAX_ATTEMPTS
                                  ) -> bool:
        """Keep accepting a quest until it is in progress or the client disconnects.

        Args:
            quest_id (int): Identifier of the quest to accept.
            max_attempts (int): Give up after this many tries and report.

        Returns:
            bool: True once the quest is tracked as in progress, False when it
            never got there -- the caller can then stop instead of assuming the
            farm is under way.
        """
        quest_id = normalize_quest_id(quest_id)
        self.check_stop()
        attempts = 0
        self.accept_was_resumed = False
        while self.quest_not_in_progress(quest_id) and self.is_still_connected():
            if quest_id in self.bot.failed_get_quest_datas:
                # The refusal has two very different causes and the reply does
                # not say which: the quest is already in progress (accepted in
                # an earlier session -- the login packet never lists those, so
                # the bot cannot know) or this account may not take it at all.
                # Ask for the quest data: the server only sends a quest back
                # once it is in progress.
                self.bot.write_message(
                    f"%xt%zm%getQuests%{self.bot.areaId}%{quest_id}%")
                await self.sleep(1000)
                if self.quest_in_progress(quest_id):
                    self.bot.failed_get_quest_datas.remove(quest_id)
                    self.accept_was_resumed = True
                    self.bot.log(f"[accept] quest {quest_id} was already in "
                                 f"progress; carrying on.")
                    return True
                print(Fore.YELLOW + f"[accept] quest {quest_id} was refused by "
                      f"the server; stopping." + Fore.RESET)
                return False
            attempts += 1
            if attempts > max_attempts:
                print(Fore.YELLOW + f"[accept] quest {quest_id} is still not in "
                      f"progress after {max_attempts} attempts; stopping."
                      + Fore.RESET)
                return False
            await self.accept_quest(quest_id)
            await self.sleep(1000)
        return self.quest_in_progress(quest_id)

    @check_alive
    async def ensure_turn_in_quest(self, quest_id: int, item_id: int = -1,
                                   amount: int = 1,
                                   max_attempts: int = ENSURE_MAX_ATTEMPTS
                                   ) -> bool:
        """Attempt to turn in a quest until it leaves the in-progress list.

        Args:
            quest_id (int): Identifier of the quest to complete.
            item_id (int): Required item id for turn-in when applicable.
            amount (int): Quantity of the required item.
            max_attempts (int): Give up after this many tries and report.

        Returns:
            bool: True when the quest left the progress list, False when it
            could not be turned in.  Stops early -- without sending anything --
            when the turn-in requirements are not in the inventory, because the
            server would only answer "Missing Turn In Item" again.
        """
        quest_id = normalize_quest_id(quest_id)
        self.check_stop()
        # Two refusals are permanent, so asking again is pure noise: "Missing
        # Badge" -- the answer a daily gives when it is not available right now
        # ({"bSuccess":0,"QuestID":802,"msg":"Missing Badge"}), which is what
        # produced a ccqr line every two seconds -- and "One Time Quest Only".
        def _permanent_refusal() -> str:
            check_day = getattr(self.bot, "daily_unavailable", None)
            if check_day is not None:
                refused_badge = check_day(quest_id)
            else:                       # a stub bot without the day bookkeeping
                refused_badge = int(quest_id) in getattr(
                    self.bot, "missing_badge_questid", [])
            if refused_badge:
                return ("is not available right now (the server refused it for "
                        "a missing badge)")
            if int(quest_id) in getattr(self.bot, "one_time_questid", []):
                return "was already completed once"
            return ""

        reason = _permanent_refusal()
        if reason:
            print(Fore.YELLOW + f"[turn-in] quest {quest_id} {reason}; not "
                  f"retried." + Fore.RESET)
            return False
        attempts = 0
        while self.quest_in_progress(quest_id) and self.is_still_connected():
            # The refusal arrives during the sleep below; re-check so the
            # remaining attempts do not ask again for something that is not
            # coming (that was the every-two-seconds ccqr line).
            reason = _permanent_refusal()
            if reason:
                print(Fore.YELLOW + f"[turn-in] quest {quest_id} {reason}; "
                      f"stopping." + Fore.RESET)
                return False
            if quest_id in self.bot.failed_get_quest_datas:
                print(Fore.YELLOW + f"[turn-in] quest {quest_id} was refused by "
                      f"the server; stopping." + Fore.RESET)
                return False
            if not self.can_turnin_quest(quest_id):
                # The client's view can lag the server's: a quest picked up
                # again after a relog keeps its progress on the server while the
                # temp items are gone from the client, and the server then
                # refuses further map-item pickups.  One packet settles it --
                # the reply either completes the quest or refuses the item.
                await self.turn_in_quest(quest_id, item_id, amount)
                await self.sleep(1000)
                if not self.quest_in_progress(quest_id):
                    return True
                print(Fore.YELLOW + f"[turn-in] quest {quest_id} is in progress "
                      f"but its requirements are not met." + Fore.RESET)
                return False
            attempts += 1
            if attempts > max_attempts:
                print(Fore.YELLOW + f"[turn-in] quest {quest_id} did not leave "
                      f"the progress list after {max_attempts} attempts; "
                      f"stopping." + Fore.RESET)
                return False
            await self.turn_in_quest(quest_id, item_id, amount)
            await self.sleep(1000)
        return not self.quest_in_progress(quest_id)

    @check_alive
    async def accept_quest(self, quest_id: int) -> None:
        """Send a single quest accept packet and wait briefly for the response.

        Args:
            quest_id (int): Identifier of the quest to accept.

        Returns:
            None: The coroutine simply delays to allow server processing."""
        quest_id = normalize_quest_id(quest_id)
        self.bot.accept_quest(quest_id)
        print("trying accept quest:", quest_id)
        await asyncio.sleep(1)

    @check_alive
    async def turn_in_quest(self, quest_id: int, item_id: int = -1, qty: int = 1) -> None:
        """Submit quest completion requirements and leave combat if needed.

        Args:
            quest_id (int): Identifier of the quest to turn in.
            item_id (int): Required item id for the submission.
            qty (int): Quantity of the required item.

        Returns:
            None: Updates quest tracking state and delays for server processing."""
        self.quest_to_check = normalize_quest_id(quest_id)
        await self.bot.ensure_leave_from_combat()
        self.bot.turn_in_quest(self.quest_to_check, item_id, qty)
        await asyncio.sleep(1)

    def quest_not_in_progress(self, quest_id: int) -> bool:
        """Return True when the quest is not currently tracked in progress."""
        return self.bot.quest_not_in_progress(quest_id)

    def quest_in_progress(self, quest_id: int) -> bool:
        """Return True when the quest is present in the in-progress list."""
        return not self.bot.quest_not_in_progress(quest_id)

    def get_loaded_quest(self, quest_id: int) -> Optional[Quest]:
        """Return the in-progress :class:`Quest` for ``quest_id``, or None.

        The port of reading the reference bot's ``Core.EnsureLoad(id)`` result: the object
        carries the chain position (``slot``/``value``), the one-time flags
        (``is_once``/``field``) and the turn-in requirements
        (``turn_in_items``) -- none of which the older dict-only access
        exposed.  ``None`` means the quest is not accepted right now.
        """
        return self.bot.get_loaded_quest(quest_id)

    def get_quest_rewards(self, quest_id: int) -> List[str]:
        """Reward item names of an in-progress quest, straight from the payload.

        The port of the reference bot's ``Core.QuestRewards``: feed the result to
        :meth:`add_drop` so the reward is actually picked up.  Returns ``[]``
        when the quest is not loaded or the server sent no rewards.

        Note:
            the reference bot reads these from a client-side quest cache; the live
            ``getQuests`` payload carries them too, under ``oRewards``.
        """
        quest = self.bot.get_loaded_quest(quest_id)
        return quest.reward_names if quest else []

    def get_quest_reward_entries(self, quest_id: int
                                 ) -> List[Tuple[int, str, int]]:
        """A quest's rewards as ``(item_id, name, max_stack)``.

        What a "farm this until it is full" loop actually needs: the item id the
        turn-in packet wants, the name to match the inventory on, and the cap to
        stop at.  Reading it here keeps callers out of ``Quest`` internals.

        Args:
            quest_id (int): Identifier of an in-progress quest.

        Returns:
            List[Tuple[int, str, int]]: One entry per reward, in payload order.
            Empty when the quest is not loaded, or when the payload sent no
            reward *names* -- the ``getQuests`` payload nests them differently
            from quest to quest, and some send none at all.  ``Quest.reward_ids``
            tells the two cases apart.
        """
        quest = self.bot.get_loaded_quest(quest_id)
        return quest.reward_entries if quest else []

    def add_quest_rewards(self, quest_id: int) -> List[str]:
        """Whitelist a quest's reward items (the reference bot's ``AddDrop(QuestRewards(id))``).

        Returns:
            List[str]: The names that were whitelisted (empty when none).
        """
        names = self.get_quest_rewards(quest_id)
        if names:
            self.add_drop(names)
        return names

    def can_turnin_quest(self, questId: int) -> bool:
        """Delegate to the bot helper that checks quest completion requirements."""
        return self.bot.can_turn_in_quest(questId)

    @check_alive
    async def is_green_quest(self, quest_id: int, timeout_sec: float = 3.0) -> bool:
        """Check whether a quest is marked green (ready to turn in).

        Args:
            quest_id (int): Identifier of the quest to inspect.
            timeout_sec (float): Maximum wait time for server response in seconds.

        Returns:
            bool: True when the server reports the quest as green."""
        self.is_green_quest_var = None
        await self.turn_in_quest(quest_id)
        start_time = time.time()
        while(self.is_still_connected()):
            if self.is_green_quest_var is not None:
                output = self.is_green_quest_var
                # print(f"{quest_id} is {self.is_green_quest_var}")
                self.is_green_quest_var = None
                return output
            if time.time() - start_time > timeout_sec:
                self.is_green_quest_var = None
                return False
            await self.sleep(100)
        return False

    @check_alive
    async def is_completed_before(self, quest_id: int, timeout_sec: float = 3.0) -> bool:
        """Determine whether the quest has been completed previously.

        Args:
            quest_id (int): Identifier of the quest to inspect.
            timeout_sec (float): Maximum wait time for server response in seconds.

        Returns:
            bool: True when the server indicates prior completion."""
        if hasattr(self.bot, "one_time_questid") and int(quest_id) in self.bot.one_time_questid:
            return True

        self.is_completed_before_var = None
        await self.turn_in_quest(quest_id)
        start_time = time.time()
        while(self.is_still_connected()):
            if hasattr(self.bot, "one_time_questid") and int(quest_id) in self.bot.one_time_questid:
                self.is_completed_before_var = None
                await self.sleep(self.QUEST_GAP_MS)
                return True
            if self.is_completed_before_var is not None:
                output = self.is_completed_before_var
                self.is_completed_before_var = None
                await self.sleep(self.QUEST_GAP_MS)
                return output
            if time.time() - start_time > timeout_sec:
                self.is_completed_before_var = None
                await self.sleep(self.QUEST_GAP_MS)
                return False
            await self.sleep(100)
        return False

    @check_alive
    async def accept_quest_bulk(self, quest_id: int, increment: int, ensure:bool = False):
        """Accept a range of quests sequentially.

        Args:
            quest_id (int): Starting quest identifier.
            increment (int): Number of consecutive quest ids to process.
            ensure (bool): Use ensure-accept logic for each quest when True."""
        print(f"accepting quest from {quest_id} to {quest_id + increment}")
        for i in range(increment):
            if ensure:
                await self.ensure_accept_quest(quest_id + i)
            elif not ensure:
                await self.accept_quest(quest_id + i)

    @check_alive
    async def register_quest(self, questId: int) -> bool:
        """Register a quest for auto accept and complete system.

        Args:
            questId (int): Identifier of the quest to register.

        Returns:
            bool: True when the quest is registered *and* in progress.  False
            only when the accept was refused, which the caller has to report --
            a registered quest that never got accepted never drops its reward.
        """
        questId = normalize_quest_id(questId)
        if questId not in self.bot.registered_auto_quest_ids:
            self.bot.registered_auto_quest_ids.append(questId)
            return await self.ensure_accept_quest(questId)
        return True

    def unregister_quest(self, quest_id: int) -> None:
        """Stop auto-accepting and auto-completing a registered quest (sync).

        The counterpart of :meth:`register_quest`, and the port of the reference bot's
        ``Core.CancelRegisteredQuests`` for one id.  The background task in
        ``handlers/register_quest.py`` re-reads the list on every pass, so the
        quest is left alone from its next tick.
        """
        quest_id = normalize_quest_id(quest_id)
        if quest_id in self.bot.registered_auto_quest_ids:
            self.bot.registered_auto_quest_ids.remove(quest_id)

    def cancel_registered_quests(self) -> None:
        """Forget every registered auto quest (sync).

        the reference bot's ``Core.CancelRegisteredQuests``.  Useful at the end of a farm
        loop: a registered quest keeps being turned in forever otherwise.
        """
        self.bot.registered_auto_quest_ids.clear()

    async def buy_item_cmd(self, item_name: str, shop_id: int, qty: int = 1) -> None:
        """Buy an item from a shop, loading data when necessary.

        Args:
            item_name (str): Name of the shop item to purchase.
            shop_id (int): Identifier of the shop to query.
            qty (int): Quantity to purchase in a single request.

        Returns:
            None: The coroutine sends the purchase packet asynchronously.
        """
        await self.bot.ensure_leave_from_combat()
        shop = None
        for loaded_shop in self.bot.loaded_shop_datas:
            if str(loaded_shop.shop_id) == str(shop_id):
                shop = loaded_shop
                break
        if shop:
            for shop_item in shop.items:
                if shop_item.item_name == item_name.lower():
                    packet = f"%xt%zm%buyItem%{self.bot.areaId}%{shop_item.item_id}%{shop.shop_id}%{shop_item.shop_item_id}%{qty}%"
                    self.bot.write_message(packet)
                    await asyncio.sleep(0.5)
                    break
        else:
            packet = f"%xt%zm%loadShop%{self.bot.areaId}%{shop_id}%"
            self.bot.write_message(packet)
            await asyncio.sleep(1)
            self.bot.index -= 1

    def is_in_bank(self, itemName: str, itemQty: int = 1, operator: str = ">=") -> bool:
        """Check whether the bank holds a given quantity of an item.

        Args:
            itemName (str): Name of the item to inspect.
            itemQty (int): Quantity threshold to test.
            operator (str): Comparison operator understood by the bot API.

        Returns:
            bool: True when the bank fulfils the requested quantity test.
        """
        inBank = self.bot.player.isInBank(itemName, itemQty, operator)
        return inBank[0]

    def is_in_inventory(self, itemName: str, itemQty: int = 1, operator: str = ">=", isTemp: bool = False) -> bool:
        """Check whether the inventory (temp or permanent) has enough items.

        Args:
            itemName (str): Name of the item to inspect.
            itemQty (int): Quantity threshold to test.
            operator (str): Comparison operator understood by the bot API.
            isTemp (bool): When True, inspect the temporary inventory.

        Returns:
            bool: True when the inventory satisfies the quantity requirement.
        """
        inInv = self.bot.player.isInInventory(itemName, itemQty, operator, isTemp)
        return inInv[0]

    def is_in_inventory_or_bank(self, itemName: str, itemQty: int = 1, operator: str = ">=", isTemp: bool = False) -> bool:
        """Check whether an item is available in bank or inventory.

        Args:
            itemName (str): Name of the item to inspect.
            itemQty (int): Quantity threshold to test.
            operator (str): Comparison operator understood by the bot API.
            isTemp (bool): When True, include the temporary inventory.

        Returns:
            bool: True when either storage location satisfies the check.
        """
        return self.is_in_bank(itemName, itemQty, operator) or self.is_in_inventory(itemName, itemQty, operator, isTemp)

    async def has_item(self, itemName: str, itemQty: int = 1,
                       operator: str = ">=", isTemp: bool = False) -> bool:
        """Bank-aware :meth:`is_in_inventory`: withdraw first, then answer.

        The reference bot's ``Core.CheckInventory`` withdraws from the bank by
        default (``toInv: true``), so a banked item counts as owned there.  This
        engine's ``is_in_inventory`` never moves anything, so a guard built on it
        reads a banked item as missing -- and the farm then runs again for
        something already owned.

        Args:
            itemName (str): Name of the item to inspect.
            itemQty (int): Quantity threshold to test.
            operator (str): Comparison operator understood by the bot API.
            isTemp (bool): When True, inspect the temporary inventory.  Banked
                stock cannot satisfy a temp check, so nothing is withdrawn.

        Returns:
            bool: True when the inventory satisfies the check, after any
            withdrawal the bank could supply.
        """
        if not isTemp and self.is_in_bank(itemName):
            # any banked stock, not just enough of it: withdraw first, then let
            # the inventory answer for itself
            print(Fore.CYAN + f"[bank] {itemName}: pulling the banked stock "
                  f"into the inventory." + Fore.RESET)
            await self.bank_to_inv(itemName)
        return self.is_in_inventory(itemName, itemQty, operator, isTemp)

    async def has_item_id(self, itemId: int) -> bool:
        """Bank-aware ownership test by item id (``CheckInventory(int)``).

        Same rule as :meth:`has_item`, for call sites that only know the id --
        the two Void Knight Swords and the pet gates are the common ones.
        """
        banked = self.bot.player.get_item_bank_by_id(itemId)
        if banked is not None:
            print(Fore.CYAN + f"[bank] {banked.item_name}: pulling the banked "
                  f"stock into the inventory." + Fore.RESET)
            await self.bank_to_inv(banked.item_name)
        return self.bot.player.get_item_inventory_by_id(itemId) is not None

    async def has_any_item(self, names: Sequence[str]) -> bool:
        """True when at least one of ``names`` is held (``CheckInventory(…, any)``)."""
        for name in names:
            if await self.has_item(name):
                return True
        return False

    async def has_any_item_id(self, item_ids: Sequence[int]) -> bool:
        """True when at least one of ``item_ids`` is held."""
        for item_id in item_ids:
            if await self.has_item_id(item_id):
                return True
        return False

    def get_quant_item(self, itemName: str) -> int:
        """Return the current quantity of an item in the inventory.

        Args:
            itemName (str): Name of the inventory item.

        Returns:
            int: Quantity of the item, or 0 when the item is missing.
        """
        # get item quant from inventory
        item_inventory = self.bot.player.get_item_inventory(itemName)
        if item_inventory:
            return item_inventory.qty
        return 0

    def farming_logger(self, item_name: str, item_qty: int = 1, is_temp: bool = False) -> None:
        """Log farming progress for a specific item.

        Args:
            item_name (str): Name of the item being farmed.
            item_qty (int): Target quantity for the farming session.
            is_temp (bool): Whether to read from the temporary inventory.

        Returns:
            None: Prints progress information to the console.
        """
        # Determine inventory type and fetch the item
        inventory_type = "temp" if is_temp else "inv"
        get_inventory = (
            self.bot.player.get_item_temp_inventory
            if is_temp else self.bot.player.get_item_inventory
        )

        # Fetch the item
        item = get_inventory(item_name)
        inv_item_qty = item.qty if item else 0

        # Prepare log message
        current_time = datetime.now().strftime('%H:%M:%S')
        message = (
            f"{Fore.CYAN}[{current_time}] [{inventory_type}] {item_name} "
            f"{inv_item_qty}/{item_qty}{Fore.RESET}"
        )

        # Print log message
        print(message)

    @check_alive
    async def bank_to_inv(self, itemNames: Union[str, List[str]]) -> None:
        """Move items from the bank to the inventory.

        Args:
            itemNames (Union[str, List[str]]): Single name or list of names to transfer.

        Returns:
            None: The coroutine issues move requests for each item.
        """
        itemNames = itemNames if isinstance(itemNames, list) else [itemNames]
        for item in itemNames:
            if not self.is_still_connected():
                return
            item = self.bot.player.get_item_bank(item)        
            if item:
                packet = f"%xt%zm%bankToInv%{self.bot.areaId}%{item.item_id}%{item.char_item_id}%"
                self.bot.write_message(packet)
                is_exist = False
                for itemInv in self.bot.player.INVENTORY:
                    if itemInv.item_name == item.item_name:
                        self.bot.player.INVENTORY.remove(itemInv)
                        self.bot.player.INVENTORY.append(item)
                        is_exist = True
                        break
                if not is_exist:
                    self.bot.player.INVENTORY.append(item)
                for itemBank in self.bot.player.BANK:
                    if itemBank.item_name == item.item_name:
                        self.bot.player.BANK.remove(itemBank)
                        break
                await asyncio.sleep(1)

    @check_alive
    async def inv_to_bank(self, itemNames: Union[str, List[str]]) -> None:
        """Move items from the inventory to the bank.

        Args:
            itemNames (Union[str, List[str]]): Single name or list of names to transfer.

        Returns:
            None: The coroutine issues transfer packets for each item.
        """
        await self.leave_combat()
        # A tuple used to be wrapped into ``[tuple]`` and handed to
        # ``get_item_inventory``, which calls ``.lower()`` on what it is given:
        # that killed the script with "'tuple' object has no attribute
        # 'lower'".  Only a bare string is a single name.
        if isinstance(itemNames, str):
            itemNames = [itemNames]
        else:
            itemNames = list(itemNames)
        for item in itemNames:
            if not self.is_still_connected():
                return
            item = self.bot.player.get_item_inventory(item)        
            if item:
                packet = f"%xt%zm%bankFromInv%{self.bot.areaId}%{item.item_id}%{item.char_item_id}%"
                self.bot.write_message(packet)
                is_exist = False
                for itemBank in self.bot.player.BANK:
                    if itemBank.item_name == item.item_name:
                        self.bot.player.BANK.remove(itemBank)
                        self.bot.player.BANK.append(item)
                        is_exist = True
                        break
                if not is_exist:
                    self.bot.player.BANK.append(item)
                for itemInv in self.bot.player.INVENTORY:
                    if itemInv.item_name == item.item_name:
                        self.bot.player.INVENTORY.remove(itemInv)
                        break
                await asyncio.sleep(1)

    @check_alive
    async def equip_item(self, item_name: str) -> bool:
        """Equip an inventory item, withdrawing it from the bank if needed.

        Lookup order is deliberate, and is what a caller relies on to decide
        whether to abort:

        1. in inventory and already equipped -> True, nothing sent;
        2. in inventory -> equip it, True;
        3. in the **bank** only -> withdraw it (``bank_to_inv``), then equip,
           True -- classes are commonly banked, so this stops "the class is
           owned but not worn" from looking like a missing item;
        4. in neither -> False, with a message saying which was checked.

        Args:
            item_name (str): Name of the item to equip.

        Returns:
            bool: True when the item is equipped afterwards, False when it is
            in neither inventory nor bank.  Callers that must not run with the
            wrong gear (see ``bot.ultra.core_ultra.CoreUltra.apply_loadout``)
            stop the bot on False instead of fighting in whatever was on.
        """
        self.check_stop()
        await self.bot.ensure_leave_from_combat()

        if await self._equip_held_item(item_name):
            return True

        if self.is_in_bank(item_name):
            print(Fore.CYAN +
                  f"[equip_item] {item_name!r} is in the bank -- withdrawing it"
                  + Fore.RESET)
            await self.bank_to_inv(item_name)
            if await self._equip_held_item(item_name):
                return True

        print(Fore.YELLOW +
              f"[equip_item] {item_name!r} is in neither inventory nor bank "
              f"({len(self.bot.player.INVENTORY)} in inventory, "
              f"{len(self.bot.player.BANK)} in bank)." + Fore.RESET)
        return False

    async def _equip_held_item(self, item_name: str) -> bool:
        """Equip from ``INVENTORY`` only; False when the name matches nothing.

        Split out so ``equip_item`` can retry it after withdrawing from the
        bank rather than duplicating the match-and-packet logic.
        """
        is_equipped = False
        s_type = None
        for item in self.bot.player.INVENTORY:
            if normalize(item.item_name.lower()) == normalize(item_name.lower()):
                if item.is_equipped:
                    return True
                print(f"equipping {item_name}")
                packet = f"%xt%zm%equipItem%{self.bot.areaId}%{item.item_id}%"
                self.bot.write_message(packet)
                is_equipped = True
                s_type = item.s_type
                item.is_equipped = is_equipped
                await asyncio.sleep(1)
                break
        # Update unequip previous item
        if is_equipped and s_type:
            for item in self.bot.player.INVENTORY:
                if item.s_type == s_type and item.is_equipped and not item.item_name == item_name.lower():
                    item.is_equipped = False
                    break
        return is_equipped

    @check_alive
    async def equip_scroll(self, item_name: str, item_type: ScrollType = ScrollType.SCROLL) -> bool:
        """Equip a scroll or potion from the player's inventory.

        Args:
            item_name (str): Name of the scroll or potion to equip.
            item_type (ScrollType): Scroll category to include in the packet.

        Returns:
            bool: True when the scroll was found and its packet sent, False
            when inventory has no item by that name -- so a caller can refuse
            to start a fight that depends on the scroll.
        """
        for item in self.bot.player.INVENTORY:
            if item.item_name.lower() == item_name.lower():
                packet = f"%xt%zm%geia%{self.bot.areaId}%{item_type.value}%{item.s_meta}%{item.item_id}%"
                self.bot.scroll_id = item.item_id
                self.bot.write_message(packet)
                await asyncio.sleep(1)
                return True
        print(Fore.YELLOW +
              f"[equip_scroll] {item_name!r} is not in inventory "
              f"({len(self.bot.player.INVENTORY)} items checked)." + Fore.RESET)
        return False

    async def use_item(self, item_name: str) -> bool:
        """Consume a tonic/elixir from the inventory (not the slot-5 cast).

        The reference's ``UsePotion`` for tonics and elixirs; a combat potion
        goes through :meth:`equip_potion` + ``use_skill(5)`` instead.
        """
        for item in self.bot.player.INVENTORY:
            if item.item_name.lower() != item_name.lower():
                continue
            self.bot.use_item(item.item_id)
            await asyncio.sleep(0.5)
            return True
        print(Fore.YELLOW + f"[use_item] {item_name!r} is not in inventory."
              + Fore.RESET)
        return False

    async def equip_potion(self, item_name: str) -> bool:
        """Equip a combat potion into slot 5 (``geia ... potion``)."""
        return await self.equip_scroll(item_name, ScrollType.POTION)

    @check_alive
    async def equip_item_by_enhancement(self, enh_id: int) -> bool:
        """Equip the first item carrying a given enhancement.

        Backwards-compatible wrapper over :meth:`equip_enhancement`.

        Args:
            enh_id (int): Prefer an ``EnhID`` (the enhancement's unique item
                id, e.g. 70752 = Valiance R7).  An ``EnhPatternID`` is still
                accepted for old call sites, but patterns are ambiguous --
                pattern 10 covers seven different weapon enhancements -- so
                prefer the name (``equip_enhancement("Valiance")``) or the id.

        Returns:
            bool: True when an item was found and equip was attempted.
        """
        return await self.equip_enhancement(enh_id)

    @check_alive
    async def enhance_item(self, item_id: int, enhancement_item_id: int,
                           shop_id: int) -> None:
        """Socket an enhancement into an item (``CoreAdvanced``'s one write).

        ``AutoEnhance`` does all of its choosing in C# and then applies the
        result with a single packet::

            %xt%zm%enhanceItemShop%{roomId}%{item.ID}%{bestEnhancement.ID}%{shopID}%

        so this is the whole "apply an enhancement" surface, and everything above
        it -- which shop, which entry -- is the caller's decision.

        Args:
            item_id (int): Id of the item to enhance.
            enhancement_item_id (int): Id of the enhancement, as the shop sells
                it (the shop entries in ``item.ItemID``).
            shop_id (int): The enhancement shop it is being bought from.
        """
        packet = (f"%xt%zm%enhanceItemShop%{self.bot.areaId}%{item_id}%"
                  f"{enhancement_item_id}%{shop_id}%")
        self.bot.write_message(packet)
        await asyncio.sleep(1)

    async def equip_enhancement(self, enhancement: Union[int, str],
                                slot: Optional[str] = None, *,
                                level: Optional[int] = None,
                                rarity: Optional[int] = None,
                                enhance_if_missing: bool = False) -> bool:
        """Equip whatever item has a given enhancement socketed.

        This is the "which weapon do I want" selector: pick the enhancement and
        the item carrying it gets equipped, rather than naming the item.

        An enhancement only fits one slot -- Valiance a weapon, Penitence a
        cape, Vim a helm -- so when a name maps to a single slot the filter is
        applied automatically and you do not need to repeat it.

        Args:
            enhancement: An enhancement name (``"Valiance"``), an ``EnhID``
                (70752), a numeric string (``"70752"``), or an ``EnhPatternID``
                (legacy; see the ambiguity note below).
            slot (str): Overrides the slot inferred from the enhancement.
                Accepts readable names (``"weapon"``, ``"helm"``, ``"cape"``,
                ``"class"``, ``"armor"``) or raw ``sES`` codes (``"Weapon"``,
                ``"he"``, ``"ba"``, ``"ar"``, ``"co"``).
            level (int): Only meaningful for a *basic* enhancement named as
                text.  Those shops sell one name at every level 51..100, so
                the name is a family and ``level`` picks the tier.  Ignored
                when ``enhancement`` is an id, since an id is already unique.
            rarity (int): Further narrows a ``level`` lookup.  Needed only at
                the cap, where level 100 exists at both rarity 5 and 6.
            enhance_if_missing (bool): When the account owns no item carrying
                this enhancement, socket it into whatever is already equipped
                in that slot instead of failing.  This is the other half of the
                same intent -- "use this enhancement" rather than "use the item
                that has it" -- and is what a fresh account needs, since it
                owns no enhanced gear yet.  The tier is picked from the shop
                data, at or under the equipped item's level.

        Returns:
            bool: True when a matching item was found and the equip packet was
                sent, or when ``enhance_if_missing`` socketed the enhancement
                onto the equipped item.  False means *nothing matched* --
                unknown name, empty inventory, ambiguous target with no slot, a
                ``level`` the shop does not sell, no owned item, or nothing
                equipped to socket into -- and prints why, so callers fail
                loudly instead of silently doing nothing.

        Example::

            await cmd.equip_enhancement("Valiance")      # equips a weapon
            await cmd.equip_enhancement("Penitence")     # equips a cape
            await cmd.equip_enhancement("Forge", slot="he")
            await cmd.equip_enhancement(70752)           # Valiance R7 by id
            await cmd.equip_enhancement("Wizard Armor Enhancement",
                                        level=100)       # basic, by tier
            await cmd.equip_enhancement("Wizard Armor Enhancement",
                                        level=100, rarity=6)  # -> 52276
            await cmd.equip_enhancement("Valiance",
                                        enhance_if_missing=True)  # socket it

        Note:
            Passing a raw pattern id (the old ``enh_pattern_id=`` style) is
            ambiguous for pattern 10, which seven weapon enhancements share --
            "equip pattern 10" has no single right answer.  A warning names the
            candidates and asks for ``slot=``; every other pattern maps to one
            enhancement and resolves cleanly.  Pattern 6 became shared too
            once the basic file was added: forge *Elysium* and basic *Wizard*
            both report it, so prefer a name or an EnhID there as well.
        """
        from model import enhancement as enh

        # --- normalise / validate the slot -----------------------------
        try:
            wanted_slot = enh.slot_code(slot)
        except ValueError as exc:
            print(Fore.YELLOW + f"[equip_enhancement] {exc}" + Fore.RESET)
            return False

        # --- resolve the enhancement itself ----------------------------
        records: List = []
        # What we ultimately match inventory against.  A `level` lookup
        # narrows a *name* to a set of EnhIDs, so the name is matched first
        # and then filtered down to `tier_ids`.
        target: Union[int, str] = enhancement
        tier_ids: Optional[set] = None
        tier_by_id: dict = {}
        named = isinstance(enhancement, str) and not enhancement.strip().isdigit()
        if named:
            records = enh.find(enhancement)
            if not records:
                known = ", ".join(enh.names()) or "(no enhancement data loaded)"
                print(Fore.YELLOW +
                      f"[equip_enhancement] no enhancement named "
                      f"{enhancement!r}. Known: {known}." + Fore.RESET)
                return False
            if level is not None:
                # Basic shops sell one name at every level 51..100, so the
                # name is a family and level picks the tier out of it.
                narrowed = enh.by_name_level(enhancement, level,
                                             slot=wanted_slot, rarity=rarity)
                if not narrowed:
                    tiers = sorted({r.level for r in records})
                    print(Fore.YELLOW +
                          f"[equip_enhancement] {enhancement!r} has no tier at "
                          f"level {level}{' rarity ' + str(rarity) if rarity is not None else ''} "
                          f"(shop sells levels {tiers[0]}..{tiers[-1]})."
                          + Fore.RESET)
                    return False
                # Keep every tier at this level and let inventory decide:
                # level 100 exists at rarity 5 and 6, and committing to one
                # up front fails when the account only owns the other.
                # `target` stays the name so the match is broad, then the
                # filter below restricts it to exactly these ids.
                records = narrowed
                tier_ids = {r.item_id for r in narrowed}
                tier_by_id = {r.item_id: r for r in narrowed}
        else:
            enh_id = int(enhancement)
            rec = enh.get(enh_id)
            records = [rec] if rec else enh.by_pattern(enh_id)
            if not records:
                # No name for this id -- it came from a shop we never
                # captured.  The id itself is still unique, so match
                # inventory on it directly (this is what the old
                # equip_item_by_by_enhancement(enh_id) did).  Slot stays
                # unknown: pass slot= if the enhancement could span slots.
                target = enh_id
                print(Fore.CYAN +
                      f"[equip_enhancement] EnhID {enh_id} is not in "
                      f"forge_enhancement.jsonl or basic_enhancement.jsonl; "
                      f"matching it by raw id." + Fore.RESET)

        # --- infer the slot when the enhancement implies exactly one ----
        implied = {r.slot for r in records}
        if wanted_slot is None and len(implied) == 1:
            wanted_slot = implied.pop()
        elif wanted_slot is None and len(implied) > 1:
            labels = ", ".join(sorted(enh.SLOT_LABELS.get(s, s)
                                      for s in implied))
            print(Fore.YELLOW +
                  f"[equip_enhancement] {enhancement!r} fits more than one "
                  f"slot ({labels}); pass slot= to choose." + Fore.RESET)
            return False

        # --- warn when the target is a pattern shared by several names ---
        # Only meaningful when the id actually resolved through the pattern
        # table.  An id in neither capture leaves `records` empty and takes
        # the raw-id path above, where there is nothing shared to warn about.
        if records and (isinstance(enhancement, (int,)) or
                        str(enhancement).isdigit()):
            pattern_id = int(enhancement)
            if not enh.get(pattern_id) and not enh.is_pattern_unique(pattern_id):
                labels = ", ".join(sorted({r.name for r in records}))
                print(Fore.YELLOW +
                      f"[equip_enhancement] pattern {pattern_id} is shared by "
                      f"{len(records)} enhancements ({labels}); matching all "
                      f"of them. Prefer the name or an EnhID." + Fore.RESET)

        if not self.bot.player.INVENTORY:
            print(Fore.YELLOW +
                  "[equip_enhancement] inventory is empty, cannot select an "
                  "item. Load it first." + Fore.RESET)
            return False

        items = self.bot.player.get_items_by_enhancement(target,
                                                         slot=wanted_slot)
        if tier_ids is not None:
            # Keep only the tiers this level actually sells.  Among them prefer
            # the highest rarity: at level 100 both cost the same, so the
            # rarity-6 one is simply the better item.
            items = [i for i in items if i.enh_id in tier_ids]
            items.sort(key=lambda i: (
                tier_by_id[i.enh_id].rarity, i.enh_id), reverse=True)
        if not items:
            if enhance_if_missing and await self._socket_enhancement(
                    records, wanted_slot, level, rarity):
                return True
            label = records[0].name if len(records) == 1 else str(enhancement)
            tier = f" (level {level})" if level is not None else ""
            scope = (f" in slot "
                     f"{enh.SLOT_LABELS.get(wanted_slot, wanted_slot)}"
                     if wanted_slot else "")
            owned = sum(1 for i in self.bot.player.INVENTORY
                        if i.enh_id or i.enh_pattern_id)
            want = ""
            if tier_ids:
                want = (f"; shop tiers for this level are "
                        f"{', '.join(str(i) for i in sorted(tier_ids))}")
            print(Fore.YELLOW +
                  f"[equip_enhancement] no owned item carries {label}{tier}"
                  f"{scope} ({owned} enhancements in inventory){want}."
                  + Fore.RESET)
            return False

        if len(items) > 1:
            names = ", ".join(i.item_name for i in items[:4])
            more = "" if len(items) <= 4 else f", +{len(items) - 4} more"
            if tier_ids:
                # Sorted best-first by rarity; say which one won.
                top = items[0]
                print(Fore.CYAN +
                      f"[equip_enhancement] {len(items)} owned items carry "
                      f"this enhancement ({names}{more}); using the "
                      f"highest-rarity one -- {top.item_name} (EnhID "
                      f"{top.enh_id}). Pass rarity= to choose." + Fore.RESET)
            else:
                print(Fore.YELLOW +
                      f"[equip_enhancement] {len(items)} items carry this "
                      f"enhancement ({names}{more}); equipping the first. Pass "
                      f"slot= or name the item directly to choose." + Fore.RESET)

        chosen = items[0]
        label = records[0].name if len(records) == 1 else str(enhancement)
        slot_label = (enh.SLOT_LABELS.get(wanted_slot, wanted_slot)
                      if wanted_slot else "any slot")
        tier = f" level {level}" if level is not None else ""
        print(Fore.CYAN +
              f"[equip_enhancement] equipping {chosen.item_name!r} for "
              f"enhancement {label}{tier} in {slot_label} "
              f"(EnhID {chosen.enh_id})" + Fore.RESET)

        await self.equip_item(chosen.item_name)
        return True

    async def _socket_enhancement(self, records: List,
                                  wanted_slot: Optional[str],
                                  level: Optional[int],
                                  rarity: Optional[int]) -> bool:
        """Socket an enhancement into the item already worn in its slot.

        The fallback behind ``equip_enhancement(..., enhance_if_missing=True)``:
        when no owned item carries the enhancement, pick the enhancement that
        fits the slot and apply it to whatever is equipped there now, so the
        bot runs with the requested enhancement instead of in plain gear.

        Args:
            records (List): Registry rows for the requested enhancement.
            wanted_slot (Optional[str]): ``sES`` code the enhancement fits.
            level (Optional[int]): Tier the caller asked for, when given.
            rarity (Optional[int]): Rarity the caller asked for, when given.

        Returns:
            bool: True when the packet went out, False when there is nothing to
                socket into or the enhancement has no known shop entry.
        """
        from model import enhancement as enh

        if not wanted_slot:
            print(Fore.YELLOW +
                  "[equip_enhancement] cannot socket it: the slot is unknown. "
                  "Pass slot=." + Fore.RESET)
            return False

        equipped = next((i for i in self.bot.player.INVENTORY
                         if i.is_equipped and
                         str(i.s_es or "").lower() == wanted_slot.lower()),
                        None)
        if equipped is None:
            print(Fore.YELLOW +
                  f"[equip_enhancement] nothing is equipped in "
                  f"{enh.SLOT_LABELS.get(wanted_slot, wanted_slot)}, so there "
                  f"is no item to socket the enhancement into." + Fore.RESET)
            return False

        # Only a captured shop entry can be applied: the packet names the shop
        # the enhancement is bought from.
        candidates = [r for r in records
                      if r.slot == wanted_slot and r.shop_id]
        # ``bUpg`` tiers are member/LEGEND only (the registry says so): the
        # server refuses them on a non-member account without an error, so a
        # non-member has to be given the regular sibling of the same name.
        # Picking the level-100 R6 instead is what made a helm "applied" and
        # left it unchanged.
        if not bool(getattr(self.bot.player, "is_member", False)):
            regular = [r for r in candidates if not r.is_upgrade]
            if regular:
                candidates = regular
        if level is not None:
            candidates = [r for r in candidates if r.level == level] or candidates
        if rarity is not None:
            candidates = [r for r in candidates if r.rarity == rarity] or candidates
        if not candidates:
            print(Fore.YELLOW +
                  "[equip_enhancement] this enhancement has no known shop "
                  "entry, so it cannot be applied." + Fore.RESET)
            return False

        # An item can only take a tier it is high enough for; when its level is
        # known, stay at or under it and take the best of that set.
        fit = [r for r in candidates
               if not equipped.level or r.level <= equipped.level]
        rec = max(fit or candidates, key=lambda r: (r.rarity, r.level, r.item_id))

        # A forge enhancement is locked behind its quest line and the server
        # applies nothing while it is locked.  The reference checks this first
        # (``CoreAdvanced.uValiance`` is "quest 8741 completed"), so it is
        # checked here too -- otherwise a run says "socketed" and nothing
        # changes.
        forge_map = None
        if rec.source == "forge":
            from bot import core_advanced as adv
            tables = {"Weapon": adv.WEAPON_UNLOCK, "ba": adv.CAPE_UNLOCK,
                      "he": adv.HELM_UNLOCK}
            key = (rec.name.replace(" ", "").replace("'", "")
                   .replace("_", "").lower())
            flag = next((f for special, f in tables.get(wanted_slot, {}).items()
                         if special.replace("_", "").lower() == key), None)
            if flag and not await adv.enhancement_unlocked(self, flag):
                quests = adv.UNLOCKS[flag][0]
                print(Fore.YELLOW +
                      f"[equip_enhancement] {rec.name} is not unlocked yet "
                      f"(quest {'/'.join(str(q) for q in quests)}); cannot "
                      f"socket it into {equipped.item_name!r}." + Fore.RESET)
                return False
            forge_map = adv.FORGE_MAP

        print(Fore.CYAN +
              f"[equip_enhancement] no owned item carries this enhancement; "
              f"socketing {rec.name} R{rec.rarity} (lvl {rec.level}, item "
              f"{rec.item_id}, shop {rec.shop_id}) into "
              f"{equipped.item_name!r}" + Fore.RESET)

        # The reference enhances from an *open* shop: it joins the shop's map
        # and loads it before the packet, and the server applies nothing for a
        # shop it did not just serve.  Sending the packet alone looked like it
        # worked and changed nothing.
        if forge_map and self.is_not_in_map(forge_map):
            await self.join_map(forge_map)
        if not await self.ensure_load_shop(rec.shop_id):
            print(Fore.YELLOW +
                  f"[equip_enhancement] shop {rec.shop_id} did not load; not "
                  f"sending the enhancement." + Fore.RESET)
            return False
        before = int(getattr(equipped, "enh_id", 0) or 0)
        await self.enhance_item(equipped.item_id, rec.item_id, rec.shop_id)
        # Best-effort check of what the server did with the packet.  The model
        # only refreshes its items when the server sends an inventory, so an
        # unchanged id means "cannot confirm", not necessarily "refused"; the
        # caller logs the difference instead of claiming it was applied.
        after = int(getattr(equipped, "enh_id", 0) or 0)
        self.last_enhancement_verified = bool(
            after == int(rec.item_id) and after != before)
        return True

    def add_drop(self, itemName: Union[str, List[str]]) -> None:
        """Add items to the drop whitelist handled by the bot.

        Args:
            itemName (Union[str, List[str]]): Single name or list of names to whitelist.

        Returns:
            None: Extends the whitelist in place.
        """
        if isinstance(itemName, str):
            itemName = [itemName]

        for item in itemName:
            if item not in self.bot.items_drop_whitelist:
                self.bot.items_drop_whitelist.append(item)

    def remove_drop(self, itemName: Union[str, List[str]]) -> None:
        """Take items back off the drop whitelist.

        The counterpart of :meth:`add_drop`, and the port of the reference
        bot's ``Bot.Drops.Remove``.  Used after a farm whose by-products should
        stop being auto-picked.

        Args:
            itemName (Union[str, List[str]]): Single name or list of names.

        Returns:
            None: Shortens the whitelist in place.
        """
        if isinstance(itemName, str):
            itemName = [itemName]

        for item in itemName:
            if item in self.bot.items_drop_whitelist:
                self.bot.items_drop_whitelist.remove(item)

    @check_alive
    async def get_map_item(self, map_item_id: int, qty: int = 1, item_name: Optional[str] = None) -> None:
        """Collect a map item until target quantity is reached.

        Args:
            map_item_id (int): Map item identifier to pick up.
            qty (int): Target quantity to collect.
            item_name (str, optional): Expected temp item name to verify quantity.
        """
        if item_name:
            attempts = 0
            while self.is_still_connected() and not self.is_in_inventory(item_name, qty, isTemp=True) and attempts < qty * 3 + 6:
                self.bot.write_message(f"%xt%zm%getMapItem%{self.bot.areaId}%{map_item_id}%")
                await asyncio.sleep(1.2)
                attempts += 1
            return

        initial_counts = {item.item_id: item.qty for item in self.bot.player.TEMPINVENTORY}
        detected_item_name = None
        attempts = 0
        max_attempts = qty * 3 + 6

        while self.is_still_connected() and attempts < max_attempts:
            if detected_item_name and self.is_in_inventory(detected_item_name, qty, isTemp=True):
                break

            self.bot.write_message(f"%xt%zm%getMapItem%{self.bot.areaId}%{map_item_id}%")
            await asyncio.sleep(1.2)
            attempts += 1

            if not detected_item_name:
                for item in self.bot.player.TEMPINVENTORY:
                    old_qty = initial_counts.get(item.item_id, 0)
                    if item.qty > old_qty:
                        detected_item_name = item.item_name
                        break

            if detected_item_name and self.is_in_inventory(detected_item_name, qty, isTemp=True):
                break

            # One send per item is not enough: qty=1 used to give up after a
            # single packet, so a reply slower than the 1.2 s sleep lost the
            # pickup and the quest turned in short.
            if attempts >= max(3, qty) and not detected_item_name:
                break

    @check_alive
    async def load_shop(self, shop_id: int) -> None:
        """Request shop data from the server and wait for the response.

        Args:
            shop_id (int): Identifier of the shop to load.

        Returns:
            None: Awaits for a short delay to let the data load.
        """
        msg = f"%xt%zm%loadShop%{self.bot.areaId}%{shop_id}%"
        self.bot.write_message(msg)
        await self.sleep(1000)

    @check_alive
    def get_loaded_shop(self, shop_id: int) -> Optional[Shop]:
        """Return a loaded shop instance when available.

        Args:
            shop_id (int): Identifier of the shop to look up.

        Returns:
            Shop | None: Cached shop instance, or None if it has not been loaded.
        """
        for loaded_shop in self.bot.loaded_shop_datas:
            if str(loaded_shop.shop_id) == str(shop_id): 
                return loaded_shop
        return None

    @check_alive
    async def sell_item(self, item_name: str, qty: int = 1) -> None:
        """Sell an item from the inventory.

        Args:
            item_name (str): Name of the item to sell.
            qty (int): Quantity to sell in a single transaction.

        """
        # %xt%zm%sellItem%374121%87406%1%950679343%
        item = self.bot.player.get_item_inventory(item_name)
        if item:
            self.bot.debug(f"Selling {qty}x {item_name}...")
            self.bot.write_message(f"%xt%zm%sellItem%{self.bot.areaId}%{item.item_id}%{qty}%{item.char_item_id}%")
            await self.sleep(500)

    @check_alive
    async def buy_item(self, shop_id: int, item_name: str, qty: int = 1,
                       shop_item_id: int = 0) -> None:
        """Buy an item, loading the shop if it is not cached.

        Args:
            shop_id (int): Identifier of the shop containing the item.
            item_name (str): Name of the item to purchase.
            qty (int): Quantity to purchase in a single request.
            shop_item_id (int): Which entry to buy when the shop carries the
                same name more than once, which merge shops do -- it is the only
                thing that tells those entries apart.  ``0`` takes the first
                match, as before.

        Returns:
            None: Sends the buy packet once the shop data is available.
        """
        print(f"buying {qty} {item_name}")
        shop: Optional[Shop] = None
        for loaded_shop in self.bot.loaded_shop_datas:
            if str(loaded_shop.shop_id) == str(shop_id):
                shop = loaded_shop
                break
        if shop:
            for shop_item in shop.items:
                if shop_item.item_name.lower() != item_name.lower():
                    continue
                if shop_item_id and str(shop_item.shop_item_id) != str(shop_item_id):
                    continue
                packet = f"%xt%zm%buyItem%{self.bot.areaId}%{shop_item.item_id}%{shop.shop_id}%{shop_item.shop_item_id}%{qty}%"
                self.bot.write_message(packet)
                await asyncio.sleep(1)
                break
        else:
            packet = f"%xt%zm%loadShop%{self.bot.areaId}%{shop_id}%"
            self.bot.write_message(packet)
            await asyncio.sleep(1)
            # await self.buy_item(shop_id, item_name, qty)

    @check_alive
    async def ensure_load_shop(self, shop_id: int) -> bool:
        """Keep loading a shop until it is present in the cache, bounded.

        Args:
            shop_id (int): Identifier of the shop to ensure.

        Returns:
            bool: True once the shop is cached.  False when the client dropped
            or the shop never arrived within
            :data:`SHOP_LOAD_MAX_ATTEMPTS` tries -- reported, because a caller
            that goes on to buy would otherwise look like it had.
        """
        await self.leave_combat()
        attempts = 0
        while self.is_still_connected():
            for loaded_shop in self.bot.loaded_shop_datas:
                if str(loaded_shop.shop_id) == str(shop_id):
                    print("loaded_Shop", loaded_shop.shop_id)
                    return True
            attempts += 1
            if attempts > self.SHOP_LOAD_MAX_ATTEMPTS:
                print(Fore.YELLOW + f"[shop] {shop_id} never loaded after "
                      f"{self.SHOP_LOAD_MAX_ATTEMPTS} tries." + Fore.RESET)
                return False
            packet = f"%xt%zm%loadShop%{self.bot.areaId}%{shop_id}%"
            self.bot.write_message(packet)
            await asyncio.sleep(1)
        return False

    def wait_count_player(self, player_count: int) -> bool:
        """Check if the current map has at least the requested player count."""
        return len(self.bot.user_ids) >= player_count

    def wait_count_player_in_cell(self, cell: str, player_count: int) -> bool:
        """Check if a cell hosts at least the requested number of players."""
        count = 0
        cell = cell.lower()
        for player in self.bot.player_in_area:
            print(player.str_username, player.str_frame, cell)
            if player.str_frame.lower() == cell:
                count += 1

        if self.bot.player.CELL.lower() == cell:
            count += 1
        return count >= player_count

    def get_player_in_map(self, name: str) -> Optional[PlayerArea]:
        """Return the area record for a player in the current map, if present."""
        for player in self.bot.player_in_area:
            if player.str_username.lower() == name.lower():
                return player
        return None

    def is_player_in_cell(self, name: str, cell: str) -> bool:
        """Return True when a named player is currently in the given cell."""
        player = self.get_player_in_map(name)
        if player and player.str_frame and player.str_frame.lower() == cell.lower():
            return True
        return False

    @check_alive
    async def goto_player(self, player_name: str) -> None:
        """Jump to another player on the current server.

        Args:
            player_name (str): Target player name to follow.
        """
        player_in_map = self.get_player_in_map(player_name)
        if player_in_map:
            self.bot.jump_cell(player_in_map.str_frame, player_in_map.str_pad)
        else:
            await self.bot.ensure_leave_from_combat(always=True)
            self.bot.write_message(f"%xt%zm%cmd%1%goto%{player_name}%")
            await self.sleep(1000)

    @check_alive
    async def join_house(self, houseName: str, safeLeave: bool = True) -> None:
        """Join a player house while optionally leaving combat safely.

        Args:
            houseName (str): Name of the house to join.
            safeLeave (bool): Leave combat via spawn before issuing the join request.
        """
        self.stop_aggro()
        if self.bot.strMapName.lower() == houseName.lower():
            return
        self.bot.is_joining_map = True
        await self.leave_combat(safeLeave)
        msg = f"%xt%zm%house%1%{houseName}%"
        self.bot.write_message(msg)

    @check_alive
    async def join_map(self, mapName: str, roomNumber: Optional[int] = None, safeLeave: bool = True) -> None:
        """Join a map instance, picking the appropriate room.

        Args:
            mapName (str): Map identifier to join.
            roomNumber (int | None): Specific room number to target when provided.
            safeLeave (bool): Leave combat before transferring maps.

        Returns:
            None: Records join state and sends the transfer packet.
        """
        self.check_stop()
        self.stop_aggro()
        if self.bot.strMapName.lower() == mapName.lower():
            return
        self.bot.is_joining_map = True
        await self.leave_combat(safeLeave)

        if roomNumber != None:
            msg = f"%xt%zm%cmd%1%tfer%{self.bot.player.USER}%{mapName}-{roomNumber}%"
        elif self.bot.roomNumber != None:
            msg = f"%xt%zm%cmd%1%tfer%{self.bot.player.USER}%{mapName}-{self.bot.roomNumber}%"
        else:
            msg = f"%xt%zm%cmd%1%tfer%{self.bot.player.USER}%{mapName}%"
        self.bot.write_message(msg)
        if await self.wait_for_map(mapName):
            return

        # The area never arrived.  Sending the transfer again is what earns
        # "Cannot join a room you are already in" -- and, if the first one lands
        # afterwards, a stale map name that no retry can repair.  So the retry
        # belongs to the caller's own loop; all that is left here is to stop
        # leaving the in-flight flag set, and to say what happened.
        self.bot.is_joining_map = False
        self.bot.log(f"[join] {mapName} did not confirm; still in "
                     f"{self.bot.strMapName}, retrying.")

    async def wait_for_map(self, mapName: str,
                           timeout_ms: Optional[int] = None) -> bool:
        """Wait until the client reports being in ``mapName``, bounded.

        The transfer packet alone is not the join.  The map name this class
        compares against comes from the ``moveToArea`` packet, which lands after
        the server's "You joined" line -- so a caller that loops on
        ``is_not_in_map`` (every farm in ``bot/`` does) used to send the
        transfer a second time and collect "Cannot join a room you are already
        in" for its trouble.  Waiting here means one transfer per map change.

        ``timeout_ms`` is a *soft* bound.  While the server has not answered the
        transfer at all -- ``is_joining_map`` is set until "You joined" arrives
        -- the join is in flight, not lost, and giving up there is exactly what
        made the callers re-send: a big map (``/trunk`` is one) can take well
        over ten seconds, and the second packet is then refused while the first
        one lands, leaving a map name the client never corrects.  So the wait
        continues while the transfer is unanswered and stops at three times the
        bound whatever happens.

        Args:
            mapName (str): Map the caller expects to end up in.
            timeout_ms (int | None): Soft bound in ms; defaults to
                :data:`MAP_JOIN_TIMEOUT_MS`.

        Returns:
            bool: True when the map changed, False on timeout or a dropped
            connection -- the caller's own loop then retries.
        """
        if timeout_ms is None:
            timeout_ms = self.MAP_JOIN_TIMEOUT_MS
        start = time.monotonic()
        soft = start + timeout_ms / 1000
        hard = start + 3 * timeout_ms / 1000
        while (self.is_still_connected() and self.is_not_in_map(mapName)
               and time.monotonic() < hard):
            if (time.monotonic() >= soft
                    and not getattr(self.bot, "is_joining_map", False)):
                break
            await asyncio.sleep(0.05)
        return self.is_in_map(mapName)

    def is_not_in_map(self, mapName: str) -> bool:
        """Return True when the player is not currently in the given map.

        Args:
            mapName (str): Map identifier to compare.

        Returns:
            bool: True when the current map differs from ``mapName``.
        """
        return mapName.lower() != self.bot.strMapName.lower()
    
    def is_in_map(self, mapName: str) -> bool:
        """Return True when the player is currently in the given map.
        
        Args:
            mapName (str): Map identifier to compare.
            
        Returns:
            bool: True when the current map matches ``mapName``.
        """
        return mapName.lower() == self.bot.strMapName.lower()

    @check_alive
    async def jump_cell(self, cell: str, pad: str) -> None:
        """Jump to a specific cell and pad if not already positioned there.

        Args:
            cell (str): Cell name to move to.
            pad (str): Pad identifier within the cell.

        Returns:
            None: Executes a jump command and waits briefly for sync.
        """
        if str(self.bot.player.CELL or "").lower() != str(cell or "").lower() or str(self.bot.player.PAD or "").lower() != str(pad or "").lower():
            self.bot.jump_cell(cell, pad)
            #print(f"jump cell: {cell} {pad}")
            await asyncio.sleep(1)

    def is_not_in_cell(self, cell: str) -> bool:
        """Check whether the player is standing in a different cell.

        Args:
            cell (str): Cell name to compare with the current position.

        Returns:
            bool: True when the active cell does not match ``cell``.
        """
        return str(self.bot.player.CELL or "").lower() != str(cell or "").lower()

    @check_alive
    async def walk_to(self, X: int, Y: int, speed: int = 8) -> None:
        """Walk to a coordinate within the current map.

        Args:
            X (int): Target X coordinate.
            Y (int): Target Y coordinate.
            speed (int): Movement speed for the walk animation."""
        await self.bot.walk_to(X, Y, speed)
        await self.sleep(200)

    def start_aggro_by_cell(self, cells: list[str], delay_ms : int = 500) -> None:
        """Start aggroing every monster found in the provided cells.

        Args:
            cells (list[str]): Cell names to scan for monsters.
            delay_ms (int): Delay between aggro commands in milliseconds.

        Returns:
            None: Delegates to start_aggro when monsters are present.
        """
        mons_id: list[str] = []
        for monster in self.bot.monsters:
            if monster.frame in cells:
                mons_id.append(str(monster.mon_map_id))

        if len(mons_id) == 0:
            return

        self.start_aggro(mons_id, delay_ms)

    def start_aggro(self, mons_id: list[str], delay_ms: int = 500) -> None:
        """Enable the aggro handler for the supplied monster identifiers.

        One handler task, ever.  ``can_we_aggro`` is asked once per farm-loop
        pass, and this used to create a task on every call: the old tasks saw the
        flag the new call had just set, so they kept running too, and after a few
        minutes a farm had dozens of tasks each sending ``aggroMon`` twice a
        second -- which is what the server answered with "Please slow down" and
        then a disconnect.

        Args:
            mons_id (list[str]): Monster identifiers to keep aggroed.
            delay_ms (int): Delay between aggro ticks in milliseconds.

        Returns:
            None: Updates the bot state and starts the aggro task when needed.
        """
        # A floor, so a caller passing 0 cannot turn the tick into a busy loop.
        delay_ms = max(100, int(delay_ms))
        same_work = (self.bot.is_aggro_handler_task_running
                     and self.bot.aggro_mons_id == mons_id
                     and self.bot.aggro_delay_ms == delay_ms)
        if same_work and self.bot.aggro_task is not None \
                and not self.bot.aggro_task.done():
            return                      # already aggroing exactly this
        self.bot.is_aggro_handler_task_running = True
        self.bot.aggro_mons_id = list(mons_id)
        self.bot.aggro_delay_ms = delay_ms
        self.bot.run_aggro_hadler_task()

    def stop_aggro(self) -> None:
        """Stop the aggro handler and clear tracked monsters.

        Idempotent and quiet: it is called on every map change (and by every
        farm that shares a cell), so anything noisy here is a log flood, and
        anything that restarts a task here is a second handler.

        Returns:
            None: Clears aggro state without returning a value.
        """
        self.bot.is_aggro_handler_task_running = False
        self.bot.aggro_mons_id = []

    @check_alive
    async def leave_combat(self, safeLeave: bool = True) -> None:
        """Leave combat and optionally jump back to spawn.

        Args:
            safeLeave (bool): Jump to the Enter/Spawn cell after leaving combat when True.

        Returns:
            None: Always returns None; the bot actions run asynchronously.
        """
        await self.bot.ensure_leave_from_combat(always=True)
        if safeLeave:
            await self.jump_cell("Enter", "Spawn")

    @check_alive
    async def jump_to_monster(self, monsterName: str, byMostMonster: bool = True, byAliveMonster: bool = False) -> None:
        """Jump to the cell that currently hosts the requested monster.

        Args:
            monsterName (str): Display name, comma-separated names, or ``id.X`` identifier for the monster.
            byMostMonster (bool): Prefer the cell with the highest monster population when True.
            byAliveMonster (bool): Prefer a cell that still has the monster alive when True.

        Returns:
            None: The coroutine adjusts player position and exits.
        """
        # Wait briefly if map transfer is in progress or monster definitions haven't loaded yet
        for _ in range(15):
            if not self.bot.is_joining_map and self.bot.monsters:
                break
            await asyncio.sleep(0.2)

        if not self.bot.monsters:
            return

        targets = [t.strip().lower() for t in str(monsterName or "*").split(',') if t.strip()]
        if not targets:
            targets = ["*"]

        def _is_match(mon: Monster) -> bool:
            if not mon.frame:
                return False
            if "*" in targets:
                return True
            m_name = (mon.mon_name or "").lower()
            m_id = str(mon.mon_map_id)
            for t in targets:
                if t.startswith("id.") and t.split(".")[1] == m_id:
                    return True
                if t == m_id or t == m_name:
                    return True
            return False

        matching_monsters = [m for m in self.bot.monsters if _is_match(m)]
        if not matching_monsters:
            # Silence here is what left a bot standing at a map's spawn: the
            # caller keeps casting at nothing and nothing ever says why.
            known = ", ".join(sorted({(m.mon_name or "?")
                                      for m in self.bot.monsters})) or "(list empty)"
            self.bot.log(f"[move] {monsterName} is not in "
                         f"{self.bot.strMapName}'s monster list (known: {known}"
                         f"{' (stale)' if self.bot.monsters_stale else ''}); "
                         f"staying at {self.bot.player.CELL}")
            return

        player_cell = str(self.bot.player.CELL or "").lower()
        current_cell_monsters = [m for m in matching_monsters if str(m.frame or "").lower() == player_cell]
        current_cell_alive = [m for m in current_cell_monsters if m.is_alive and m.current_hp > 0]

        # Case 1: If searching for alive monsters and an alive monster is already in our cell, stay.
        if byAliveMonster and current_cell_alive:
            return

        # Case 2: If alive monster preferred and there are alive monsters in other cells, pick the best one.
        target_cell = None
        if byAliveMonster:
            alive_other = [m for m in matching_monsters if m.is_alive and m.current_hp > 0 and str(m.frame or "").lower() != player_cell]
            if alive_other:
                cell_counts = {}
                for m in alive_other:
                    cell_counts[m.frame] = cell_counts.get(m.frame, 0) + 1
                target_cell = max(cell_counts, key=cell_counts.get)

        # Case 3: If target_cell not determined yet (or not byAliveMonster):
        if not target_cell:
            if current_cell_monsters and not byMostMonster:
                return

            cell_counts = {}
            for m in matching_monsters:
                cell_counts[m.frame] = cell_counts.get(m.frame, 0) + 1

            if cell_counts:
                best_cell = max(cell_counts, key=cell_counts.get)
                if str(best_cell).lower() == player_cell:
                    return
                target_cell = best_cell

        if not target_cell:
            return

        if str(target_cell).lower() == player_cell:
            return

        self.bot.jump_cell(target_cell, "Left")
        await asyncio.sleep(1)

    def choose_best_cell(self, monster: str) -> Optional[str]:
        """Cell holding the most of ``monster`` (the reference bot's ``ChooseBestCell``).

        Args:
            monster (str): Display name or ``id.X`` identifier.

        Returns:
            Optional[str]: Cell name, or ``None`` when ``monster`` is not in
            the map at all.

        Note:
            the reference bot returns a cell/pad pair.  The map payload only ranks cells, so
            no pad is chosen here -- ``jump_to_monster`` is usually the better
            call, because it picks the best cell and jumps to it in one go.
        """
        return self.bot.find_best_cell(monster, byMostMonster=True,
                                       byAliveMonster=False)

    @check_alive
    async def wait_use_skill(self, index: int, target_monsters: str = "*") -> None:
        """Wait until a skill is ready before casting it.

        Args:
            index (int): Skill slot to trigger.
            target_monsters (str): Comma-separated monster names or ``id.X`` identifiers to focus.

        Returns:
            None: The coroutine finishes once the skill has been used.
        """
        while self.is_still_connected() and not self.bot.player.canUseSkill(int(index)):
            await self.sleep(100)
        if not self.is_still_connected():
            return
        await self.use_skill(index, target_monsters)

    def check_is_skill_safe(self, skill: int) -> bool:
        """Return whether a skill is safe to use at the current HP threshold.

        Args:
            skill (int): Skill slot that is about to be executed.

        Returns:
            bool: True when the skill can be used safely for the equipped class.
        """
        
        conditions = {
            "void highlord": {
                "hp_threshold": 50, 
                "skills_to_check": [1, 3],
                "condition": lambda hp, threshold: hp > threshold
            },
            "scarlet sorceress": {
                "hp_threshold": 50,
                "skills_to_check": [1, 4],
                "condition": lambda hp, threshold: hp > threshold
            },
            "dragon of time": {
                "hp_threshold": 40,
                "skills_to_check": [1, 3],
                "condition": lambda hp, threshold: hp > threshold
            },
            "healer": {
                "hp_threshold": 70,
                "skills_to_check": [2],
                "condition": lambda hp, threshold: hp < threshold
            },
            # "archpaladin": {
            #     "hp_threshold": 70,
            #     "skills_to_check": [2],
            #     "condition": lambda hp, threshold: hp < threshold
            # },
        }

        equipped_class = self.bot.player.get_equipped_item(ItemType.CLASS)
        
        if equipped_class:
            class_name = equipped_class.item_name.lower()
            
            if class_name in conditions:
                condition_data = conditions[class_name]
                
                if skill in condition_data["skills_to_check"]:
                    current_hp_pct = (self.bot.player.CURRENT_HP / self.bot.player.MAX_HP) * 100
                    return condition_data["condition"](current_hp_pct, condition_data["hp_threshold"])
        return True

    @check_alive
    async def use_skill(self,  
                        index: int = 0, 
                        target_monsters: str = "*", 
                        hunt: bool = False, 
                        skill_mode: SkillMode = SkillMode.ALL,
                        reload_delay: int = MIN_SKILL_GAP_MS,
                        *,
                        buff_only: bool = False,
        ) -> bool:
        """Execute a skill with optional hunting, targeting, and cooldown handling.

        Args:
            index (int): Skill slot that should be triggered. ``5`` is the
                scroll/potion slot: call ``equip_scroll(...)`` once first so
                ``bot.scroll_id`` is set, then ``use_skill(5, ...)``. There is
                no per-call scroll id -- the equipped scroll is the scroll. A
                hostile-targeted scroll goes out as ``i1>m:<monster>``; a
                self/friendly one uses the item packet
                ``i1>p:<charId>%<itemId>%``.
            target_monsters (str): Target filter, ``*`` for any or comma-separated list.
            hunt (bool): When True, jump to the monster before casting.
            skill_mode (SkillType): Defines which types of skills (buff, attack, all, none) can be used.
            reload_delay (int): Pacing floor in milliseconds before another
                slot 1-5 may fire after the previous slot 1-5 packet. Those
                slots share one server-side action cooldown (measured ~1 s),
                so they must also share one timestamp. Slot 0 is independent:
                it ignores ``reload_delay`` and uses its own timestamp plus
                AUTO_ATTACK_MIN_GAP_MS, with only MIN_ACTION_GAP_MS guarding
                the server's same-tick drop between the two tracks.
            buff_only (bool): Shorthand for ``skill_mode=SkillMode.BUFF_ONLY``.
                When True it wins over ``skill_mode``.

        Keyword-only after ``reload_delay``:
            ``buff_only`` is keyword-only, so no positional caller -- existing
            or new -- can shift into it. ``scroll_id`` used to sit here too and
            has been removed: every caller passes ``index == 5`` and lets the
            scroll come from ``bot.scroll_id``.

        Returns:
            bool: True if the skill was successfully executed, False otherwise.
        """
        if buff_only:
            skill_mode = SkillMode.BUFF_ONLY
        if skill_mode == SkillMode.NONE:
            return False
        index = int(index)
        if not self.bot.player.canUseSkill(index) or not self.check_is_skill_safe(index):
            return False

        skill = self.bot.player.SKILLS[index]
        self.bot.skillAnim = skill.get("anim", None)
        # skill.max_targets coerces the payload's `tgtMax: null` (which the
        # item/scroll slot sends) to 1 instead of raising int(None).
        max_target = skill.max_targets
        # Which pacing track governs this slot -- see the class constants for
        # why slot 0 (auto-attack) is independent from slots 1-5.
        auto_attack = index == 0
        gap_ms = self.AUTO_ATTACK_MIN_GAP_MS if auto_attack else reload_delay

        packet_sent = False

        if skill.target == "h" and skill_mode in (SkillMode.ALL, SkillMode.ATTACK_ONLY): 
            priority_monsters_id = []
            if hunt and len(target_monsters.split(",")) == 1 and target_monsters != "*":
                await self.jump_to_monster(target_monsters, byAliveMonster=True)
            player_cell = str(self.bot.player.CELL or "").lower()
            cell_monsters_id = [mon.mon_map_id for mon in self.bot.monsters if str(mon.frame or "").lower() == player_cell and mon.is_alive and mon.current_hp > 0]
            cell_monsters = [mon for mon in self.bot.monsters if str(mon.frame or "").lower() == player_cell and mon.is_alive and mon.current_hp > 0]
            final_ids = []
            if target_monsters != "*":
                # Mapping priority_monsters_id
                target_ids = []
                target_names = []
                for target_monster in target_monsters.split(','):
                    if target_monster.startswith('id.'):
                        target_ids.append(target_monster.split('.')[1])
                    else:
                        target_names.append(target_monster.lower())

                # Step 1: build a map of alive monsters in current cell
                alive_monsters = {mon.mon_map_id: mon for mon in self.bot.monsters if str(mon.frame or "").lower() == player_cell and mon.is_alive and mon.current_hp > 0}

                priority_monsters_id = []

                # Step 2: follow *input* order strictly
                for target in target_monsters.split(','):
                    if target.startswith("id."):
                        mon_id = target.split(".")[1]
                        if mon_id in alive_monsters:
                            priority_monsters_id.append(mon_id)
                    else:
                        name = target.lower()
                        for mon in self.bot.monsters:
                            if str(mon.frame or "").lower() == player_cell and mon.is_alive and mon.current_hp > 0 and mon.mon_name.lower() == name:
                                priority_monsters_id.append(mon.mon_map_id)

                # Step 3: merge into cell_monsters_id (dedup, keep priority first)
                final_ids = []
                seen = set()

                # First: priority in order
                for mon_id in priority_monsters_id:
                    if mon_id not in seen:
                        final_ids.append(mon_id)
                        seen.add(mon_id)

                # Then: the rest
                for mon_id in cell_monsters_id:
                    if mon_id not in seen:
                        final_ids.append(mon_id)
                        seen.add(mon_id)

            else:
                cell_monsters.sort(key=lambda m: m.current_hp)
                final_ids = [mon.mon_map_id for mon in cell_monsters]
            
            if not final_ids:
                return False

            await self._pace_skill_cast(gap_ms, auto_attack=auto_attack)
            if index == 5:
                # The scroll id comes from bot.scroll_id, set by equip_scroll().
                self.bot.use_scroll(final_ids, max_target)
            if index < 5:
                self.bot.use_skill_to_monster("a" if index == 0 else index, final_ids, max_target)
            packet_sent = True
        
        if skill_mode in (SkillMode.ALL, SkillMode.BUFF_ONLY):
            # Slot 5 with something equipped in the potion slot *is* that item,
            # not a class skill: the client sends
            # ``i1>p:<charId>%<itemId>%`` and the server answers with the item's
            # aura and consumes one (the Vigil in CoreAOR is exactly this).
            # Sending ``a5>p:<charId>`` there casts nothing.  With no item
            # equipped the slot keeps the old class-skill packet.
            item_slot = index == 5 and bool(self.bot.scroll_id)
            if skill.target == "f":
                await self._pace_skill_cast(gap_ms, auto_attack=auto_attack)
                if item_slot:
                    self.bot.use_potion(self.bot.scroll_id)
                else:
                    self.bot.use_skill_to_player(index, max_target)
                packet_sent = True
            if skill.target == "s":
                await self._pace_skill_cast(gap_ms, auto_attack=auto_attack)
                if item_slot:
                    self.bot.use_potion(self.bot.scroll_id)
                else:
                    self.bot.use_skill_to_myself(index)
                packet_sent = True

        if not packet_sent:
            # skill_mode filtered this slot out, so nothing went on the wire.
            # Previously this still armed the cooldown and returned True, which
            # locked a slot for a full cooldown without ever casting it.
            return False

        # Arm the cooldown at the moment the packet goes out. The 200 ms the old
        # code spent sleeping here is now the explicit start_delay_ms inside
        # updateNextUse, so server-side timing is unchanged but this coroutine
        # returns immediately and the scheduler can line up the next cast.
        self._mark_skill_cast(auto_attack=auto_attack)
        self.bot.player.updateNextUse(index, start_delay_ms=self.CD_START_DELAY_MS)
        return True

    def _now_ms(self) -> int:
        """Wall-clock milliseconds, the unit the pacing timestamps use."""
        return int(round(datetime.now().timestamp() * 1000))

    def _pacing_state(self, *, auto_attack: bool) -> tuple[int, int]:
        """Return ``(last_cast_ms, backoff_ms)`` for one server track.

        Slot 0 is deliberately isolated: it has its own timestamp and the
        server's "slow down" backoff only belongs to the shared slots 1-5
        track (a rejected main skill must not slow the auto-attack down).
        """
        if auto_attack:
            return getattr(self, "last_auto_attack_cast_ms", 0), 0
        return (self.last_skill_cast_ms,
                max(0, getattr(self.bot, "spam_backoff_ms", 0)))

    def _pacing_wait_ms(self, min_gap_ms: int, *, auto_attack: bool) -> int:
        """How long the given track must still wait before sending."""
        now = self._now_ms()
        last, backoff = self._pacing_state(auto_attack=auto_attack)
        track = max(0, min_gap_ms + backoff - (now - last))
        other = (self.last_skill_cast_ms if auto_attack
                 else getattr(self, "last_auto_attack_cast_ms", 0))
        cross = max(0, self.MIN_ACTION_GAP_MS - (now - other))
        return max(track, cross)

    def skill_pacing_wait_ms(self, index: int,
                             reload_delay: int = MIN_SKILL_GAP_MS) -> int:
        """Pacing wait for ``index`` on its own track, without sleeping.

        ``use_next_skill`` uses this to avoid sleeping through an
        auto-attack that is about to come off cooldown.
        """
        auto_attack = int(index) == 0
        gap = self.AUTO_ATTACK_MIN_GAP_MS if auto_attack else reload_delay
        return self._pacing_wait_ms(gap, auto_attack=auto_attack)

    async def _pace_skill_cast(self, min_gap_ms: int, *,
                               auto_attack: bool = False) -> None:
        """Hold the loop until ``min_gap_ms`` elapsed on the chosen track.

        This is a *floor*, not a fixed delay: if the last cast on that track
        was already long ago the coroutine returns immediately. The server's
        backoff (``Bot.spam_backoff_ms``) is added on top of the slots 1-5
        track so a "slow down" warning actually slows the bot down -- the old
        ``skill_delay_ms`` counter was incremented but never read by anything,
        so it never could. Slot 0 never receives that backoff.
        """
        wait = self._pacing_wait_ms(min_gap_ms, auto_attack=auto_attack)
        if wait > 0:
            await self.sleep(wait)

    def _mark_skill_cast(self, *, auto_attack: bool = False) -> None:
        """Record the moment the most recent packet went out on one track."""
        now = self._now_ms()
        if auto_attack:
            self.last_auto_attack_cast_ms = now
        else:
            self.last_skill_cast_ms = now

    @check_alive
    async def use_next_skill(self,
                             skill_list: list[int],
                             target_monsters: str = "*",
                             hunt: bool = False,
                             skill_mode: SkillMode = SkillMode.ALL,
                             reload_delay: int = MIN_SKILL_GAP_MS) -> bool:
        """Cast whichever listed skill is ready, instead of round-robining.

        Slots 1-5 are scheduled against their own cooldowns plus the shared
        ~1 s server action cooldown. Slot 0 is scheduled separately: when it is
        in ``skill_list`` and off cooldown it is sent immediately, even while
        every main skill is still ready, because the server keeps its own
        cooldown separate from the main skill cooldown.

        The scheduler also avoids sleeping through an imminent auto-attack:
        if a main skill is ready but the shared pacing floor has not elapsed
        yet, and slot 0 comes off cooldown sooner, it sleeps only until the
        auto-attack is due and returns False so the caller's next iteration
        sends it.

        Args:
            skill_list (list[int]): Candidate slots. Duplicates such as the
                ``[0,1,2,0,3,4]`` rotation are collapsed on the way in.

        Returns:
            bool: True only when a packet was actually sent.
        """
        slots = list(dict.fromkeys(skill_list))
        if not slots:
            await self.sleep(100)
            return False

        auto_attack = 0 in slots
        main_slots = [slot for slot in slots if slot != 0]

        aa_wait: Optional[float] = None
        if auto_attack and self.check_is_skill_safe(0):
            aa_wait = self.bot.player.skill_ready_in_ms(0)
            if aa_wait <= 0:
                if await self.use_skill(0, target_monsters, hunt, skill_mode,
                                        reload_delay):
                    return True

        ready_main: list[int] = []
        soonest_main_cd: Optional[float] = None
        for slot in main_slots:
            if not self.check_is_skill_safe(slot):
                continue
            wait = self.bot.player.skill_ready_in_ms(slot)
            if wait <= 0:
                ready_main.append(slot)
            elif soonest_main_cd is None or wait < soonest_main_cd:
                soonest_main_cd = wait

        main_gap_wait = (self._pacing_wait_ms(reload_delay, auto_attack=False)
                         if main_slots else 0)

        if ready_main and main_gap_wait <= 0:
            # Rarest cooldown first: a long-cooldown skill starts its long
            # timer as early as possible, and the short-cooldown slot fills
            # the gaps left.
            slot = max(ready_main,
                       key=lambda s: self.bot.player.effective_cd_ms(s))
            if await self.use_skill(slot, target_monsters, hunt, skill_mode,
                                    reload_delay):
                return True
            # Ready but refused: back off so the caller's loop cannot spin.
            await self.sleep(100)
            return False

        waits: list[float] = []
        if auto_attack and aa_wait is not None and aa_wait > 0:
            waits.append(aa_wait)
        if ready_main and main_gap_wait > 0:
            waits.append(main_gap_wait)
        if soonest_main_cd is not None:
            waits.append(soonest_main_cd)
        wait_ms = min(waits) if waits else 100.0
        await self.sleep(max(20, min(wait_ms, 500.0)))
        return False

    @check_alive
    def do_pwd(self, monster_id: str) -> None:
        """Send a raw PWD packet to the server for a specific monster.

        Args:
            monster_id (str): Monster identifier to include in the packet payload.

        Returns:
            None: The message is sent and no value is returned.
        """
        # %xt%zm%gar%1%3%p6>m:1%wvz%
        self.bot.write_message(f"%xt%zm%gar%1%3%p6>m:{monster_id}%wvz%")

    def is_monster_alive(self, monster: str = "*") -> bool:
        """Check whether a monster is alive in the player's current cell.

        Args:
            monster (str): Name or ``id.X`` identifier of the monster, ``*`` for any.

        Returns:
            bool: True when a matching live monster is found in the cell.
        """
        if monster.startswith('id.'):
            monster = monster.split('.')[1]
        player_cell = str(self.bot.player.CELL or "").lower()
        for mon in self.bot.monsters:
            if mon.is_alive and mon.current_hp > 0 and str(mon.frame or "").lower() == player_cell:
                if monster == "*":
                    return True
                elif mon.mon_name and mon.mon_name.lower() == monster.lower():
                    return True
                elif mon.mon_map_id == monster:
                    return True
        return False

    @check_alive
    def get_monster_hp(self, monster: str) -> int:
        """Get the current HP of the requested monster.

        Args:
            monster (str): Name or ``id.X`` identifier of the monster, ``*`` for any.

        Returns:
            int: Current HP, or -1 when the monster is not found.
        """
        if monster == None:
            return -1
        if monster.startswith('id.'):
            monster = monster.split('.')[1]
        for mon in self.bot.monsters:
            if mon.mon_name.lower() == monster.lower() or mon.mon_map_id == monster and mon.is_alive:
                return mon.current_hp
            elif monster == "*":
                return mon.current_hp
        # this mean not get the desired monster
        return -1

    def get_monster_hp_percentage(self, monster: str) -> int:
        """Get the remaining HP of a monster as a percentage.

        Args:
            monster (str): Name or ``id.X`` identifier of the monster, ``*`` for any.

        Returns:
            int: Rounded HP percentage, or -1 when the monster is missing.
        """
        if monster.startswith("id."):
            monster = monster.split(".")[1]

        for mon in self.bot.monsters:
            if mon.mon_name.lower() == monster.lower() or mon.mon_map_id == monster or monster == "*":
                return round((mon.current_hp / mon.max_hp) * 100)
        # this mean not get the desired monster
        return -1


    def get_monster(self, monster: str) -> Optional[Monster]:
        """Return the monster object that matches the provided identifier.

        Args:
            monster (str): Name or ``id.X`` identifier of the monster.

        Returns:
            Monster or None: Monster instance when found, otherwise None.
        """
        if monster.startswith('id.'):
            monster = monster.split('.')[1]
        for mon in self.bot.monsters:
            if mon.mon_name.lower() == monster.lower() or mon.mon_map_id == monster:
                return mon
        return None

    @check_alive
    def hp_below_percentage(self, percent: int) -> bool:
        """Check if the player HP is below the requested percentage.

        Args:
            percent (int): HP threshold to compare against.

        Returns:
            bool: True when the player HP percentage is lower than the threshold.
        """
        return ((self.bot.player.CURRENT_HP / self.bot.player.MAX_HP) * 100) < percent

    def get_user_id(self) -> str:
        """Return current player user ID."""
        return self.bot.user_id

    def get_player(self) -> Player:
        """Return current player instance."""
        return self.bot.player
    
    def get_followed_player(self) -> str:
        """Return username of registered followed player username."""
        return self.bot.follow_player
    
    def get_slaves(self) -> List[str]:
        """Return list of registered Slaves username"""
        return self.bot.slaves_player

    def get_faction(self, faction_name: str) -> Optional[Faction]:
        """Return the tracked :class:`Faction` for ``faction_name``, or None."""
        return self.bot.player.get_faction(faction_name)

    def get_faction_rank(self, faction_name: str) -> int:
        """Rank (1-10) of ``faction_name``, or 0 when it is not tracked.

        the reference bot's ``CoreFarms.FactionRank``.
        """
        return self.bot.player.getFactionRank(faction_name)

    def get_faction_rep(self, faction_name: str) -> int:
        """Total reputation accumulated in ``faction_name`` (0 when unknown).

        the reference bot's ``CoreFarms.FactionRep``.
        """
        faction = self.bot.player.get_faction(faction_name)
        return faction.rep if faction else 0

    def get_faction_remaining_to_max(self, faction_name: str) -> int:
        """Reputation still needed for rank 10 in ``faction_name``.

        the reference bot's ``CoreFarms.RemainingFactionRepToMax``.  An untracked faction
        returns :data:`model.faction.MAX_REP` -- the same "nothing banked yet"
        default the reference bot uses.
        """
        faction = self.bot.player.get_faction(faction_name)
        return faction.remaining_to_max() if faction else MAX_REP

    def is_faction_max(self, faction_name: str) -> bool:
        """True when ``faction_name`` is at rank 10."""
        faction = self.bot.player.get_faction(faction_name)
        return bool(faction and faction.is_max())

    def is_player_alive(self) -> bool:
        """Return True when the local player is not dead."""
        return not self.bot.player.ISDEAD

    def get_farm_class(self) -> Optional[str]:
        """Return the configured farming class name, or None when unset."""
        return None if self.bot.farmClass == "" else self.bot.farmClass

    def get_solo_class(self) -> Optional[str]:
        """Return the configured solo class name, or None when unset."""
        return None if self.bot.soloClass == "" else self.bot.soloClass

    def get_equipped_class(self) -> Optional[ItemInventory]:
        """Return the currently equipped class inventory item, or None."""
        equipped_class = self.bot.player.get_equipped_item(ItemType.CLASS)
        return equipped_class if equipped_class else None

    def get_player_cell(self) -> str:
        """Return the local player's current cell name."""
        return self.bot.player.getPlayerCell()[0]

    def get_player_pad(self) -> str:
        """Return the local player's current pad identifier."""
        return self.bot.player.getPlayerCell()[1]

    def get_player_position_xy(self) -> list[int]:
        """Return the local player's map coordinates as an [x, y] list."""
        return self.bot.player.getPlayerPositionXY()

    def stop_bot(self, msg: str = "") -> None:
        """Print a stop message and terminate the bot session."""
        print(Fore.RED + msg + Fore.RESET)
        print(Fore.RED + "stop bot: " + self.bot.player.USER + Fore.RESET)
        self.bot.stop_bot()

    async def send_chat(self, message: str) -> None:
        """Send a zone chat message through the server packet API."""
        await self.send_packet(f"%xt%zm%message%{self.bot.areaId}%{message}%zone%")

    async def use_potion(self, potion_id: int) -> None:
        """Drink a potion on the local player (the reference bot's ``Core.UsePotion``).

        Args:
            potion_id (int): Inventory id of the potion to use.

        Note:
            This is the raw potion packet (``Bot.use_potion``).  The equipped
            slot-5 scroll/potion is a different thing: ``equip_scroll`` first,
            then ``use_skill(5, ...)``.
        """
        self.bot.use_potion(potion_id)
        await asyncio.sleep(0.5)

    async def rest(self) -> None:
        """Request the rest action."""
        await self.send_packet(f"%xt%zm%restRequest%1%%")

    async def sleep(self,  milliseconds: int) -> None:
        """Asynchronously sleep for the requested number of milliseconds.

        Deliberately **not** wrapped in ``@check_alive``: that decorator returns
        quietly once the connection flag drops, which would skip the stop check
        below and let a stopped script walk on to its end.

        Raises:
            StopRequested: when the bot is stopping, so the script unwinds
            instead of walking on through every remaining step.
        """
        self.check_stop()
        await asyncio.sleep(milliseconds/1000)

    def pass_guard(self, label: str,
                   max_quiet_passes: int = QUIET_PASSES) -> 'PassGuard':
        """A yield-and-bound guard for a ``while`` farm loop.

        Args:
            label (str): What the loop farms, quoted in the give-up message.
            max_quiet_passes (int): Stop after this many passes that changed
                nothing at all.
        """
        return PassGuard(self, label, max_quiet_passes)

    def subscribe(self, callback):
        """Register a server message/response handler."""
        self.bot.subscribe(callback)

    def unsubscribe(self, callback):
        """Remove server message/response handler."""
        self.bot.unsubscribe(callback)

    async def send_packet(self, packet: str) -> None:
        """Send a raw packet to the server after validating connectivity."""
        if not self.is_still_connected():
            return
        self.bot.write_message(packet)
        await asyncio.sleep(0.5)

    def _message_handler(self, message: str) -> None:
        """Handle server messages to update quest status flags."""
        if not message:
            return
        if self.is_valid_json(message):
            data = json.loads(message)
        else:
            return
        try:
            data = data["b"]["o"]
        except Exception:
            return
        cmd = data.get("cmd")
        if cmd != "ccqr":
            return
        quest_id = normalize_quest_id(data.get('QuestID'))
        ccqr_msg = data.get('msg', '')
        if data.get('bSuccess', 0) == 1:
            if quest_id is not None and int(quest_id) == self.quest_to_check:
                self.is_green_quest_var = True
                self.is_completed_before_var = True
            return
        if quest_id <= 0 or quest_id != self.quest_to_check:
            return
        if "Missing Turn In Item" in ccqr_msg:
            self.is_green_quest_var = True
            self.is_completed_before_var = False
        if "Missing Quest Progress" in ccqr_msg:
            self.is_green_quest_var = False
            self.is_completed_before_var = False
        if "One Time Quest Only" in ccqr_msg:
            self.is_green_quest_var = False
            self.is_completed_before_var = True
            if hasattr(self.bot, "one_time_questid") and int(quest_id) not in self.bot.one_time_questid:
                self.bot.one_time_questid.append(int(quest_id))
