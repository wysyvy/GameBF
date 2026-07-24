from kivy.uix.screenmanager import Screen
from kivy.uix.widget import Widget
from kivy.graphics import Rectangle, Color, Ellipse
from kivy.graphics.texture import Texture
from gameModules.gameData import get_score, add_score
from kivy.clock import Clock
from PIL import Image as PILImage, ImageOps
import random


class Basket(Widget):
    def __init__(self, texture, **kwargs):
        super().__init__(**kwargs)
        self.tex = texture
        with self.canvas:
            Color(1, 1, 1, 1)
            self.rect = Rectangle(texture=self.tex, pos=self.pos, size=self.size)
        self.bind(pos=self.update_rect, size=self.update_rect)
        Clock.schedule_once(lambda dt: self.update_rect())

    def update_rect(self, *args):
        if not self.tex:
            return
        tw, th = self.tex.size
        bw, bh = self.size
        if tw == 0 or th == 0 or bw == 0 or bh == 0:
            return

        if tw / th > bw / bh:
            new_w = bw
            new_h = bw * th / tw
        else:
            new_h = bh
            new_w = bh * tw / th

        x = self.x + (bw - new_w) / 2
        y = self.y + (bh - new_h) / 2

        self.rect.pos = (x, y)
        self.rect.size = (new_w, new_h)


class FallingRita(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.tex = None
        with self.canvas:
            Color(1, 0.3, 0.5, 1)
            self.ellipse = Ellipse(pos=self.pos, size=self.size)
        self.bind(pos=self.update_draw, size=self.update_draw)

    def set_texture(self, tex):
        self.tex = tex
        self.canvas.clear()
        with self.canvas:
            Color(1, 1, 1, 1)
            self.rect = Rectangle(texture=self.tex, pos=self.pos, size=self.size)
        self.update_draw()

    def update_draw(self, *args):
        if hasattr(self, 'rect') and self.tex:
            tw, th = self.tex.size
            bw, bh = self.size
            if tw == 0 or th == 0 or bw == 0 or bh == 0:
                return
            
            if tw / th > bw / bh:
                new_w = bw
                new_h = bw * th / tw
            else:
                new_h = bh
                new_w = bh * tw / th
            
            x = self.x + (bw - new_w) / 2
            y = self.y + (bh - new_h) / 2
            
            self.rect.pos = (x, y)
            self.rect.size = (new_w, new_h)

    def get_collision_area(self):
        margin = 0.3
        x = self.x + self.width * margin / 2
        y = self.y + self.height * margin / 2
        w = self.width * (1 - margin)
        h = self.height * (1 - margin)
        return (x, y, w, h)


class FallingBomb(Widget):
    def __init__(self, texture, **kwargs):
        super().__init__(**kwargs)
        self.tex = texture
        with self.canvas:
            Color(1, 1, 1, 1)
            self.rect = Rectangle(texture=self.tex, pos=self.pos, size=self.size)
        self.bind(pos=self.update_rect, size=self.update_rect)
        Clock.schedule_once(lambda dt: self.update_rect())

    def update_rect(self, *args):
        if not self.tex:
            return
        tw, th = self.tex.size
        bw, bh = self.size
        if tw == 0 or th == 0 or bw == 0 or bh == 0:
            return
            
        if tw / th > bw / bh:
            new_w = bw
            new_h = bw * th / tw
        else:
            new_h = bh
            new_w = bh * tw / th
        x = self.x + (bw - new_w) / 2
        y = self.y + (bh - new_h) / 2
        self.rect.pos = (x, y)
        self.rect.size = (new_w, new_h)

    def get_collision_area(self):
        margin = 0.5
        x = self.x + self.width * margin / 2
        y = self.y + self.height * margin / 2
        w = self.width * (1 - margin)
        h = self.height * (1 - margin)
        return (x, y, w, h)


class CatchScreen(Screen):
    def on_enter(self):
        area = self.ids.game_area
        area.canvas.before.clear()
        with area.canvas.before:
            from kivy.graphics import Color, Rectangle
            Color(1, 1, 1, 1)
            Rectangle(source="images/catch/fon.jpg", pos=area.pos, size=area.size)
        
        self.ids.score_label.text = f"Баллы: {get_score()}"
        self.ids.status_label.text = "Лови меня!"
        self.ids.action_button.opacity = 0
        self.ids.action_button.disabled = True

        self.caught = 0
        self.lives = 3

        area = self.ids.game_area
        area.clear_widgets()

        # Адаптивные размеры
        size = min(area.width * 0.5, 250)
        heart_size = min(area.width * 0.12, 50)
        falling_size = min(area.width * 0.35, 220)
        bomb_size = min(area.width * 0.25, 120)

        # 1. Корзина (Коля)
        try:
            basket_img = PILImage.open("images/catch/kolya.png").convert("RGBA")
            basket_data = basket_img.tobytes()
            basket_tex = Texture.create(size=basket_img.size, colorfmt='rgba', bufferfmt='ubyte')
            basket_tex.blit_buffer(basket_data, colorfmt='rgba', bufferfmt='ubyte')
            basket_tex.flip_vertical()
        except:
            basket_tex = None

        self.basket = Basket(
            texture=basket_tex,
            size_hint=(None, None),
            size=(size, size),
            pos=(area.width/2 - size/2, 20)
        )
        area.add_widget(self.basket)

        # 2. Сердечки
        try:
            heart_img = PILImage.open("images/catch/heart.png").convert("RGBA")
            heart_data = heart_img.tobytes()
            self.heart_tex = Texture.create(size=heart_img.size, colorfmt='rgba', bufferfmt='ubyte')
            self.heart_tex.blit_buffer(heart_data, colorfmt='rgba', bufferfmt='ubyte')
            self.heart_tex.flip_vertical()
        except:
            self.heart_tex = None

        # 3. Рита
        try:
            rita_img = PILImage.open("images/catch/rita.png").convert("RGBA")
            rita_data = rita_img.tobytes()
            self.rita_tex = Texture.create(size=rita_img.size, colorfmt='rgba', bufferfmt='ubyte')
            self.rita_tex.blit_buffer(rita_data, colorfmt='rgba', bufferfmt='ubyte')
            self.rita_tex.flip_vertical()
        except:
            self.rita_tex = None

        # 4. Бомбы
        self.bomb_textures = []
        for i in range(1, 4):
            try:
                bomb_img = PILImage.open(f"images/catch/bomb{i}.png").convert("RGBA")
                bomb_data = bomb_img.tobytes()
                bomb_tex = Texture.create(size=bomb_img.size, colorfmt='rgba', bufferfmt='ubyte')
                bomb_tex.blit_buffer(bomb_data, colorfmt='rgba', bufferfmt='ubyte')
                bomb_tex.flip_vertical()
                self.bomb_textures.append(bomb_tex)
            except:
                pass
        
        if not self.bomb_textures:
            # Заглушка
            blank_tex = Texture.create(size=(64, 64), colorfmt='rgba', bufferfmt='ubyte')
            blank_tex.blit_buffer(b'\xff\x00\x00\xff' * 64 * 64, colorfmt='rgba', bufferfmt='ubyte')
            self.bomb_textures.append(blank_tex)

        # --- Создаём падающие объекты ---
        self.rita = FallingRita(size_hint=(None, None), size=(falling_size, falling_size))
        if self.rita_tex:
            self.rita.set_texture(self.rita_tex)

        self.bomb = FallingBomb(
            texture=self.bomb_textures[0] if self.bomb_textures else None,
            size_hint=(None, None),
            size=(bomb_size, bomb_size),
        )

        self._respawn_rita(area)
        self._respawn_bomb(area)

        area.add_widget(self.rita)
        area.add_widget(self.bomb)

        self._draw_lives()
        Clock.schedule_interval(self.update, 1/60)

    def _draw_lives(self):
        canvas = self.canvas
        if hasattr(self, 'life_rects'):
            for r in self.life_rects:
                canvas.remove(r)
        self.life_rects = []
        heart_size = min(self.width * 0.1, 50)
        if not self.heart_tex:
            return
        for i in range(self.lives):
            x = 20 + i * (heart_size + 10)
            y = self.height - heart_size - 20
            with canvas:
                Color(1, 1, 1, 1)
                r = Rectangle(texture=self.heart_tex, pos=(x, y), size=(heart_size, heart_size))
            self.life_rects.append(r)

    def _respawn_rita(self, area):
        max_x = area.width - self.rita.width
        x = random.uniform(0, max_x) if max_x > 0 else 0
        y = area.height - 80
        self.rita.pos = (x, y)

        if hasattr(self, 'bomb'):
            while abs(self.rita.x - self.bomb.x) < 150 and max_x > 0:
                x = random.uniform(0, max_x)
                self.rita.x = x

    def _respawn_bomb(self, area):
        max_x = area.width - self.bomb.width
        x = random.uniform(0, max_x) if max_x > 0 else 0
        y = area.height - 80
        self.bomb.pos = (x, y)

        if self.bomb_textures:
            random_bomb_tex = random.choice(self.bomb_textures)
            self.bomb.tex = random_bomb_tex
            self.bomb.rect.texture = random_bomb_tex
            self.bomb.update_rect()

        if hasattr(self, 'rita'):
            while abs(self.bomb.x - self.rita.x) < 150 and max_x > 0:
                x = random.uniform(0, max_x)
                self.bomb.x = x

    def update(self, dt):
        area = self.ids.game_area

        self.rita.y -= 3.0
        if self.rita.y < -50:
            self.lives -= 1
            self._draw_lives()
            self.ids.status_label.text = f"Поймано: {self.caught}/10"
            self._respawn_rita(area)
            if self.lives <= 0:
                self.game_over(False)
                return

        self.bomb.y -= 3.2
        if self.bomb.y < -50:
            self._respawn_bomb(area)

        if self._collides_with_area(self.rita, self.basket):
            self.caught += 1
            self.ids.status_label.text = f"Поймано: {self.caught}/10"
            self._respawn_rita(area)
            if self.caught >= 10:
                self.game_over(True)
                return

        if self._collides_with_area(self.bomb, self.basket):
            self.lives -= 1
            self._draw_lives()
            self.ids.status_label.text = f"Поймано: {self.caught}/10"
            self._respawn_bomb(area)
            if self.lives <= 0:
                self.game_over(False)
                return

    def _collides_with_area(self, item, basket):
        ix, iy, iw, ih = item.get_collision_area()
        return (ix < basket.right and
                ix + iw > basket.x and
                iy < basket.top and
                iy + ih > basket.y)

    def on_touch_move(self, touch):
        self.basket.x = touch.x - self.basket.width / 2
        if self.basket.x < 0:
            self.basket.x = 0
        if self.basket.right > self.width:
            self.basket.x = self.width - self.basket.width

    def game_over(self, won):
        Clock.unschedule(self.update)
        self.ids.game_area.clear_widgets()
        self.ids.game_area.canvas.before.clear()

        from gameModules.gameProgress import unlock_game

        if won:
            new_score = add_score(1)
            self.ids.score_label.text = f"Баллы: {new_score}"
            unlock_game("catch")
            
            win_screen = self.manager.get_screen("win")
            if win_screen:
                win_screen.win_title = "Поймал)"
                win_screen.next_screen = "rules_puzzle2"
                self.manager.current = "win"
            else:
                print("Ошибка: экран 'win' не найден")
        else:
            new_score = add_score(-1)
            print(f"Проигрыш в ловилке! Баллы: {new_score}")
            unlock_game("catch")
            
            lose_screen = self.manager.get_screen("lose")
            if lose_screen:
                lose_screen.lose_title = "Не поймал("
                lose_screen.next_screen = "rules_puzzle2"
                self.manager.current = "lose"
            else:
                print("Ошибка: экран 'lose' не найден")

    def button_pressed(self):
        btn_text = self.ids.action_button.text
        if btn_text == "НАЗАД":
            self.manager.current = "main"
        elif btn_text == "ДАЛЕЕ":
            self.manager.current = "rules_puzzle2"
        else:
            self.on_enter()