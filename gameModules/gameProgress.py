# Храним прогресс игр
game_progress = {
    "puzzle": False,
    "quiz": False,
    "runner": False,
    "memory": False,
    "catch": False,
    "puzzle2": False
}

def unlock_game(game_name):
    """Отмечает игру как пройденную"""
    if game_name in game_progress:
        game_progress[game_name] = True
        print(f"Игра {game_name} разблокирована!")

def is_game_unlocked(game_name):
    """Проверяет, пройдена ли игра"""
    return game_progress.get(game_name, False)

def get_unlocked_games():
    """Возвращает список пройденных игр"""
    return [name for name, unlocked in game_progress.items() if unlocked]

def reset_progress():
    """Сбрасывает прогресс (для тестирования)"""
    global game_progress
    for game in game_progress:
        game_progress[game] = False