from kivy.uix.screenmanager import Screen
from kivy.properties import StringProperty
from gameModules.gameData import get_score


class FinalLoseScreen(Screen):
    final_title = StringProperty("Тебе не хватает баллов(((")
    final_text = StringProperty("")

    def _get_balls_text(self, count):
        """Возвращает правильное склонение слова 'балл'"""
        if count % 10 == 1 and count % 100 != 11:
            return "балл"
        elif 2 <= count % 10 <= 4 and (count % 100 < 10 or count % 100 >= 20):
            return "балла"
        else:
            return "баллов"

    def on_enter(self):
        total_score = get_score()
        balls_text = self._get_balls_text(total_score)
        
        self.final_title = "Тебе не хватает баллов((("
        # Добавляем пустые строки для отступа
        self.final_text = f"\n\nУ тебя {total_score} {balls_text} из 20\n\nПройди понравившиеся игры ещё раз\nи набери необходимое количество баллов!"

    def go_to_levels(self):
        self.manager.current = "levels"

    def go_to_main(self):
        self.manager.current = "main"