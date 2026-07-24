from kivy.uix.screenmanager import Screen
from kivy.uix.button import Button
from kivy.clock import Clock
from gameModules.gameData import get_score, add_score
import random


class MemoryScreen(Screen):
    def on_enter(self):
        self.ids.score_label.text = f"Баллы: {get_score()}"
        self.ids.action_button.opacity = 0
        self.ids.action_button.disabled = True
        self.ids.status_label.text = "Найди все пары!"
        
        self.matches_found = 0
        self.flipped = []
        self.can_click = True
        self.game_finished = False
        
        self.ids.card_grid.clear_widgets()
        self.create_cards()
    
    def create_cards(self):
        from kivy.graphics.texture import Texture
        from kivy.graphics import Color, Rectangle
        from PIL import Image as PILImage, ImageOps
        
        # Загрузка с защитой
        try:
            back_img = PILImage.open("images/mem/card_back.jpg")
            back_img = ImageOps.exif_transpose(back_img).convert("RGB")
            back_data = back_img.tobytes()
            self.back_texture = Texture.create(
                size=(back_img.width, back_img.height),
                colorfmt='rgb', bufferfmt='ubyte'
            )
            self.back_texture.blit_buffer(back_data, colorfmt='rgb', bufferfmt='ubyte')
            self.back_texture.flip_vertical()
        except Exception as e:
            print(f"Ошибка загрузки рубашки: {e}")
            # Создаём заглушку
            self.back_texture = Texture.create(size=(100, 100), colorfmt='rgb', bufferfmt='ubyte')
            data = b'\x80\x80\x80' * 100 * 100
            self.back_texture.blit_buffer(data, colorfmt='rgb', bufferfmt='ubyte')
        
        textures = []
        for i in range(1, 11):
            try:
                img = PILImage.open(f"images/mem/mem{i}.jpg")
                img = ImageOps.exif_transpose(img).convert("RGB")
                data = img.tobytes()
                tex = Texture.create(size=(img.width, img.height), colorfmt='rgb', bufferfmt='ubyte')
                tex.blit_buffer(data, colorfmt='rgb', bufferfmt='ubyte')
                tex.flip_vertical()
                textures.append(tex)
            except Exception as e:
                print(f"Ошибка загрузки mem{i}.jpg: {e}")
                # Заглушка
                tex = Texture.create(size=(100, 100), colorfmt='rgb', bufferfmt='ubyte')
                color = (i * 25 % 256, i * 40 % 256, i * 60 % 256)
                data = bytes(color) * 100 * 100
                tex.blit_buffer(data, colorfmt='rgb', bufferfmt='ubyte')
                textures.append(tex)
        
        card_textures = textures * 2
        random.shuffle(card_textures)
        
        for tex in card_textures:
            btn = Button(
                text="",
                background_normal="",
                background_down="",
                background_color=(0, 0, 0, 0)
            )
            
            with btn.canvas.before:
                Color(1, 1, 1, 1)
                self._draw_card_back(btn, self.back_texture)
            
            btn.tex = tex
            btn.is_flipped = False
            btn.bind(pos=self._update_card, size=self._update_card)
            btn.bind(on_release=self.on_card_click)
            self.ids.card_grid.add_widget(btn)
    
    def _update_card(self, btn, *args):
        if not btn.is_flipped:
            btn.canvas.before.clear()
            self._draw_card_back(btn, self.back_texture)
    
    def _draw_card_back(self, btn, tex):
        from kivy.graphics import Color, Rectangle
        bw, bh = tex.width, tex.height
        w, h = btn.size
        if w == 0 or h == 0 or bw == 0 or bh == 0:
            return
        
        if bw / bh > w / h:
            new_w = int(bh * w / h)
            x = (bw - new_w) // 2
            crop = tex.get_region(x, 0, new_w, bh)
        else:
            new_h = int(bw * h / w)
            y = (bh - new_h) // 2
            crop = tex.get_region(0, y, bw, new_h)
        
        with btn.canvas.before:
            Color(1, 1, 1, 1)
            Rectangle(texture=crop, pos=btn.pos, size=btn.size)
    
    def on_card_click(self, btn):
        if self.game_finished:
            return
        if not self.can_click or btn.is_flipped or len(self.flipped) >= 2:
            return
        
        btn.is_flipped = True
        btn.canvas.before.clear()
        self._draw_card_back(btn, btn.tex)
        
        self.flipped.append(btn)
        if len(self.flipped) == 2:
            self.can_click = False
            Clock.schedule_once(self.check_match, 0.8)

    def check_match(self, dt):
        if self.game_finished:
            return

        btn1, btn2 = self.flipped
        
        if btn1.tex == btn2.tex:
            self.matches_found += 1
            btn1.disabled = True
            btn2.disabled = True
            self.ids.status_label.text = f"Пара найдена! {self.matches_found}/10"
        else:
            btn1.is_flipped = False
            btn2.is_flipped = False
            btn1.canvas.before.clear()
            self._draw_card_back(btn1, self.back_texture)
            btn2.canvas.before.clear()
            self._draw_card_back(btn2, self.back_texture)
        
        self.flipped = []
        self.can_click = True
        
        if self.matches_found == 10:
            self.game_finished = True
            from gameModules.gameData import add_score
            from gameModules.gameProgress import unlock_game
            add_score(1)
            self.ids.score_label.text = f"Баллы: {get_score()}"
            unlock_game("memory")
            
            win_screen = self.manager.get_screen("win")
            if win_screen:
                win_screen.win_title = "Нашел)"
                win_screen.next_screen = "rules_catch"
                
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

    def button_pressed(self):
        if self.ids.action_button.text == "НАЗАД":
            self.manager.current = "main"
        elif self.ids.action_button.text == "ДАЛЕЕ":
            self.manager.current = "rules_catch"
        else:
            self.on_enter()

    def go_to_levels(self):
        self.manager.current = "levels"