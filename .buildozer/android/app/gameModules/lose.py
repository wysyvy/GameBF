from kivy.uix.screenmanager import Screen
from kivy.properties import StringProperty, ObjectProperty
from gameModules.gameData import get_score

class LoseScreen(Screen):
    lose_title = StringProperty("Не успел(")
    lose_image_texture = ObjectProperty(None)
    next_screen = StringProperty("rules_quiz")  # <-- добавляем свойство для следующего экрана

    def on_enter(self):
        # Обновляем счёт
        if hasattr(self.ids, 'score_label'):
            self.ids.score_label.text = f"Баллы: {get_score()}"

        # Ставим заголовок
        if hasattr(self.ids, 'lose_title'):
            self.ids.lose_title.text = self.lose_title

        # Показываем картинку, если передали текстуру
        if self.lose_image_texture and hasattr(self.ids, 'lose_image'):
            self.ids.lose_image.texture = self.lose_image_texture
            self.ids.lose_image.opacity = 1
        else:
            # Если картинки нет — скрываем Image
            if hasattr(self.ids, 'lose_image'):
                self.ids.lose_image.opacity = 0

    def go_next(self):
        # Переходим на экран, который установлен в next_screen
        self.manager.current = self.next_screen

    def go_to_levels(self):
        self.manager.current = "levels"