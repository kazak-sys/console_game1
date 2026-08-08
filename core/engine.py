from typing import List, Optional
from core.card import Card, Suit
from core.deck import Deck
from core.game_state import GameState, PlayerView

class Engine:
    def __init__(self) -> None:
        self.state = GameState()
        self.deck = Deck()
        self.state.deck = self.deck

    def start_game(self) -> None:
        self.deck.shuffle()
        for _ in range(6):
            for hand in self.state.players_hands:
                card = self.deck.draw()
                if card:
                    hand.append(card)
        # Сохраняем козырную масть
        self.state.trump_suit = self.deck.trump_suit
        if self.state.trump_suit is None:
            raise RuntimeError("Не удалось определить козырную масть")
        self.state.attacker = self._first_attacker()
        self.state.defender = 1 - self.state.attacker
        self.state.phase = 'attack'

    def _trump_suit(self) -> Suit:
        """Возвращает козырную масть. Выбрасывает ошибку, если она не задана."""
        if self.state.trump_suit is None:
            raise RuntimeError("Козырная масть не определена.")
        return self.state.trump_suit

    def _first_attacker(self) -> int:
        trump = self._trump_suit()
        min_val_0 = min((c.rank.value for c in self.state.players_hands[0] if c.suit == trump), default=None)
        min_val_1 = min((c.rank.value for c in self.state.players_hands[1] if c.suit == trump), default=None)
        if min_val_0 is None and min_val_1 is None:
            return 0
        if min_val_0 is None:
            return 1
        if min_val_1 is None:
            return 0
        return 0 if min_val_0 < min_val_1 else 1

    def get_view(self, player_index: int) -> PlayerView:
        return self.state.get_view(player_index)

    def attack(self, card: Card) -> bool:
        if self.state.phase != 'attack':
            return False
        hand = self.state.players_hands[self.state.attacker]
        if card not in hand:
            return False
        if not self._can_attack_with(card):
            return False
        hand.remove(card)
        self.state.table.append((card, None))
        self.state.phase = 'defend'
        self._check_game_over()
        return True

    def defend(self, attack_card: Card, defend_card: Card) -> bool:
        if self.state.phase != 'defend':
            return False
        defender_hand = self.state.players_hands[self.state.defender]
        if defend_card not in defender_hand:
            return False
        for i, (a_card, d_card) in enumerate(self.state.table):
            if a_card == attack_card and d_card is None:
                if not defend_card.beats(attack_card, self._trump_suit()):
                    return False
                defender_hand.remove(defend_card)
                self.state.table[i] = (a_card, defend_card)
                self.state.phase = 'attack'
                self._check_game_over()
                return True
        return False

    def pass_round(self) -> bool:
        if self.state.phase != 'attack' or not self.state.table:
            return False
        if all(d is not None for _, d in self.state.table):
            self._end_round()
            return True
        return False

    def take_cards(self) -> bool:
        if self.state.phase not in ('defend', 'attack') or not self.state.table:
            return False
        defender_hand = self.state.players_hands[self.state.defender]
        for a_card, d_card in self.state.table:
            defender_hand.append(a_card)
            if d_card:
                defender_hand.append(d_card)
        self.state.table.clear()
        self._draw_up_to_6(self.state.attacker)
        self.state.phase = 'attack'
        self._check_game_over()
        return True

    def _can_attack_with(self, card: Card) -> bool:
        if not self.state.table:
            return True
        allowed_ranks = set()
        for a_card, d_card in self.state.table:
            allowed_ranks.add(a_card.rank)
            if d_card:
                allowed_ranks.add(d_card.rank)
        return card.rank in allowed_ranks

    def _end_round(self) -> None:
        for a_card, d_card in self.state.table:
            self.state.discard_pile.append(a_card)
            if d_card:
                self.state.discard_pile.append(d_card)
        self.state.table.clear()
        self._draw_up_to_6(self.state.attacker)
        self._draw_up_to_6(self.state.defender)
        if self._check_game_over():
            return
        self.state.attacker, self.state.defender = self.state.defender, self.state.attacker
        self.state.phase = 'attack'

    def _draw_up_to_6(self, player_index: int) -> None:
        hand = self.state.players_hands[player_index]
        while len(hand) < 6 and not self.deck.is_empty():
            card = self.deck.draw()
            if card:
                hand.append(card)

    def _check_game_over(self) -> bool:
        if self.deck.is_empty():
            for i, hand in enumerate(self.state.players_hands):
                if not hand:
                    self.state.winner = i
                    self.state.phase = 'game_over'
                    return True
        return False

    def get_allowed_attack_cards(self) -> List[Card]:
        if self.state.phase != 'attack':
            return []
        hand = self.state.players_hands[self.state.attacker]
        return [c for c in hand if self._can_attack_with(c)]

    def get_unbeaten_attacks(self) -> List[Card]:
        return [a for a, d in self.state.table if d is None]

    def get_possible_defenses(self, attack_card: Card) -> List[Card]:
        if self.state.phase != 'defend':
            return []
        defender_hand = self.state.players_hands[self.state.defender]
        trump = self._trump_suit()
        return [c for c in defender_hand if c.beats(attack_card, trump)]