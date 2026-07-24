from kivy.uix.screenmanager import Screen
from kivy.properties import StringProperty, ObjectProperty
from gameModules.gameData import get_score

class WinScreen(Screen):
    win_title = StringProperty("УРА! Победа")
    win_image_texture = ObjectProperty(None)
    next_screen = StringProperty("rules_quiz")  # <-- добавляем свойство для следующего экрана

    def on_enter(self):
        # Обновляем счёт
        if hasattr(self.ids, 'score_label'):
            self.ids.score_label.text = f"Баллы: {get_score()}"

        # Ставим заголовок
        if hasattr(self.ids, 'win_title'):
            self.ids.win_title.text = self.win_title

        # Показываем картинку, если передали текстуру
        if self.win_image_texture and hasattr(self.ids, 'win_image'):
            self.ids.win_image.texture = self.win_image_texture
            self.ids.win_image.opacity = 1
        else:
            # Если картинки нет — скрываем Image
            if hasattr(self.ids, 'win_image'):
                self.ids.win_image.opacity = 0

    def go_next(self):
        # Переходим на экран, который установлен в next_screen
        self.manager.current = self.next_screen

    def go_to_levels(self):
        self.manager.current = "levels"