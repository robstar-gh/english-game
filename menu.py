import pygame
import random
import os


class Particle:
    def __init__(self, w, h):
        self.reset(w, h, spawn_top=False)

    def reset(self, w, h, spawn_top=False):
        self.x = random.uniform(0, w)
        self.y = random.uniform(-20, 0) if spawn_top else random.uniform(0, h)
        self.r = random.uniform(0.8, 2.2)
        self.vx = random.uniform(-0.15, 0.15)
        self.vy = random.uniform(0.25, 0.9)
        self.a = random.randint(40, 120)

    def update(self, w, h):
        self.x += self.vx
        self.y += self.vy

        if self.y > h + 10 or self.x < -10 or self.x > w + 10:
            self.reset(w, h, spawn_top=True)

    def draw(self, surf):
        s = pygame.Surface((int(self.r * 6) + 2, int(self.r * 6) + 2), pygame.SRCALPHA)
        cx, cy = s.get_width() // 2, s.get_height() // 2

        pygame.draw.circle(s, (255, 255, 255, self.a), (cx, cy), max(1, int(self.r)))
        pygame.draw.circle(s, (255, 255, 255, max(0, self.a // 3)), (cx, cy), max(1, int(self.r * 2)))

        surf.blit(s, (self.x, self.y))


class CardGhost:
    """Very subtle drifting card silhouettes (rounded rectangles)."""
    def __init__(self, w, h):
        self.reset(w, h, spawn_edge=False)

    def reset(self, w, h, spawn_edge=True):
        if spawn_edge:
            side = random.choice(["left", "right", "top", "bottom"])
            if side == "left":
                self.x = random.uniform(-120, -30)
                self.y = random.uniform(0, h)
            elif side == "right":
                self.x = random.uniform(w + 30, w + 120)
                self.y = random.uniform(0, h)
            elif side == "top":
                self.x = random.uniform(0, w)
                self.y = random.uniform(-120, -30)
            else:
                self.x = random.uniform(0, w)
                self.y = random.uniform(h + 30, h + 120)
        else:
            self.x = random.uniform(0, w)
            self.y = random.uniform(0, h)

        base_w = random.uniform(22, 44)
        base_h = base_w * random.uniform(1.35, 1.55)
        self.cw = int(base_w)
        self.ch = int(base_h)
        self.rounding = max(6, int(self.cw * 0.28))

        self.vx = random.uniform(-0.12, 0.12)
        self.vy = random.uniform(0.06, 0.22)

        self.angle = random.uniform(-14, 14)
        self.ang_v = random.uniform(-0.04, 0.04)

        self.alpha = random.randint(14, 28)

        depth = random.uniform(0.85, 1.35)
        self.vx *= depth
        self.vy *= depth
        self.alpha = int(self.alpha * (1.20 - (depth - 0.85) * 0.55))

    def update(self, w, h):
        self.x += self.vx
        self.y += self.vy
        self.angle += self.ang_v

        if self.x < -180 or self.x > w + 180 or self.y < -180 or self.y > h + 180:
            self.reset(w, h, spawn_edge=True)

    def draw(self, surf):
        # draw card on alpha surface then rotate
        s = pygame.Surface((self.cw + 18, self.ch + 18), pygame.SRCALPHA)
        r = pygame.Rect(9, 9, self.cw, self.ch)

        # super subtle fill + outline
        pygame.draw.rect(s, (255, 255, 255, max(0, self.alpha - 10)), r, border_radius=self.rounding)
        pygame.draw.rect(s, (255, 255, 255, self.alpha), r, 1, border_radius=self.rounding)

        # tiny top highlight line (looks like glossy card)
        pygame.draw.line(
            s,
            (255, 255, 255, max(0, self.alpha - 6)),
            (r.left + 6, r.top + 8),
            (r.right - 8, r.top + 8),
            1,
        )

        s = pygame.transform.rotozoom(s, self.angle, 1.0)
        surf.blit(s, (self.x, self.y))


class UIButton:
    def __init__(self, x, y, w, h, text):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text

        self.was_hovered = False
        self.hover_sound = None
        self.click_sound = None

    def draw(self, surface, font, accent=(70, 120, 255)):
        mouse = pygame.mouse.get_pos()
        hovered = self.rect.collidepoint(mouse)
        pressed = hovered and pygame.mouse.get_pressed(num_buttons=3)[0]

        if hovered and not self.was_hovered:
            if self.hover_sound:
                self.hover_sound.play()
        self.was_hovered = hovered

        r = self.rect.copy()
        if pressed:
            r.y += 2

        shadow = r.move(0, 8)
        pygame.draw.rect(surface, (0, 0, 0), shadow, border_radius=18)

        bg = (30, 32, 40) if not hovered else (38, 41, 52)
        pygame.draw.rect(surface, bg, r, border_radius=18)

        border_color = accent if hovered else (80, 85, 105)
        pygame.draw.rect(surface, border_color, r, 2, border_radius=18)

        inner = r.inflate(-10, -10)
        pygame.draw.rect(surface, (255, 255, 255), inner, 1, border_radius=14)

        txt = font.render(self.text, True, (235, 238, 245))
        sh = font.render(self.text, True, (10, 10, 14))
        c = txt.get_rect(center=r.center)
        surface.blit(sh, c.move(0, 2))
        surface.blit(txt, c)

    def clicked(self, event):
        if (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.rect.collidepoint(event.pos)
        ):
            if self.click_sound:
                self.click_sound.play()
            return True
        return False


class MainMenu:
    def __init__(self, screen):
        self.screen = screen
        self.title_font = pygame.font.SysFont(None, 64)
        self.ui_font = pygame.font.SysFont(None, 34)
        self.small = pygame.font.SysFont(None, 24)

        self.accent = (70, 120, 255)

        self.start_btn = UIButton(240, 260, 320, 64, "Start")
        self.quit_btn = UIButton(240, 340, 320, 64, "Quit")

        base = os.path.dirname(__file__)
        self.hover_snd = pygame.mixer.Sound(os.path.join(base, "sounds", "hover.mp3"))
        self.click_snd = pygame.mixer.Sound(os.path.join(base, "sounds", "click.mp3"))

        self.start_btn.hover_sound = self.hover_snd
        self.quit_btn.hover_sound = self.hover_snd
        self.start_btn.click_sound = self.click_snd
        self.quit_btn.click_sound = self.click_snd

        self.splashes = [
            "Hello there!",
            "Now with menus!",
            "Shuffling cards...",
            "Totally balanced!",
            "Just one more round!",
            "Made with Pygame!",
            "No bugs. Probably.",
            "Click Start!",
            "Card Clash vibes!",
        ]
        self.splash_font = pygame.font.SysFont(None, 30)
        self.splash_text = random.choice(self.splashes)
        self.splash_change_ms = 5000
        self._next_splash_at = pygame.time.get_ticks() + self.splash_change_ms

        self.splash_offset = (-50, -5)

        # particles (dust)
        self.particles = []
        self.particle_count = 80
        w, h = self.screen.get_size()
        for _ in range(self.particle_count):
            self.particles.append(Particle(w, h))

        # card silhouettes (ghost cards)
        self.cards = []
        self.card_count = 18
        for _ in range(self.card_count):
            self.cards.append(CardGhost(w, h))

    def draw(self):
        self.screen.fill((16, 18, 24))

        w, h = self.screen.get_size()

        # draw ghost cards first (very subtle)
        for c in self.cards:
            c.update(w, h)
            c.draw(self.screen)

        # then dust particles (adds depth)
        for p in self.particles:
            p.update(w, h)
            p.draw(self.screen)

        title_surf = self.title_font.render("CARD CLASH", True, self.accent)
        shadow_surf = self.title_font.render("CARD CLASH", True, (0, 0, 0))

        # keep your original center coords
        title_rect = title_surf.get_rect(center=(400, 140))
        self.screen.blit(shadow_surf, title_rect.move(2, 2))
        self.screen.blit(title_surf, title_rect)

        sub = self.small.render("Enter = Start    Esc = Quit", True, (160, 170, 190))
        self.screen.blit(sub, sub.get_rect(center=(400, 190)))

        now = pygame.time.get_ticks()
        if now >= self._next_splash_at:
            new_text = random.choice(self.splashes)
            if len(self.splashes) > 1:
                while new_text == self.splash_text:
                    new_text = random.choice(self.splashes)
            self.splash_text = new_text
            self._next_splash_at = now + self.splash_change_ms

        scale = 1.0 + 0.06 * abs((now // 60) % 20 - 10) / 10.0

        splash = self.splash_font.render(self.splash_text, True, (255, 220, 70))
        splash_shadow = self.splash_font.render(self.splash_text, True, (0, 0, 0))

        splash = pygame.transform.rotozoom(splash, -18, scale)
        splash_shadow = pygame.transform.rotozoom(splash_shadow, -18, scale)

        anchor_x, anchor_y = title_rect.topright
        off_x, off_y = self.splash_offset
        splash_rect = splash.get_rect(topleft=(anchor_x + off_x, anchor_y + off_y))

        self.screen.blit(splash_shadow, splash_rect.move(2, 2))
        self.screen.blit(splash, splash_rect)

        self.start_btn.draw(self.screen, self.ui_font, accent=self.accent)
        self.quit_btn.draw(self.screen, self.ui_font, accent=self.accent)

    def handle_event(self, event):
        if self.start_btn.clicked(event):
            return "game"
        if self.quit_btn.clicked(event):
            return "quit"

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                return "game"
            if event.key == pygame.K_ESCAPE:
                return "quit"
        return None
