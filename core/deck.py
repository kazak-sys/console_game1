import random
from typing import List, Optional
from core.card import Card, Suit, Rank

class Deck:
    def __init__(self) -> None:
        self.cards: List[Card] = []
        self._build()

    def _build(self) -> None:
        for suit in Suit:
            for rank in Rank:
                self.cards.append(Card(rank, suit))

    def shuffle(self) -> None:
        random.shuffle(self.cards)

    def draw(self) -> Optional[Card]:
        return self.cards.pop() if self.cards else None

    @property
    def trump_card(self) -> Optional[Card]:
        return self.cards[0] if self.cards else None

    @property
    def trump_suit(self) -> Optional[Suit]:
        tc = self.trump_card
        return tc.suit if tc else None

    def size(self) -> int:
        return len(self.cards)

    def is_empty(self) -> bool:
        return len(self.cards) == 0