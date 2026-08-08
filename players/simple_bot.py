# players/simple_bot.py
from typing import Any, Dict, List, Optional
from core.card import Card
from core.game_state import PlayerView
from players.base import Player

class SimpleBot(Player):
    """
    Тупой бот:
    - В атаке: выбирает самую младшую из разрешённых карт.
    - В защите: для каждой небитой атакующей карты ищет первую попавшуюся защитную.
    - Пас, если нечего подкинуть.
    - Берёт карты, если не может отбиться.
    """

    def get_move(self, view: PlayerView) -> Dict[str, Any]:
        # Определяем роль по фазе и индексу атакующего.
        # Если view.phase == 'attack' и view.attacker_index == 0 (человек) или 1 (бот),
        # то мы должны понять, каким игроком является бот. Но у view нет прямого поля "мой индекс".
        # Будем считать, что бот всегда играет за индекс 1 (как мы договорились в engine).
        # Но метод get_move не знает свой индекс. Простейшее решение: передавать индекс игрока
        # при создании бота или в get_move. Пока для простоты будем предполагать, что бот всегда
        # получает view, где его индекс — это не attacker_index, а оппонент.
        # Нам нужно определить, является ли бот атакующим или защищающимся в текущем раунде.
        # Если фаза 'attack' и бот — атакующий, то он должен атаковать.
        # Если фаза 'defend' и бот — защищающийся, то он должен защищаться.
        # Но мы не знаем свой индекс. Временное решение: при создании бота передадим его индекс.
        # Изменим конструктор, чтобы он принимал player_index=1.
        # Но чтобы не ломать архитектуру, пока что будем считать, что бот всегда играет за индекс 1,
        # а человек за индекс 0. Тогда в методе get_move определим роль так:
        # attacker_index — кто сейчас атакует. Если фаза 'attack', то атакующий ходит.
        # Если фаза 'defend', то защищающийся ходит.
        # Если attacker_index == 1 и фаза 'attack' -> бот атакует.
        # Если attacker_index == 0 и фаза 'defend' -> защищается бот (потому что defender = 1 - attacker).
        # Это сработает для двух игроков.

        # Определим индекс бота как 1 (захардкодим)
        bot_index = 1

        if view.phase == 'attack':
            if view.attacker_index == bot_index:
                # Бот атакует
                return self._choose_attack(view)
            else:
                # Ход человека-атакующего, бот ничего не делает (движок не вызовет get_move у бота)
                return {'action': 'pass'}  # заглушка
        elif view.phase == 'defend':
            if view.attacker_index != bot_index:  # защищается бот, если он не атакующий
                return self._choose_defense(view)
            else:
                return {'action': 'pass'}  # заглушка
        else:
            return {'action': 'pass'}

    def _choose_attack(self, view: PlayerView) -> Dict[str, Any]:
        """Выбор атакующей карты: самая младшая из разрешённых."""
        # Разрешённые карты для атаки определяются правилами: если стол пуст — любые,
        # иначе только тех рангов, которые уже есть на столе.
        # У нас в view есть только hand и table, правил нет. Придётся дублировать логику.
        allowed = self._get_allowed_attack_cards(view)
        if not allowed:
            return {'action': 'pass'}
        # Самая младшая по рангу (value), если одинаковые — первая попавшаяся
        # (можно отсортировать по (rank.value, suit.value) для определённости)
        chosen = min(allowed, key=lambda c: (c.rank.value, c.suit.value))
        return {'action': 'attack', 'card': chosen}

    def _choose_defense(self, view: PlayerView) -> Dict[str, Any]:
        """Для каждой небитой карты на столе пытается найти первую подходящую для защиты."""
        unbeaten = [a for a, d in view.table if d is None]
        if not unbeaten:
            return {'action': 'pass'}  # всё уже побито

        # Перебираем небитые атакующие карты, пытаемся покрыть первой попавшейся картой из руки
        for attack_card in unbeaten:
            defense_cards = self._get_possible_defenses(attack_card, view)
            if defense_cards:
                # Берём первую попавшуюся
                return {'action': 'defend', 'attack_card': attack_card, 'defend_card': defense_cards[0]}
        # Если ни одну не можем побить — забираем карты
        return {'action': 'take'}

    def _get_allowed_attack_cards(self, view: PlayerView) -> List[Card]:
        """Какие карты можно выложить для атаки согласно состоянию стола."""
        if not view.table:
            return list(view.hand)
        allowed_ranks = set()
        for a_card, d_card in view.table:
            allowed_ranks.add(a_card.rank)
            if d_card:
                allowed_ranks.add(d_card.rank)
        return [c for c in view.hand if c.rank in allowed_ranks]

    def _get_possible_defenses(self, attack_card: Card, view: PlayerView) -> List[Card]:
        """Какие карты из руки бьют данную атакующую карту."""
        trump = view.trump_suit
        if trump is None:
            return []  # такого быть не должно, но на всякий случай
        return [c for c in view.hand if c.beats(attack_card, trump)]