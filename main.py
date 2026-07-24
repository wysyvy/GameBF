from kivy.config import Config

Config.set("graphics", "width", "360")
Config.set("graphics", "height", "640")

from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.lang import Builder

# Импортируем экраны из gameModules
from gameModules.puzzle import PuzzleScreen
from gameModules.quiz import QuizScreen
from gameModules.runner import RunnerScreen
from gameModules.memory import MemoryScreen
from gameModules.catch import CatchScreen
from gameModules.puzzle2 import Puzzle2Screen
from gameModules.lose import LoseScreen
from gameModules.levels import LevelsScreen  
from gameModules.win import WinScreen
from gameModules.final_win import FinalWinScreen
from gameModules.final_lose import FinalLoseScreen  


class MainMenu(Screen):
    def on_enter(self):
        from gameModules.gameData import get_score
        if hasattr(self, 'ids') and 'score_label' in self.ids:
            self.ids.score_label.text = f"Баллы: {get_score()}"
    

class RulesScreen(Screen):
    pass

class RulesQuizScreen(Screen):
    pass

class RulesRunnerScreen(Screen):
    pass

class RulesMemoryScreen(Screen):
    pass

class RulesCatchScreen(Screen):
    pass

class RulesPuzzle2Screen(Screen):
    pass


class GameManager(ScreenManager):
    pass


class GameForBF(App):
    def build(self):
        return Builder.load_file("gameForBF.kv")


if __name__ == "__main__":
    GameForBF().run()