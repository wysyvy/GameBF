from kivy.uix.screenmanager import Screen
from kivy.clock import Clock
from gameModules.gameData import get_score, add_score


class QuizScreen(Screen):
    def on_enter(self):
        self.ids.score_label.text = f"Баллы: {get_score()}"
        
        # Показываем кнопку "УРОВНИ" во время игры
        self.ids.action_button.text = "ИГРЫ"
        self.ids.action_button.opacity = 1
        self.ids.action_button.disabled = False
        
        self.ids.status_label.text = ""
        self.ids.question_label.text = ""
        self.ids.btn1.text = ""
        self.ids.btn2.text = ""
        self.ids.btn3.text = ""
        self.ids.btn4.text = ""

        # Скрываем картинку при входе
        self.ids.round_image.opacity = 0
        
        # Данные викторины
        self.rounds = [
            {
                "title": "РАУНД 1: Что ты знаешь обо мне",
                "questions": [
                    {"q": "Моя любимая шоколадка?", "a": ["Mars", "Bounty", "Goodmix", "Twix"], "c": [2]},
                    {"q": "Мой любимый цвет?", "a": ["Голубой", "Желтый", "Розовый", "Зеленый"], "c": [0, 3]},
                    {"q": "Мой любимый жанр книг?", "a": ["Романтика + фентези", "Романтика", "Спортивные романы", "Фентези"], "c": [0, 2]},
                    {"q": "Мой любимый мультик?", "a": ["Кот в сапогах", "Рапунцель", "Кот в сапогах 2", "Холодное сердце"], "c": [1, 2]},
                    {"q": "Моя любимая еда?", "a": ["Долма", "Суши", "Паста", "Рамен"], "c": [0, 2]},
                ]
            },
            {
                "title": "РАУНД 2: Проверим твою внимательность",
                "questions": [
                    {"q": "Какого цвета у меня глаза?", "a": ["Зеленые", "Серые", "Голубые", "Карие"], "c": [2]},
                    {"q": "Какого размера одежду я ношу?", "a": ["42 (XS)", "42-44 (XS-S)", "44 (S)", "44-46 (S-M)"], "c": [1]},
                    {"q": "Какого размера у меня нога?", "a": ["37", "38", "39", "40"], "c": [2]},
                    {"q": "Какого цвета я предпочитаю маникюр?", "a": ["Красный", "Черный", "Бежевый", "Дизайн"], "c": [0, 1, 2]},
                    {"q": "Какое пиво я люблю больше?", "a": ["Светлое", "Темное", "Вишневое", "Горькое"], "c": [0]},
                ]
            },
            {
                "title": "РАУНД 3: Мысли как я",
                "questions": [
                    {"q": "Какую машину я выбрала бы?", "a": ["Черного цвета", "Болотного цвета", "Белого цвета", "Красного цвета"], "c": [1]},
                    {"q": "Какой завтрак мне нравится больше?", "a": ["Кофе и все", "Что-нибудь сладкое", "Яичница", "Йогурт"], "c": [1]},
                    {"q": "Какому подарку я обрадовалась бы больше?", "a": ["Цветы", "Игрушку", "Вкусняшка", "Не знаю"], "c": [2]},
                    {"q": "Какой напиток я выберу?", "a": ["Фанту", "Спрайт", "Колу", "Газированную воду"], "c": [2]},
                    {"q": "Какой комплимент я хочу от тебя услышать?", "a": ["Ты самая красивая", "Ты самая умная", "Ты самая смешная", "Ты самая лучшая"], "c": [0, 1, 2, 3]},
                ]
            },
        ]
        
        self.current_round = 0
        self.current_question = 0
        self.correct_in_round = 0
        self.answering = False  # блокировка на время анимации
        
        self.start_round()
    
    def start_round(self):
        """Показывает заголовок раунда и запускает вопросы"""
        round_data = self.rounds[self.current_round]
        self.current_question = 0
        self.correct_in_round = 0
        
        # Скрываем картинку при начале нового раунда
        self.ids.round_image.opacity = 0
        
        self.ids.question_label.text = round_data["title"]
        self.ids.status_label.text = f"Вопросов: {len(round_data['questions'])}"
        self.ids.btn1.text = ""
        self.ids.btn2.text = ""
        self.ids.btn3.text = ""
        self.ids.btn4.text = ""
        
        self.load_question()
    
    def load_question(self, dt=None):
        """Загружает текущий вопрос"""
        round_data = self.rounds[self.current_round]
        
        if self.current_question >= len(round_data["questions"]):
            self.end_round()
            return
        
        q = round_data["questions"][self.current_question]
        self.correct_index = q["c"]
        self.answering = False
        
        self.ids.question_label.text = q["q"]
        self.ids.status_label.text = f"Вопрос {self.current_question + 1}/{len(round_data['questions'])}"
        self.ids.btn1.text = q["a"][0]
        self.ids.btn2.text = q["a"][1]
        self.ids.btn3.text = q["a"][2]
        self.ids.btn4.text = q["a"][3]

        self.ids.btn1.opacity = 1
        self.ids.btn2.opacity = 1
        self.ids.btn3.opacity = 1
        self.ids.btn4.opacity = 1
        
        # Убираем цветной фон
        self.ids.btn1.background_color = (0, 0, 0, 0)
        self.ids.btn2.background_color = (0, 0, 0, 0)
        self.ids.btn3.background_color = (0, 0, 0, 0)
        self.ids.btn4.background_color = (0, 0, 0, 0)
    
    def check_answer(self, index):
        """Проверяет ответ и показывает анимацию"""
        if self.answering:
            return  # заблокировано на время анимации
        
        self.answering = True
        
        if index in self.correct_index:
            # Правильно — зелёный
            self.flash_screen(0, 1, 0)  # зелёный
            self.correct_in_round += 1
            new_score = add_score(1)
            self.ids.score_label.text = f"Баллы: {new_score}"
            self.ids.status_label.text = "Правильно!"
        else:
            # Неправильно — красный
            self.flash_screen(1, 0, 0)  # красный
            new_score = add_score(-1)
            self.ids.score_label.text = f"Баллы: {new_score}"
            self.ids.status_label.text = "Неправильно!"
        
        self.current_question += 1
        Clock.schedule_once(self.load_question, 1)
    
    def flash_screen(self, r, g, b):
        from kivy.graphics import Rectangle, Color
        
        # Берём корневой BoxLayout экрана (первый ребёнок)
        layout = self.children[0]
        
        with layout.canvas.after:  # after — рисуем поверх всего
            Color(r, g, b, 0.5)
            rect = Rectangle(pos=(0, 0), size=self.size)
        
        def remove_flash(dt):
            layout.canvas.after.remove(rect)
        
        Clock.schedule_once(remove_flash, 0.8)
    
    def end_round(self):
        round_data = self.rounds[self.current_round]
        
        # Показываем картинку
        self.ids.round_image.source = f"images/quiz/quiz{self.current_round + 1}.png"
        self.ids.round_image.opacity = 1
        self.ids.round_image.reload()
        
        self.ids.question_label.text = f"Раунд завершён!\nПравильно: {self.correct_in_round}/{len(round_data['questions'])}"
        self.ids.status_label.text = ""
        self.ids.btn1.opacity = 0
        self.ids.btn2.opacity = 0
        self.ids.btn3.opacity = 0
        self.ids.btn4.opacity = 0
        
        self.current_round += 1
        
        if self.current_round >= len(self.rounds):
            self.ids.question_label.text = "Викторина пройдена!"
            self.ids.action_button.text = "ДАЛЕЕ"
        else:
            self.ids.action_button.text = "ДАЛЕЕ"
    
    def button_pressed(self):
        print(f"Quiz: нажата кнопка с текстом: {self.ids.action_button.text}")
        
        if self.ids.action_button.text == "ИГРЫ":
            print("Quiz: перехожу на levels")
            self.manager.current = "levels"
        elif self.ids.action_button.text == "ДАЛЕЕ":
            print(f"Quiz: current_round={self.current_round}, total_rounds={len(self.rounds)}")
            if self.current_round < len(self.rounds):
                self.ids.action_button.text = "ИГРЫ"
                self.start_round()
            else:
                # Все раунды пройдены - игра сыграна (не важно сколько баллов)
                from gameModules.gameProgress import unlock_game  # <-- добавить импорт
                unlock_game("quiz")  # <-- добавить
                print("Quiz: все раунды пройдены, перехожу на rules_runner")
                self.manager.current = "rules_runner"
        else:
            print("Quiz: else - запуск заново")
            self.on_enter()