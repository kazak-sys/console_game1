# players/base.py
from abc import ABC, abstractmethod
from typing import Any, Dict
from core.game_state import PlayerView

class Player(ABC):
    """Абстрактный игрок."""

    def __init__(self, name: str) -> None:
        self.name = name

    @abstractmethod
    def get_move(self, view: PlayerView) -> Dict[str, Any]:
        """
        Принимает состояние, видимое игроку.
        Возвращает словарь с действием.
        Формат словаря:
        - {'action': 'attack', 'card': Card}
        - {'action': 'defend', 'attack_card': Card, 'defend_card': Card}
        - {'action': 'pass'}
        - {'action': 'take'}
        """
        ...