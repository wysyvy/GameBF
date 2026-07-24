from kivy.uix.screenmanager import Screen
from gameModules.gameData import get_score
from gameModules.gameProgress import is_game_unlocked


class LevelsScreen(Screen):
    def on_enter(self):
        if hasattr(self.ids, 'score_label'):
            self.ids.score_label.text = f"Баллы: {get_score()}"
        self.update_buttons()
    
    def update_buttons(self):
        games = ["puzzle", "quiz", "runner", "memory", "catch", "puzzle2"]
        button_ids = ["btn_puzzle", "btn_quiz", "btn_runner", "btn_memory", "btn_catch", "btn_puzzle2"]
        
        for game, btn_id in zip(games, button_ids):
            if hasattr(self.ids, btn_id):
                if is_game_unlocked(game):
                    self.ids[btn_id].disabled = False
                    self.ids[btn_id].opacity = 1
                else:
                    self.ids[btn_id].disabled = True
                    self.ids[btn_id].opacity = 0.5
    
    def go_to_game(self, game_name):
        if is_game_unlocked(game_name):
            rules_map = {
                "puzzle": "rules",
                "puzzle2": "rules_puzzle2",
                "quiz": "rules_quiz",
                "runner": "rules_runner",
                "memory": "rules_memory",
                "catch": "rules_catch"
            }
            if game_name in rules_map:
                self.manager.current = rules_map[game_name]
        else:
            print(f"Игра {game_name} ещё не разблокирована!")
    
    def go_back(self):
        self.manager.current = "main"