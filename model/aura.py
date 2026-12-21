from datetime import datetime, timedelta
from typing import Optional
from core.utils import normalize


def _int(value) -> int:
    """``int()`` that tolerates the empty string and ``None`` the packet sends."""
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0

class Aura:
    def __init__(self, aura):
        duration: int = aura.get('dur', 0)
        timestamp: datetime = datetime.now()
        expiration_time: datetime = timestamp + timedelta(seconds=duration)

        self.name: str = normalize(aura.get('nam') or "")
        self.aura_type: str = aura.get('t')
        self.duration: int = duration
        self.source_spell: Optional[str] = aura.get('spellOn', None)
        self.icon: str = aura.get('icon')
        self.applied_time: datetime = timestamp
        self.expires_at: datetime = expiration_time
        raw_stacks = aura.get("stk")
        self.stacks: int = (_int(raw_stacks)
                            if raw_stacks not in (None, "") else 1)
        self.aura_val: int = self.stacks
        self.is_new: bool = bool(aura.get("isNew", False))
        #: The aura's numeric value off the packet (``val``), 0 when it sends
        #: none.  King's Echo reads "Residual Energy" from here: the reference
        #: takes ``Bot.Self.GetAura(...).Value``, and without this the port would
        #: see every aura as value 0 and never fire skill 4.
        self.value: int = _int(aura.get("val"))

    def refresh(self, duration: Optional[int] = None,
                stacks: Optional[int] = None,
                value: Optional[int] = None):
        """Refresh the aura's applied_time and expiration."""
        self.applied_time = datetime.now()
        if duration is not None:
            self.duration = _int(duration)
        self.expires_at = self.applied_time + timedelta(seconds=self.duration)
        if stacks is not None:
            self.stacks = _int(stacks)
        else:
            self.stacks += 1
        self.aura_val = self.stacks
        if value is not None:
            self.value = _int(value)
        self.is_new = False

    def is_expired(self) -> bool:
        """Check if the aura is expired."""
        return datetime.now() >= self.expires_at
    
    def get_val(self) -> int:
        return self.aura_val
    
    def formatted_times(self) -> dict:
        """Optional helper to get formatted time strings for display."""
        return {
            "applied_time": self.applied_time.strftime('%Y-%m-%d %H:%M:%S'),
            "expires_at": self.expires_at.strftime('%Y-%m-%d %H:%M:%S')
        }


def add_auras(auras: list[Aura], payloads: list) -> None:
    for aura_data in payloads or []:
        if not isinstance(aura_data, dict):
            continue
        name = normalize(aura_data.get("nam") or "")
        if not name:
            continue
        existing = next((aura for aura in auras if aura.name == name), None)
        if existing is not None:
            existing.refresh(aura_data.get("dur"),
                             aura_data.get("stk"),
                             aura_data.get("val"))
        else:
            auras.append(Aura(aura_data))


def remove_aura(auras: list[Aura], name: Optional[str]) -> None:
    if not name:
        return
    normalized_name = normalize(name)
    for aura in auras[:]:
        if aura.name == normalized_name:
            auras.remove(aura)