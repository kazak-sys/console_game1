from core.engine import Engine
from core.card import Card
from core.game_state import PlayerView
from players.simple_bot import SimpleBot
from players.medium_bot import MediumBot
from console.render import Renderer

class InputHandler:
    @staticmethod
    def get_human_move(view: PlayerView) -> dict:
        print("Доступные команды:")
        if view.phase == 'attack' and view.attacker_index == view.my_index:
            print("  attack <номер карты>  — атаковать (или подкинуть)")
            print("  throw <номер карты>   — то же, что attack")
            print("  pass                    — закончить подкидывать (если все карты на столе побиты)")
        elif view.phase == 'defend' and view.attacker_index != view.my_index:
            print("  beat <номер атаки> <номер карты> — побить карту")
            print("  take                    — забрать карты со стола")
        else:
            print("  (ожидание хода противника или нельзя действовать)")
        print("  help  — показать это сообщение")
        print()

        cmd = input("Ваш ход > ").strip().lower()
        parts = cmd.split()

        if not parts:
            return {'action': 'error', 'message': 'Пустая команда'}

        action = parts[0]

        if action == 'help':
            return {'action': 'error', 'message': 'help'}

        # Атака
        if action in ('attack', 'throw'):
            if view.phase != 'attack' or view.attacker_index != view.my_index:
                return {'action': 'error', 'message': 'Сейчас нельзя атаковать'}
            if len(parts) < 2:
                return {'action': 'error', 'message': 'Укажите номер карты, например: attack 1'}
            try:
                idx = int(parts[1]) - 1
                if 0 <= idx < len(view.hand):
                    return {'action': 'attack', 'card': view.hand[idx]}
                else:
                    return {'action': 'error', 'message': f'Неверный номер карты. У вас карты от 1 до {len(view.hand)}'}
            except ValueError:
                return {'action': 'error', 'message': 'Номер карты должен быть числом'}

        # Защита
        elif action == 'beat':
            if view.phase != 'defend' or view.attacker_index == view.my_index:
                return {'action': 'error', 'message': 'Сейчас не ваша защита'}
            if len(parts) < 3:
                return {'action': 'error', 'message': 'Формат: beat <номер атаки> <номер своей карты>'}
            try:
                atk_idx = int(parts[1]) - 1
                def_idx = int(parts[2]) - 1
                unbeaten = [(i, a) for i, (a, d) in enumerate(view.table) if d is None]
                if atk_idx < 0 or atk_idx >= len(unbeaten):
                    return {'action': 'error', 'message': f'Неверный номер атаки. Доступны: 1..{len(unbeaten)}'}
                table_idx, attack_card = unbeaten[atk_idx]
                if 0 <= def_idx < len(view.hand):
                    defend_card = view.hand[def_idx]
                    return {'action': 'defend', 'attack_card': attack_card, 'defend_card': defend_card}
                else:
                    return {'action': 'error', 'message': f'Неверный номер своей карты. У вас карты от 1 до {len(view.hand)}'}
            except ValueError:
                return {'action': 'error', 'message': 'Номера должны быть числами'}

        elif action == 'take':
            if view.phase not in ('defend', 'attack') or view.attacker_index == view.my_index:
                return {'action': 'error', 'message': 'Нельзя сейчас брать карты'}
            return {'action': 'take'}

        elif action == 'pass':
            if view.phase != 'attack' or view.attacker_index != view.my_index:
                return {'action': 'error', 'message': 'Нельзя пасовать сейчас'}
            return {'action': 'pass'}

        else:
            return {'action': 'error', 'message': f'Неизвестная команда: {action}'}


def choose_bot() -> MediumBot | SimpleBot:
    print("Выберите бота:")
    print("1 - Тупой бот (SimpleBot)")
    print("2 - Средний бот (MediumBot)")
    while True:
        choice = input("Ваш выбор (1/2): ").strip()
        if choice == '1':
            return SimpleBot("Тупой бот")
        elif choice == '2':
            return MediumBot("Средний бот")
        print("Введите 1 или 2")


def main():
    engine = Engine()
    engine.start_game()
    bot = choose_bot()
    renderer = Renderer()
    message = "Игра началась!"
    game_over = False

    while not game_over:
        if engine.state.phase == 'game_over':
            game_over = True
            break

        if engine.state.phase == 'attack':
            current_player = engine.state.attacker
        else:
            current_player = engine.state.defender

        view = engine.get_view(current_player)
        renderer.show(view, message)
        message = ""

        if current_player == 0:  # Человек
            while True:
                action = InputHandler.get_human_move(view)
                if action['action'] == 'error':
                    if action.get('message') == 'help':
                        message = "Подсказка показана выше"
                        renderer.show(view, message)
                        continue
                    message = action['message']
                    break
                else:
                    success = False
                    if action['action'] == 'attack':
                        success = engine.attack(action['card'])
                        if success:
                            message = f"Вы атакуете {action['card']}"
                    elif action['action'] == 'defend':
                        success = engine.defend(action['attack_card'], action['defend_card'])
                        if success:
                            message = f"Вы бьёте {action['attack_card']} картой {action['defend_card']}"
                    elif action['action'] == 'pass':
                        success = engine.pass_round()
                        if success:
                            message = "Вы пасуете. Раунд завершён."
                    elif action['action'] == 'take':
                        success = engine.take_cards()
                        if success:
                            message = "Вы забираете карты (добор не производится)."

                    if not success:
                        message = "Недопустимое действие (нарушение правил). Попробуйте снова."
                    else:
                        # После успешного действия выходим из внутреннего цикла, чтобы обновить экран
                        pass
                    break

        else:  # Бот
            bot_action = bot.get_move(view)
            success = False
            if bot_action['action'] == 'attack':
                success = engine.attack(bot_action['card'])
                message = f"{bot.name} атакует {bot_action['card']}"
            elif bot_action['action'] == 'defend':
                success = engine.defend(bot_action['attack_card'], bot_action['defend_card'])
                message = f"{bot.name} бьёт {bot_action['attack_card']} картой {bot_action['defend_card']}"
            elif bot_action['action'] == 'pass':
                success = engine.pass_round()
                if success:
                    message = f"{bot.name} пасует. Раунд завершён."
                else:
                    message = f"{bot.name} попытался пасовать, но на столе есть небитые карты (ошибка бота)."
            elif bot_action['action'] == 'take':
                success = engine.take_cards()
                if success:
                    message = f"{bot.name} забирает карты."

            if not success:
                message = f"{bot.name} ошибся в действии (это баг бота)."

    # Конец игры
    renderer.show(engine.get_view(0), "Игра окончена!")
    if engine.state.winner == 0:
        print("Поздравляем! Вы победили!")
    else:
        print("Победил бот. Попробуйте ещё раз!")

if __name__ == "__main__":
    main()