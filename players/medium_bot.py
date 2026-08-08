# players/medium_bot.py
from typing import Any, Dict, List
from core.card import Card
from core.game_state import PlayerView
from players.base import Player

class MediumBot(Player):
    """
    Средний бот:
    - Атака: подкидывает самую младшую некозырную, если можно; иначе младшую козырную.
    - Защита: сначала ищет некозырную карту, бьющую атакующую; если нет – козырную (самую младшую).
      Если вообще нечем бить – берёт.
    - Если в фазе атаки на столе уже есть карты и бот может подкинуть – подкидывает, иначе пасует.
    """

    def get_move(self, view: PlayerView) -> Dict[str, Any]:
        if view.phase == 'attack':
            if view.attacker_index == view.my_index:
                # Бот атакующий: либо атакует (первый ход), либо подкидывает
                return self._attack_or_throw(view)
            else:
                return {'action': 'pass'}  # не наш ход
        elif view.phase == 'defend':
            if view.attacker_index != view.my_index:
                # Бот защищается
                return self._defend(view)
            else:
                return {'action': 'pass'}
        else:
            return {'action': 'pass'}

    def _attack_or_throw(self, view: PlayerView) -> Dict[str, Any]:
        allowed = self._get_allowed_attack_cards(view)
        if not allowed:
            return {'action': 'pass'}
        # Сортируем: сначала некозырные по возрастанию ранга, потом козырные по возрастанию ранга
        trump = view.trump_suit
        non_trump = [c for c in allowed if c.suit != trump]
        trump_cards = [c for c in allowed if c.suit == trump]
        # Выбираем самую младшую некозырную; если нет – самую младшую козырную
        if non_trump:
            chosen = min(non_trump, key=lambda c: c.rank.value)
        else:
            chosen = min(trump_cards, key=lambda c: c.rank.value)
        return {'action': 'attack', 'card': chosen}

    def _defend(self, view: PlayerView) -> Dict[str, Any]:
        unbeaten = [a for a, d in view.table if d is None]
        if not unbeaten:
            return {'action': 'pass'}

        for attack_card in unbeaten:
            defense = self._best_defense(attack_card, view)
            if defense:
                return {'action': 'defend', 'attack_card': attack_card, 'defend_card': defense}
        # Ничего не смогли покрыть → берём
        return {'action': 'take'}

    def _best_defense(self, attack_card: Card, view: PlayerView) -> Card | None:
        """Выбирает оптимальную карту для защиты данной атакующей карты."""
        trump = view.trump_suit
        if trump is None:
            return None
        candidates = [c for c in view.hand if c.beats(attack_card, trump)]
        if not candidates:
            return None

        non_trump = [c for c in candidates if c.suit != trump]
        trump_candidates = [c for c in candidates if c.suit == trump]

        # Если атакующая карта не козырная, стараемся бить некозырной той же масти (если есть)
        if attack_card.suit != trump:
            same_suit = [c for c in non_trump if c.suit == attack_card.suit]
            if same_suit:
                # бьём самой младшей в той же масти
                return min(same_suit, key=lambda c: c.rank.value)
            # если нет той же масти, можно использовать любую некозырную (но такой не должно быть по правилам)
            # или козырную. Сначала пробуем некозырную (если вдруг есть), потом козырную.
            if non_trump:
                return min(non_trump, key=lambda c: c.rank.value)
            if trump_candidates:
                return min(trump_candidates, key=lambda c: c.rank.value)
        else:
            # Атакующая карта козырная: бить можно только козырем старшего ранга
            if trump_candidates:
                return min(trump_candidates, key=lambda c: c.rank.value)
        return None

    def _get_allowed_attack_cards(self, view: PlayerView) -> List[Card]:
        """Разрешённые для атаки карты (дублирует логику engine)."""
        if not view.table:
            return list(view.hand)
        allowed_ranks = set()
        for a_card, d_card in view.table:
            allowed_ranks.add(a_card.rank)
            if d_card:
                allowed_ranks.add(d_card.rank)
        return [c for c in view.hand if c.rank in allowed_ranks]