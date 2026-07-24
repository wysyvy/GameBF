from kivy.uix.screenmanager import Screen
from kivy.properties import NumericProperty, BooleanProperty
from kivy.clock import Clock
from kivy.graphics import Rectangle, Color
from kivy.graphics.texture import Texture
from PIL import Image as PILImage
from PIL import ImageOps
from gameModules.gameData import get_score, add_score
from kivy.metrics import dp
import random


class Puzzle2Screen(Screen):  # <-- ИМЯ КЛАССА ДОЛЖНО БЫТЬ Puzzle2Screen
    game_active = BooleanProperty(False)
    selected_strip = NumericProperty(-1)
    
    def on_enter(self):
        self.game_active = True
        self.ids.status_label.text = "Собери пазл-полоски!"
        
        self.ids.action_button.text = "ИГРЫ"
        self.ids.action_button.opacity = 1
        self.ids.action_button.disabled = False

        self.selected_strip = -1
        
        self.time_left = 30
        self.ids.timer_label.text = f"Время: {self.time_left}с"
        
        board = self.ids.puzzle_board
        board.unbind(on_touch_down=self.on_board_touch)
        board.bind(on_touch_down=self.on_board_touch)
        
        board.unbind(size=self.draw_photo)
        board.bind(size=self.draw_photo)

        if hasattr(self, 'timer_event'):
            Clock.unschedule(self.timer_event)
        self.timer_event = Clock.schedule_interval(self.update_timer, 1)
        
        if hasattr(self.ids, 'score_label'):
            self.ids.score_label.text = f"Баллы: {get_score()}"
        
        self.rows = 6
        self.cols = 1
        
        self.load_photo()
        self.create_strips()
        self.shuffle_strips()
        
        self.draw_photo(board, board.size)

    def update_timer(self, dt):
        if self.game_active:
            self.time_left -= 1
            self.ids.timer_label.text = f"Время: {self.time_left}с"
            
            if self.time_left <= 0:
                self.handle_lose()
    
    def handle_lose(self):
        """Логика проигрыша (время вышло)"""
        self.game_active = False
        if hasattr(self, 'timer_event'):
            Clock.unschedule(self.timer_event)
        
        from gameModules.gameData import add_score, get_score
        from gameModules.gameProgress import unlock_game  # <-- добавить импорт
        new_score = add_score(-1)
        print(f"=== ПАЗЛ2 ПРОИГРЫШ ===")
        print(f"Баллы после вычитания: {new_score}")
        
        # Разблокируем игру (сыграна)
        unlock_game("puzzle2")  # <-- добавить
        
        # Проверяем, набрано ли 20 баллов
        if new_score >= 20:
            print("Переход на final_win")
            self.manager.current = "final_win"
        else:
            print("Переход на final_lose")
            self.manager.current = "final_lose"
    
    def load_photo(self):
        try:
            img = PILImage.open("images/puzzle/puzzle2.jpg")
            img = ImageOps.exif_transpose(img).convert("RGB")
            
            pw = 340
            ph = int(img.size[1] * (340 / img.size[0]))
            img = img.resize((pw, ph))
            
            self.original_img = img
            self.pw = pw
            self.ph = ph
        except FileNotFoundError:
            print("Ошибка: Не найдено изображение images/puzzle/puzzle2.jpg")
    
    def create_strips(self):
        img = self.original_img
        strip_height = self.ph // self.rows
        
        self.strip_height = strip_height
        self.strips = []
        
        for row in range(self.rows):
            top = row * strip_height
            bottom = top + strip_height
            
            strip_img = img.crop((0, top, self.pw, bottom))
            
            data = strip_img.tobytes()
            texture = Texture.create(
                size=(self.pw, strip_height),
                colorfmt='rgb',
                bufferfmt='ubyte'
            )
            texture.blit_buffer(data, colorfmt='rgb', bufferfmt='ubyte')
            texture.flip_vertical()
            
            self.strips.append({
                'texture': texture,
                'correct_pos': row,
                'current_pos': row,
                'locked': False,
            })
    
    def shuffle_strips(self):
        n = self.rows
        positions = list(range(n))

        while True:
            random.shuffle(positions)
            if all(positions[i] != i for i in range(n)):
                break

        for i, strip in enumerate(self.strips):
            strip['current_pos'] = positions[i]
            strip['locked'] = False

    def get_strip_rect(self, strip, board_size):
        w, h = board_size
        
        scale_w = w * 0.97 / self.pw
        scale_h = h * 0.97 / self.ph
        scale = min(scale_w, scale_h)
        
        pw = self.pw * scale
        ph = self.ph * scale
        
        x_offset = (w - pw) // 2 + 45
        y_offset = (h - ph) // 2 + 160
        
        row = strip['current_pos']
        strip_h = ph / self.rows
        
        x = x_offset
        y = y_offset + (self.rows - 1 - row) * strip_h
        
        return (x, y, pw, strip_h)
    
    def draw_photo(self, board, size):
        board.canvas.clear()
        
        if not hasattr(self, 'strips'):
            return
        
        with board.canvas:
            for i, strip in enumerate(self.strips):
                x, y, pw, ph = self.get_strip_rect(strip, size)
                
                if i == self.selected_strip:
                    Color(97/255, 120/255, 145/255, 0.6)
                else:
                    Color(1, 1, 1, 1)
                
                Rectangle(
                    texture=strip['texture'],
                    pos=(x, y),
                    size=(pw, ph)
                )
    
    def on_board_touch(self, instance, touch):
        if not self.game_active:
            return False
        
        if touch.button != 'left':
            return False
        
        board = self.ids.puzzle_board
        x, y = touch.pos
        board_size = board.size
        
        clicked_strip = None
        for i, strip in enumerate(self.strips):
            sx, sy, sw, sh = self.get_strip_rect(strip, board_size)
            if sx <= x <= sx + sw and sy <= y <= sy + sh:
                clicked_strip = i
                break
        
        if clicked_strip is not None:
            if self.strips[clicked_strip]['locked']:
                self.selected_strip = -1
                self.draw_photo(board, board_size)
                return True
            
            if self.selected_strip == -1:
                self.selected_strip = clicked_strip
            else:
                if self.strips[self.selected_strip]['locked']:
                    self.selected_strip = -1
                    self.draw_photo(board, board_size)
                    return True
                
                if self.selected_strip != clicked_strip:
                    pos1 = self.strips[self.selected_strip]['current_pos']
                    pos2 = self.strips[clicked_strip]['current_pos']
                    
                    self.strips[self.selected_strip]['current_pos'] = pos2
                    self.strips[clicked_strip]['current_pos'] = pos1
                    
                    self.check_locked_strips()
                    
                    if self.check_win():
                        self.handle_win()
                
                self.selected_strip = -1
            
            self.draw_photo(board, board_size)
            return True
        
        return False
    
    def check_locked_strips(self):
        for strip in self.strips:
            if strip['current_pos'] == strip['correct_pos']:
                strip['locked'] = True
    
    def check_win(self):
        for strip in self.strips:
            if strip['current_pos'] != strip['correct_pos']:
                return False
        return True
    
    def handle_win(self):
        """Победа: проверяем количество баллов"""
        self.game_active = False
        if hasattr(self, 'timer_event'):
            Clock.unschedule(self.timer_event)
        
        from gameModules.gameData import add_score, get_score
        from gameModules.gameProgress import unlock_game  # <-- добавить импорт
        new_score = add_score(1)
        print(f"=== ПАЗЛ2 ПОБЕДА ===")
        print(f"Баллы после добавления: {new_score}")
        
        # Разблокируем игру (сыграна)
        unlock_game("puzzle2")  # <-- добавить
        
        # Проверяем, набрано ли 20 баллов
        if new_score >= 20:
            print("Переход на final_win")
            self.manager.current = "final_win"
        else:
            print("Переход на final_lose")
            self.manager.current = "final_lose"
    
    def button_pressed(self):
        btn_text = self.ids.action_button.text
        
        if btn_text == "ИГРЫ":
            self.game_active = False
            if hasattr(self, 'timer_event'):
                Clock.unschedule(self.timer_event)
            self.manager.current = "levels"
            
        elif btn_text == "НАЗАД":
            self.manager.current = "main"
            
        elif btn_text == "ДАЛЕЕ":
            self.manager.current = "main"