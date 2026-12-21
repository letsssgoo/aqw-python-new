from core.utils import normalize
from model.aura import Aura, add_auras, remove_aura

class Monster:
    # Backing field for the mon_name property. It is only set once bot.py has
    # matched strMonName against mon_id (core/bot.py:370), which can happen
    # after this object is constructed and used for targeting.
    _mon_name: str | None = None

    @property
    def mon_name(self) -> str:
        # Never None: every targeting site does `mon.mon_name.lower()` to build
        # a candidate list, and a monster whose definition has not been matched
        # yet would raise AttributeError on None. Returning "" makes it simply
        # not match, and keeps `mon.mon_name or fallback` falsy as callers
        # (mobile_bridge, build_hub_app) already expect.
        return self._mon_name or ""

    @mon_name.setter
    def mon_name(self, value: str):
        self._mon_name = normalize(value) if value else None
    
    # Init with monBranch json data
    def __init__(self, json_data):
        self.mon_map_id: str = str(json_data['MonMapID'])
        self.mon_id: str = str(json_data['MonID'])
        self.is_alive: bool = int(json_data['intState']) > 0
        self.current_hp: int = json_data['intHP']
        self.max_hp: int = json_data['intHPMax']
        # Was str(json_data.get('tes', None)), which stores the literal string
        # "None" whenever the field is absent.
        self.tes: str = json_data.get('tes') or ""
        self.frame: str = None
        self.AURAS: list[Aura] = []

    def addAura(self, auras:list):
        add_auras(self.AURAS, auras)

    def removeAura(self, auraName: str):
        remove_aura(self.AURAS, auraName)

    def update_status(self, data: dict):
        if not isinstance(data, dict):
            return
        if data.get("intHP") not in (None, ""):
            self.current_hp = int(data["intHP"])
        if data.get("intHPMax") not in (None, ""):
            self.max_hp = int(data["intHPMax"])
        if data.get("intState") not in (None, ""):
            state_alive = int(data["intState"]) > 0
            self.is_alive = state_alive and (
                self.current_hp > 0 if "intHP" in data else True)
        else:
            self.is_alive = self.current_hp > 0

    def apply_hp_change(self, hp: int):
        delta = int(hp or 0)
        if not delta:
            return
        new_hp = self.current_hp - delta
        if self.max_hp:
            new_hp = min(self.max_hp, new_hp)
        self.current_hp = max(0, new_hp)
        self.is_alive = self.current_hp > 0

    def getAura(self, auraName: str) -> Aura:
        normalized_name = normalize(auraName)
        for aura in self.AURAS:
            if aura.name == normalized_name and not aura.is_expired():
                return aura
        return None

    def hasAura(self, auraName: str) -> bool:
        normalized_name = normalize(auraName)
        for aura in self.AURAS:
            if aura.name == normalized_name and not aura.is_expired():
                return True
        return False