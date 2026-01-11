import pygame
import os
from parts import snap_slot, draggable
from menu import MainMenu

pygame.init()
pygame.mixer.init()
pygame.display.set_caption('Card Clash')

# escape message
hint_font = pygame.font.SysFont(None, 24)

# Create esc menu Text
hint_text = hint_font.render("esc for menu", True, (0, 0, 0))

screen = pygame.display.set_mode((800, 600), pygame.RESIZABLE)
clock = pygame.time.Clock()
running = True

menu = MainMenu(screen)
state = "menu"

# game objects
rect = None
snap_rect1 = None
snap_rect2 = None

# round state
in_round = False

# confirm overlay state (RETURN TO MENU)
confirm_to_menu = False
confirm_yes_rect = pygame.Rect(0, 0, 0, 0)
confirm_no_rect = pygame.Rect(0, 0, 0, 0)

confirm_title_font = pygame.font.SysFont(None, 44)
confirm_text_font = pygame.font.SysFont(None, 28)
confirm_btn_font = pygame.font.SysFont(None, 32)

confirm_yes_was_hovered = False
confirm_no_was_hovered = False

base = os.path.dirname(__file__)
# loading the background for the GAME 
bg_img = pygame.image.load(os.path.join(base, "images", "bg.jpg")).convert()
hover_snd = pygame.mixer.Sound(os.path.join(base, "sounds", "hover.mp3"))
click_snd = pygame.mixer.Sound(os.path.join(base, "sounds", "click.mp3"))

# load images 
apple_img = pygame.image.load(os.path.join(base, "images", "apple.png")).convert_alpha()
bucket_img = pygame.image.load(os.path.join(base, "images", "bucket.png")).convert_alpha()

def create_game_objects():
    # reset snap slots (class variable)
    snap_slot._snapables.clear()

    #r = draggable(screen, 300, 200, 150, 100, "blue")
    #s1 = snap_slot(screen, 295, 450, 160, 110)
    #s2 = snap_slot(screen, 100, 450, 160, 110)
    #return r, s1, s2

    r = draggable(screen, 300, 200, 150, 100, image=apple_img)
    s1 = snap_slot(screen, 295, 450, 160, 110, image=bucket_img)
    s2 = snap_slot(screen, 100, 450, 160, 110, image=bucket_img)
    return r, s1, s2


def draw_confirm_return_to_menu():
    w, h = screen.get_size()


    overlay = pygame.Surface((w, h), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 150))
    screen.blit(overlay, (0, 0))

    # align the bg to screen
    bg_scaled = pygame.transform.smoothscale(bg_img, screen.get_size())
    screen.blit(bg_scaled, (0, 0))

    box_w = int(w * 0.70)
    box_h = int(h * 0.38)
    box_w = max(460, min(box_w, 760))
    box_h = max(220, min(box_h, 420))

    box = pygame.Rect(0, 0, box_w, box_h)
    box.center = (w // 2, h // 2)

    pygame.draw.rect(screen, (30, 32, 40), box, border_radius=18)
    pygame.draw.rect(screen, (80, 85, 105), box, 2, border_radius=18)

    title = confirm_title_font.render("Quit this round?", True, (240, 243, 250))
    screen.blit(title, title.get_rect(center=(box.centerx, box.top + 60)))

    info = confirm_text_font.render("Your progress does NOT save.", True, (160, 170, 190))
    screen.blit(info, info.get_rect(center=(box.centerx, box.top + 105)))

    btn_w = int(box.w * 0.30)
    btn_h = 54
    gap = int(box.w * 0.06)
    total = btn_w * 2 + gap

    yes_btn = pygame.Rect(0, 0, btn_w, btn_h)
    no_btn = pygame.Rect(0, 0, btn_w, btn_h)

    yes_btn.topleft = (box.centerx - total // 2, box.bottom - 85)
    no_btn.topleft = (yes_btn.right + gap, box.bottom - 85)

    mx, my = pygame.mouse.get_pos()
    yes_hover = yes_btn.collidepoint(mx, my)
    no_hover = no_btn.collidepoint(mx, my)

    def draw_btn(r, text, hover=False):
        bg = (38, 41, 52) if hover else (30, 32, 40)
        pygame.draw.rect(screen, bg, r, border_radius=14)
        pygame.draw.rect(screen, (70, 120, 255) if hover else (80, 85, 105), r, 2, border_radius=14)

        t = confirm_btn_font.render(text, True, (240, 243, 250))
        sh = confirm_btn_font.render(text, True, (0, 0, 0))
        c = t.get_rect(center=r.center)
        screen.blit(sh, c.move(0, 2))
        screen.blit(t, c)

    draw_btn(yes_btn, "Yes", yes_hover)
    draw_btn(no_btn, "No", no_hover)

    return yes_btn, no_btn, yes_hover, no_hover


while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # resize
        if event.type == pygame.VIDEORESIZE:
            screen = pygame.display.set_mode(event.size, pygame.RESIZABLE)
            menu.screen = screen
            if rect is not None:
                rect.screen = screen
            if snap_rect1 is not None:
                snap_rect1.screen = screen
            if snap_rect2 is not None:
                snap_rect2.screen = screen

        # confirm overlay blocks other input
        if confirm_to_menu:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                confirm_to_menu = False
                confirm_yes_was_hovered = False
                confirm_no_was_hovered = False

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if confirm_yes_rect.collidepoint(event.pos):
                    click_snd.play()
                    confirm_to_menu = False
                    confirm_yes_was_hovered = False
                    confirm_no_was_hovered = False
                    in_round = False
                    state = "menu"

                elif confirm_no_rect.collidepoint(event.pos):
                    click_snd.play()
                    confirm_to_menu = False
                    confirm_yes_was_hovered = False
                    confirm_no_was_hovered = False

            continue

        # normal
        if state == "menu":
            result = menu.handle_event(event)

            if result == "game":
                rect, snap_rect1, snap_rect2 = create_game_objects()
                state = "game"
                in_round = True  # Runde startet jetzt

            elif result == "quit":
                running = False

        elif state == "game":
            rect.drag(event)

            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                # return to main menu
                if in_round:
                    confirm_to_menu = True
                else:
                    state = "menu"

    # draw
    if state == "menu":
        menu.draw()
    else:
        #screen.fill("white")
        # load new background 
        bg_scaled = pygame.transform.smoothscale(bg_img, screen.get_size())
        screen.blit(bg_scaled, (0, 0))

        snap_rect1.draw()
        snap_rect2.draw()
        rect.draw()

        # load the esc menu text
        screen.blit(hint_text, (10, 10))


        # TODO: important: when a round is over, add: in_round = False

    # overlay draw
    if confirm_to_menu:
        confirm_yes_rect, confirm_no_rect, yes_hover, no_hover = draw_confirm_return_to_menu()

        if yes_hover and not confirm_yes_was_hovered:
            hover_snd.play()
        if no_hover and not confirm_no_was_hovered:
            hover_snd.play()

        confirm_yes_was_hovered = yes_hover
        confirm_no_was_hovered = no_hover

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
