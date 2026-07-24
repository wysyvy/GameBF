from kivy.uix.screenmanager import Screen
from kivy.properties import NumericProperty, BooleanProperty
from kivy.clock import Clock
from kivy.graphics import Rectangle, Color
from kivy.graphics.texture import Texture
from PIL import Image as PILImage
import random


class PuzzleScreen(Screen):
    time_left = NumericProperty(60)
    game_active = BooleanProperty(False)
    selected_piece = NumericProperty(-1)
    
    def on_enter(self):
        self.time_left = 60
        self.game_active = True
        self.ids.timer_label.text = f"Время: {self.time_left}с"
        self.ids.status_label.text = "Собери пазл!"
        
        # Показываем кнопку "УРОВНИ" во время игры
        self.ids.action_button.text = "ИГРЫ"
        self.ids.action_button.opacity = 1
        self.ids.action_button.disabled = False
        
        self.selected_piece = -1

        from gameModules.gameData import get_score
        if hasattr(self.ids, 'score_label'):
            self.ids.score_label.text = f"Баллы: {get_score()}"
        
        # Параметры пазла
        self.rows = 4
        self.cols = 3
        self.pieces_count = self.rows * self.cols
        
        self.load_photo()
        self.create_pieces()
        self.shuffle_pieces()
        
        board = self.ids.puzzle_board
        # Очищаем старые привязки, если экран открывали несколько раз
        board.unbind(on_touch_down=self.on_board_touch)
        board.bind(on_touch_down=self.on_board_touch)
        
        board.unbind(size=self.draw_photo)
        board.bind(size=self.draw_photo)
        
        self.draw_photo(board, board.size)
        
        if hasattr(self, 'timer_event'):
            Clock.unschedule(self.timer_event)
        self.timer_event = Clock.schedule_interval(self.update_timer, 1)
    
    def load_photo(self):
        board = self.ids.puzzle_board
        board.canvas.clear()
        
        try:
            img = PILImage.open("images/puzzle/puzzle.jpg").convert("RGB")
            
            pw = 340
            ph = int(img.size[1] * (340 / img.size[0]))
            img = img.resize((pw, ph))
            
            self.original_img = img
            self.pw = pw
            self.ph = ph
        except FileNotFoundError:
            print("Ошибка: Не найдено изображение images/puzzle/puzzle.jpg")
            # Можно добавить заглушку или дефолтное поведение
    
    def create_pieces(self):
        """Разбиваем изображение на кусочки"""
        img = self.original_img
        piece_width = self.pw // self.cols
        piece_height = self.ph // self.rows
        
        self.piece_width = piece_width
        self.piece_height = piece_height
        self.pieces = []
        
        for row in range(self.rows):
            for col in range(self.cols):
                left = col * piece_width
                top = row * piece_height
                right = left + piece_width
                bottom = top + piece_height
                
                piece_img = img.crop((left, top, right, bottom))
                
                data = piece_img.tobytes()
                texture = Texture.create(
                    size=(piece_width, piece_height), 
                    colorfmt='rgb', 
                    bufferfmt='ubyte'
                )
                texture.blit_buffer(data, colorfmt='rgb', bufferfmt='ubyte')
                texture.flip_vertical()
                
                correct_pos = row * self.cols + col
                
                self.pieces.append({
                    'texture': texture,
                    'correct_pos': correct_pos,
                    'current_pos': correct_pos,
                    'locked': False,
                })
    
    def shuffle_pieces(self):
        """Перемешиваем позиции кусочков"""
        positions = list(range(self.pieces_count))
        random.shuffle(positions)
        
        for i, piece in enumerate(self.pieces):
            piece['current_pos'] = positions[i]
            piece['locked'] = False
    
    def get_piece_rect(self, piece, board_size):
        """Вычисляет прямоугольник для отрисовки кусочка на доске"""
        w, h = board_size
        
        scale_w = w * 0.97 / self.pw
        scale_h = h * 0.97 / self.ph
        scale = min(scale_w, scale_h)
        
        pw = self.pw * scale
        ph = self.ph * scale
        
        x_offset = (w - pw) // 2 + 45
        y_offset = (h - ph) // 2 + 215
        
        pos = piece['current_pos']
        col = pos % self.cols
        row = pos // self.cols
        
        piece_w = (pw / self.cols)
        piece_h = (ph / self.rows)
        
        x = x_offset + col * piece_w
        y = y_offset + (self.rows - 1 - row) * piece_h
        
        return (x, y, piece_w, piece_h)
    
    def draw_photo(self, board, size):
        board.canvas.clear()
        
        if not hasattr(self, 'pieces'):
            return
        
        with board.canvas:
            for i, piece in enumerate(self.pieces):
                x, y, pw, ph = self.get_piece_rect(piece, size)
                
                if i == self.selected_piece:
                    Color(97/255, 120/255, 145/255, 0.6)
                else:
                    Color(1, 1, 1, 1)
                
                Rectangle(
                    texture=piece['texture'],
                    pos=(x, y),
                    size=(pw, ph)
                )
    
    def on_board_touch(self, instance, touch):
        """Обработка касаний на доске пазла"""
        if not self.game_active:
            return False
        
        if touch.button != 'left':
            return False
        
        board = self.ids.puzzle_board
        x, y = touch.pos
        board_size = board.size
        
        # Находим, на какой кусочек нажали
        clicked_piece = None
        for i, piece in enumerate(self.pieces):
            px, py, pw, ph = self.get_piece_rect(piece, board_size)
            if px <= x <= px + pw and py <= y <= py + ph:
                clicked_piece = i
                break
        
        if clicked_piece is not None:
            # Если кусочек зафиксирован, игнорируем клик
            if self.pieces[clicked_piece]['locked']:
                self.selected_piece = -1
                self.draw_photo(board, board_size)
                return True
            
            if self.selected_piece == -1:
                # Первый выбор
                self.selected_piece = clicked_piece
            else:
                # Если выбранный кусочек зафиксирован, сбрасываем выбор
                if self.pieces[self.selected_piece]['locked']:
                    self.selected_piece = -1
                    self.draw_photo(board, board_size)
                    return True
                
                # Меняем местами кусочки
                if self.selected_piece != clicked_piece:
                    pos1 = self.pieces[self.selected_piece]['current_pos']
                    pos2 = self.pieces[clicked_piece]['current_pos']
                    
                    self.pieces[self.selected_piece]['current_pos'] = pos2
                    self.pieces[clicked_piece]['current_pos'] = pos1
                    
                    # Проверяем, встали ли кусочки на свои места
                    self.check_locked_pieces()
                    
                    # Проверяем, собран ли пазл
                    if self.check_win():
                        self.handle_win()
                
                self.selected_piece = -1
            
            # Перерисовываем доску
            self.draw_photo(board, board_size)
            return True
        
        return False
    
    def check_locked_pieces(self):
        """Проверяет и фиксирует кусочки, которые встали на свои места"""
        for piece in self.pieces:
            if piece['current_pos'] == piece['correct_pos']:
                piece['locked'] = True
    
    def check_win(self):
        """Проверяет, все ли кусочки на своих местах"""
        for piece in self.pieces:
            if piece['current_pos'] != piece['correct_pos']:
                return False
        return True
    
    def handle_win(self):
        """Победа: показываем экран win"""
        self.game_active = False
        Clock.unschedule(self.timer_event)

        from gameModules.gameData import add_score, get_score
        from gameModules.gameProgress import unlock_game
        new_score = add_score(1)
        print(f"Победа в пазле! Баллы: {new_score}")
        
        # Разблокируем игру (сыграна)
        unlock_game("puzzle")

        win_screen = self.manager.get_screen("win")
        if not win_screen:
            print("Ошибка: экран 'win' не найден в менеджере!")
            return

        win_screen.win_title = "Собрал)"
        win_screen.next_screen = "rules_quiz"
        
        from PIL import Image as PILImage
        from kivy.graphics.texture import Texture
        try:
            img = PILImage.open("images/win.png").convert("RGBA")
            data = img.tobytes()
            tex = Texture.create(size=img.size, colorfmt='rgba', bufferfmt='ubyte')
            tex.blit_buffer(data, colorfmt='rgba', bufferfmt='ubyte')
            tex.flip_vertical()
            win_screen.win_image_texture = tex
        except Exception as e:
            print(f"Не удалось загрузить картинку победы: {e}")
            win_screen.win_image_texture = None

        self.manager.current = "win"

    def update_timer(self, dt):
        if self.game_active:
            self.time_left -= 1
            self.ids.timer_label.text = f"Время: {self.time_left}с"
            
            if self.time_left <= 0:
                self.handle_lose()
    
    def handle_lose(self):
        """Логика проигрыша"""
        self.game_active = False
        if hasattr(self, 'timer_event'):
            Clock.unschedule(self.timer_event)
        
        from gameModules.gameData import add_score, get_score
        from gameModules.gameProgress import unlock_game
        new_score = add_score(-1)
        print(f"Проигрыш в пазле! Баллы: {new_score}")
        
        # Разблокируем игру (сыграна)
        unlock_game("puzzle")
        
        lose_screen = self.manager.get_screen("lose")
        
        if lose_screen:
            lose_screen.lose_title = "Не собрал("
            lose_screen.next_screen = "rules_quiz"
            
            from PIL import Image as PILImage
            from kivy.graphics.texture import Texture
            try:
                img = PILImage.open("images/lose.png").convert("RGBA")
                data = img.tobytes()
                tex = Texture.create(size=img.size, colorfmt='rgba', bufferfmt='ubyte')
                tex.blit_buffer(data, colorfmt='rgba', bufferfmt='ubyte')
                tex.flip_vertical()
                lose_screen.lose_image_texture = tex
            except Exception as e:
                print(f"Не удалось загрузить картинку: {e}")
                lose_screen.lose_image_texture = None
        else:
            print("Ошибка: Экран 'lose' не найден в менеджере!")
            return

        self.manager.current = "lose"
    
    def button_pressed(self):
        print(f"Puzzle: нажата кнопка с текстом: {self.ids.action_button.text}")
        
        if self.ids.action_button.text == "ИГРЫ":
            self.game_active = False
            if hasattr(self, 'timer_event'):
                Clock.unschedule(self.timer_event)
            self.manager.current = "levels"
            
        elif self.ids.action_button.text == "ДАЛЕЕ":
            self.manager.current = "rules_quiz"