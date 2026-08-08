# core/game_state.py
from __future__ import annotations
from dataclasses import dataclass
from typing import List, Optional, Tuple
from core.card import Card, Suit
from core.deck import Deck

@dataclass
class PlayerView:
    hand: List[Card]
    opponent_hand_count: int
    table: List[Tuple[Card, Optional[Card]]]
    trump_suit: Optional[Suit]
    deck_size: int
    attacker_index: int
    phase: str
    my_index: int

class GameState:
    def __init__(self) -> None:
        self.players_hands: List[List[Card]] = [[], []]
        self.table: List[Tuple[Card, Optional[Card]]] = []
        self.attacker: int = 0
        self.defender: int = 1
        self.phase: str = 'attack'
        self.deck: Optional[Deck] = None
        self.discard_pile: List[Card] = []
        self.winner: Optional[int] = None
        self.trump_suit: Optional[Suit] = None   # запомним козырную масть

    def get_view(self, player_index: int) -> PlayerView:
        opp_index = 1 - player_index
        return PlayerView(
            hand=list(self.players_hands[player_index]),
            opponent_hand_count=len(self.players_hands[opp_index]),
            table=list(self.table),
            trump_suit=self.trump_suit,   # берём сохранённую масть
            deck_size=self.deck.size() if self.deck else 0,
            attacker_index=self.attacker,
            phase=self.phase,
            my_index=player_index
        )