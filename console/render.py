from typing import List
from core.game_state import PlayerView
from core.card import Card

class Renderer:
    @staticmethod
    def show(view: PlayerView, message: str = "") -> None:
        Renderer._clear()
        print("=" * 50)
        trump_str = str(view.trump_suit) if view.trump_suit else "?"
        print(f"Козырь: {trump_str}   Колода: {view.deck_size} карт(ы)")
        # Показываем роль игрока
        if view.my_index == view.attacker_index:
            role = "Вы АТАКУЕТЕ"
        else:
            role = "Вы ЗАЩИЩАЕТЕСЬ"
        print(f"Ваша роль: {role}   (фаза: {view.phase})")
        print("-" * 50)
        Renderer._print_hand(view.hand, "Ваши карты:")
        opp_count = view.opponent_hand_count
        opp_str = " ".join(["[?]" for _ in range(opp_count)])
        print(f"Карты противника ({opp_count} шт.): {opp_str}")
        print("-" * 50)
        if view.table:
            print("Стол:")
            for i, (a_card, d_card) in enumerate(view.table, 1):
                def_str = str(d_card) if d_card else "[не побито]"
                print(f"  {i}. {a_card} → {def_str}")
        else:
            print("Стол пуст.")
        print("-" * 50)
        if message:
            print(f"*** {message} ***")
        print("=" * 50)

    @staticmethod
    def _print_hand(cards: List[Card], title: str) -> None:
        print(title)
        if not cards:
            print("  (пусто)")
            return
        for i, card in enumerate(cards, 1):
            print(f"  {i}: {card}")

    @staticmethod
    def _clear() -> None:
        import os
        os.system('cls' if os.name == 'nt' else 'clear')