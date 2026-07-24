from kivy.uix.screenmanager import Screen
from kivy.properties import StringProperty
from gameModules.gameData import get_score


class FinalWinScreen(Screen):
    final_title = StringProperty("УРА! УРА! УРА!")
    final_text = StringProperty("")

    def on_enter(self):
        # Просто обновляем текст, если нужно
        pass

    def go_to_main(self):
        self.manager.current = "main"