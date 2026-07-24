from kivy.uix.screenmanager import Screen
from kivy.properties import NumericProperty, BooleanProperty
from kivy.clock import Clock
from kivy.graphics import Rectangle, Color
from gameModules.gameData import get_score, add_score
from kivy.metrics import dp
from PIL import Image as PILImage, ImageOps
from kivy.graphics.texture import Texture
from kivy.uix.label import Label
from kivy.uix.floatlayout import FloatLayout
import random
import math
import os


class RunnerScreen(Screen):
    game_active = BooleanProperty(False)
    game_started = BooleanProperty(False)
    finish_wait_time = NumericProperty(0)
    fireworks_started = BooleanProperty(False)
    
    def on_enter(self):
        self.ids.score_label.text = f"Баллы: {get_score()}"
        self.ids.action_button.opacity = 0
        self.ids.action_button.disabled = True
        self.ids.timer_label.text = "Беги!"
        
        self.game_active = False
        self.game_started = False
        self.finish_wait_time = 0
        self.fireworks_started = False
        self.player_y = 0
        self.player_vy = 0
        self.gravity = -2000
        self.jump_speed = 950
        self.jumps_left = 2
        self.is_jumping = False
        self.obstacles = []
        self.distance = 0
        self.spawn_timer = 0
        self.next_spawn = 1.5
        
        self.setup_game()
        self.show_start_overlay()
        
        if hasattr(self, 'update_event'):
            Clock.unschedule(self.update_event)
    
    def show_start_overlay(self):
        area = self.ids.game_area
        
        self.overlay_layout = FloatLayout(size=area.size, pos=(0, 0))
        
        with self.overlay_layout.canvas:
            Color(0, 0, 0, 0.6)
            self.overlay_rect = Rectangle(pos=(0, 0), size=area.size)
        
        self.start_label = Label(
            text="Нажми на экран\nдля начала игры",
            font_size="20sp",
            color=(213/255, 184/255, 147/255, 1),
            font_name="fonts/HMPR.ttf",
            halign="center",
            valign="middle",
            size=area.size,
            pos=(0, 0),
            bold=True
        )
        self.overlay_layout.add_widget(self.start_label)
        area.add_widget(self.overlay_layout)
    
    def remove_start_overlay(self):
        area = self.ids.game_area
        if hasattr(self, 'overlay_layout') and self.overlay_layout:
            area.remove_widget(self.overlay_layout)
            self.overlay_layout = None
        self.start_label = None
    
    def setup_game(self):
        area = self.ids.game_area
        area.canvas.clear()
        area.canvas.before.clear()
        
        scale = area.width / 360
        self.scale = scale
        self.speed = 300 * scale
        self.ground_y = 20 * scale
        
        # Фон - с проверкой существования файла
        try:
            bg_img = PILImage.open("images/runner/bg_runner.jpg").convert("RGB")
            bg_data = bg_img.tobytes()
            self.bg_tex = Texture.create(size=bg_img.size, colorfmt='rgb', bufferfmt='ubyte')
            self.bg_tex.blit_buffer(bg_data, colorfmt='rgb', bufferfmt='ubyte')
            self.bg_tex.flip_vertical()
            
            with area.canvas.before:
                Color(1, 1, 1, 1)
                Rectangle(texture=self.bg_tex, pos=(0, 0), size=(area.width, area.height))
        except Exception as e:
            print(f"Ошибка загрузки фона: {e}")
            # Запасной вариант - просто цвет
            with area.canvas.before:
                Color(0.2, 0.3, 0.4, 1)
                Rectangle(pos=(0, 0), size=(area.width, area.height))
        
        # Персонаж
        try:
            player_img = PILImage.open("images/runner/kolyaRunner.png")
            player_img = ImageOps.exif_transpose(player_img).convert("RGBA")
            player_data = player_img.tobytes()
            player_tex = Texture.create(size=player_img.size, colorfmt='rgba', bufferfmt='ubyte')
            player_tex.blit_buffer(player_data, colorfmt='rgba', bufferfmt='ubyte')
            player_tex.flip_vertical()
            
            self.player_size = (player_img.width * scale * 0.07, player_img.height * scale * 0.07)
        except Exception as e:
            print(f"Ошибка загрузки персонажа: {e}")
            # Запасной вариант - квадрат
            player_tex = None
            self.player_size = (50 * scale, 50 * scale)
        
        self.player_x = 30 * scale
        self.player_y = self.ground_y
        
        with area.canvas:
            Color(1, 1, 1, 1)
            if player_tex:
                self.player_rect = Rectangle(texture=player_tex, pos=(self.player_x, self.player_y), size=self.player_size)
            else:
                Color(0, 1, 0, 1)
                self.player_rect = Rectangle(pos=(self.player_x, self.player_y), size=self.player_size)
                Color(1, 1, 1, 1)
        
        # Финишная фигура
        self.finish_x = 8000 * scale  # уменьшил дистанцию для телефона
        
        try:
            finish_img = PILImage.open("images/runner/ritaRunner.png")
            finish_img = ImageOps.exif_transpose(finish_img).convert("RGBA")
            finish_data = finish_img.tobytes()
            self.finish_tex = Texture.create(size=finish_img.size, colorfmt='rgba', bufferfmt='ubyte')
            self.finish_tex.blit_buffer(finish_data, colorfmt='rgba', bufferfmt='ubyte')
            self.finish_tex.flip_vertical()
            
            aspect_ratio = finish_img.width / finish_img.height
            finish_height = self.player_size[1]
            finish_width = finish_height * aspect_ratio
        except Exception as e:
            print(f"Ошибка загрузки финиша: {e}")
            self.finish_tex = None
            finish_width = self.player_size[0]
            finish_height = self.player_size[1]
        
        with area.canvas:
            Color(1, 1, 1, 1)
            if self.finish_tex:
                self.finish_rect = Rectangle(
                    texture=self.finish_tex, 
                    pos=(self.finish_x, self.ground_y), 
                    size=(finish_width, finish_height)
                )
            else:
                Color(1, 0, 0, 1)
                self.finish_rect = Rectangle(
                    pos=(self.finish_x, self.ground_y), 
                    size=(finish_width, finish_height)
                )
                Color(1, 1, 1, 1)
    
    def spawn_obstacle(self):
        area = self.ids.game_area
        x = area.width
        
        obs_num = random.randint(1, 3)
        try:
            obs_img = PILImage.open(f"images/runner/obs{obs_num}.PNG")
            obs_img = ImageOps.exif_transpose(obs_img).convert("RGBA")
            obs_data = obs_img.tobytes()
            obs_tex = Texture.create(size=obs_img.size, colorfmt='rgba', bufferfmt='ubyte')
            obs_tex.blit_buffer(obs_data, colorfmt='rgba', bufferfmt='ubyte')
            obs_tex.flip_vertical()
        except Exception as e:
            # Запасной вариант - квадрат
            obs_tex = None
        
        scale = self.scale
        sizes = {1: 0.05, 2: 0.06, 3: 0.065}
        size_mult = sizes.get(obs_num, 0.03)
        
        if obs_tex:
            w = obs_img.width * scale * size_mult
            h = obs_img.height * scale * size_mult
        else:
            w = 30 * scale
            h = 30 * scale
        
        if random.random() < 0.25:
            gap = random.randint(2, 10) * scale
            with area.canvas:
                Color(1, 1, 1, 1)
                if obs_tex:
                    rect1 = Rectangle(texture=obs_tex, pos=(x, self.ground_y), size=(w, h))
                    rect2 = Rectangle(texture=obs_tex, pos=(x + w + gap, self.ground_y), size=(w, h))
                else:
                    Color(1, 0, 0, 1)
                    rect1 = Rectangle(pos=(x, self.ground_y), size=(w, h))
                    rect2 = Rectangle(pos=(x + w + gap, self.ground_y), size=(w, h))
                    Color(1, 1, 1, 1)
            self.obstacles.append({'rect': rect1, 'x': x, 'width': w, 'height': h})
            self.obstacles.append({'rect': rect2, 'x': x + w + gap, 'width': w, 'height': h})
        else:
            with area.canvas:
                Color(1, 1, 1, 1)
                if obs_tex:
                    rect = Rectangle(texture=obs_tex, pos=(x, self.ground_y), size=(w, h))
                else:
                    Color(1, 0, 0, 1)
                    rect = Rectangle(pos=(x, self.ground_y), size=(w, h))
                    Color(1, 1, 1, 1)
            self.obstacles.append({'rect': rect, 'x': x, 'width': w, 'height': h})
    
    def update(self, dt):
        if not self.game_active:
            return
        
        area = self.ids.game_area
        
        # Если игрок ещё не дошёл до финиша
        if self.distance < self.finish_x - 120 * self.scale:
            # Обычное движение
            self.player_vy += self.gravity * dt
            self.player_y += self.player_vy * dt
            
            if self.player_y < self.ground_y:
                self.player_y = self.ground_y
                self.player_vy = 0
                self.is_jumping = False
                self.jumps_left = 2
            
            self.player_rect.pos = (self.player_x, self.player_y)
            
            # Препятствия заканчиваются за 800 пикселей до финиша
            if self.distance < (self.finish_x - 800 * self.scale):
                self.spawn_timer += dt
                if self.spawn_timer > self.next_spawn:
                    self.spawn_timer = 0
                    self.spawn_obstacle()
                    self.next_spawn = random.uniform(1.5, 3.0)
            
            # Двигаем препятствия
            for obs in self.obstacles[:]:
                obs['x'] -= self.speed * dt
                obs['rect'].pos = (obs['x'], self.ground_y)
                
                px = self.player_x + self.player_size[0] * 0.25
                py = self.player_y + self.player_size[1] * 0.1
                pw = self.player_size[0] * 0.5
                ph = self.player_size[1] * 0.8
                
                if (px < obs['x'] + obs['width'] and
                    px + pw > obs['x'] and
                    py < self.ground_y + obs['height'] and
                    py + ph > self.ground_y):
                    self.game_over(False)
                    return
                
                if obs['x'] < -obs['width']:
                    area.canvas.remove(obs['rect'])
                    self.obstacles.remove(obs)
            
            self.distance += self.speed * dt
        else:
            # Игрок на финише
            self.player_rect.pos = (self.player_x, self.player_y)
            
            if not self.fireworks_started:
                self.fireworks()
                self.fireworks_started = True
                self.ids.timer_label.text = "Финиш!"
            
            self.finish_wait_time += dt
            
            if self.finish_wait_time >= 1.5:
                self.game_over(True)
                return
        
        # Обновляем позицию финишной фигуры
        if hasattr(self, 'finish_rect'):
            self.finish_rect.pos = (self.finish_x - self.distance, self.ground_y)
    
    def on_touch_down(self, touch):
        if not self.game_active and not self.game_started:
            area = self.ids.game_area
            if area.collide_point(*touch.pos):
                self.start_game()
                return True
            return False
        
        if not self.game_active:
            if self.ids.action_button.collide_point(*touch.pos):
                self.button_pressed()
                return True
            return False
        
        if self.jumps_left > 0:
            self.player_vy = self.jump_speed
            self.jumps_left -= 1
            self.is_jumping = True
            return True
        
        return False
    
    def start_game(self):
        self.remove_start_overlay()
        self.game_started = True
        self.game_active = True
        
        if hasattr(self, 'update_event'):
            Clock.unschedule(self.update_event)
        self.update_event = Clock.schedule_interval(self.update, 1/60)

    def fireworks(self):
        """Запускает фейерверки"""
        try:
            area = self.ids.game_area
            colors = [
                (37/255, 52/255, 79/255), (97/255, 120/255, 145/255), (213/255, 184/255, 147/255),
                (111/255, 77/255, 56/255), (99/255, 32/255, 36/255)
            ]
            self.particles = []
            
            for _ in range(6):
                cx = random.uniform(50, 310) * self.scale
                cy = random.uniform(150, 450) * self.scale
                for _ in range(20):
                    angle = random.uniform(0, 6.28)
                    speed = random.uniform(80, 200) * self.scale
                    vx = speed * math.cos(angle)
                    vy = speed * math.sin(angle)
                    color = random.choice(colors)
                    size = random.uniform(5, 12) * self.scale
                    rect = Rectangle(pos=(cx, cy), size=(size, size))
                    area.canvas.add(Color(*color, 1))
                    area.canvas.add(rect)
                    area.canvas.add(Color(1, 1, 1, 1))
                    self.particles.append({'rect': rect, 'x': cx, 'y': cy, 'vx': vx, 'vy': vy, 'life': 2.0})
            
            def update_particles(dt):
                for p in self.particles[:]:
                    p['vy'] -= 300 * self.scale * dt
                    p['x'] += p['vx'] * dt
                    p['y'] += p['vy'] * dt
                    p['life'] -= dt
                    if p['life'] <= 0:
                        area.canvas.remove(p['rect'])
                        self.particles.remove(p)
                    else:
                        p['rect'].pos = (p['x'], p['y'])
                if self.particles:
                    Clock.schedule_once(update_particles, 1/30)
            Clock.schedule_once(update_particles, 1/30)
        except Exception as e:
            print(f"Ошибка в фейерверках: {e}")

    def _go_to_win(self, dt):
        """Переход на экран победы"""
        try:
            win_screen = self.manager.get_screen("win")
            if win_screen:
                win_screen.win_title = "Добежал)"
                win_screen.next_screen = "rules_memory"
                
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
            else:
                print("Ошибка: экран 'win' не найден")
        except Exception as e:
            print(f"Ошибка перехода на win: {e}")

    def game_over(self, won):
        self.game_active = False
        if hasattr(self, 'update_event'):
            Clock.unschedule(self.update_event)
        
        try:
            from gameModules.gameProgress import unlock_game
            
            if won:
                new_score = add_score(1)
                self.ids.score_label.text = f"Баллы: {new_score}"
                unlock_game("runner")
                self._go_to_win(None)
            else:
                new_score = add_score(-1)
                print(f"Проигрыш в бегалке! Баллы: {new_score}")
                unlock_game("runner")
                
                lose_screen = self.manager.get_screen("lose")
                if lose_screen:
                    lose_screen.lose_title = "Не перепрыгнул("
                    lose_screen.next_screen = "rules_memory"
                    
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
        except Exception as e:
            print(f"Ошибка в game_over: {e}")
    
    def button_pressed(self):
        if self.ids.action_button.text == "НАЗАД":
            self.manager.current = "main"
        elif self.ids.action_button.text == "ДАЛЕЕ":
            self.manager.current = "rules_memory"