import os
import sys
import math
import random
import pygame

pygame.init()

# Match the proportions of the supplied reference image.
WIDTH, HEIGHT = 1200, 675
FPS = 60
desktop = pygame.display.Info()
desktop_width = desktop.current_w if desktop.current_w > 0 else WIDTH
desktop_height = desktop.current_h if desktop.current_h > 0 else HEIGHT
scale = min(1, max(1, desktop_width - 32) / WIDTH, desktop_height / HEIGHT)
window_size = (round(WIDTH * scale), round(HEIGHT * scale))
display = pygame.display.set_mode(window_size)
screen = pygame.Surface((WIDTH, HEIGHT))
pygame.display.set_caption("PONG GAME")
clock = pygame.time.Clock()

ROOT = os.path.dirname(os.path.abspath(__file__))
BG_PATH = os.path.join(ROOT, "assets", "space-court-background.png")
background = pygame.image.load(BG_PATH).convert()
background = pygame.transform.smoothscale(background, (WIDTH, HEIGHT))

WHITE = (250, 252, 255)
CYAN = (0, 220, 255)
BLUE = (20, 100, 255)
DARK = (2, 8, 30)
PALE = (185, 225, 255)
MUTED = (115, 165, 210)

FONT = pygame.font.SysFont("consolas", 25, bold=True)
SMALL = pygame.font.SysFont("consolas", 17, bold=True)
BIG = pygame.font.SysFont("consolas", 48, bold=True)
SCORE_FONT = pygame.font.SysFont("consolas", 39, bold=True)

PADDLE_W, PADDLE_H = 25, 138
BALL_SIZE = 34
PLAYER_SPEED = 7  # Default; the settings screen lets players choose a speed.

def draw_bg():
    screen.blit(background, (0, 0))

def present():
    pygame.transform.smoothscale(screen, display.get_size(), display)
    pygame.display.flip()

def game_position(position):
    return (int(position[0] * WIDTH / display.get_width()),
            int(position[1] * HEIGHT / display.get_height()))

def text(surface, message, font, color, center):
    image = font.render(str(message), True, color)
    rect = image.get_rect(center=center)
    surface.blit(image, rect)

def panel(rect, fill=(0, 8, 35, 230), border=CYAN):
    layer = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    pygame.draw.rect(layer, fill, layer.get_rect(), border_radius=12)
    pygame.draw.rect(layer, border, layer.get_rect(), 2, border_radius=12)
    screen.blit(layer, rect.topleft)

class Paddle:
    def __init__(self, x):
        self.rect = pygame.Rect(x, HEIGHT // 2 - PADDLE_H // 2, PADDLE_W, PADDLE_H)

    def move(self, amount):
        self.rect.y += int(amount)
        self.rect.y = max(145, min(HEIGHT - 25 - PADDLE_H, self.rect.y))

    def draw(self):
        # The reference image uses plain, solid-white paddles (no blue glow).
        pygame.draw.rect(screen, WHITE, self.rect)

class Ball:
    def __init__(self, speed=5, direction=None):
        self.rect = pygame.Rect(WIDTH//2-BALL_SIZE//2, HEIGHT//2-BALL_SIZE//2,
                                BALL_SIZE, BALL_SIZE)
        self.vx = random.choice([-1, 1]) * speed
        if direction is not None:
            self.vx = abs(self.vx) * direction
        self.vy = random.choice([-1, 1]) * random.uniform(0.4, 0.7) * speed

    def move(self):
        self.rect.x += round(self.vx)
        self.rect.y += round(self.vy)
        if self.rect.top <= 145:
            self.rect.top = 145
            self.vy = abs(self.vy)
        if self.rect.bottom >= HEIGHT - 25:
            self.rect.bottom = HEIGHT - 25
            self.vy = -abs(self.vy)

    def draw(self):
        # The reference image uses a plain, solid-white ball.
        pygame.draw.rect(screen, WHITE, self.rect)

def menu():
    options = ["SOLO VS BOT", "2 PLAYER LOCAL", "CHAOS MODE", "SURVIVAL MODE", "QUIT"]
    choice = 0
    while True:
        draw_bg()
        shade = pygame.Surface((520, 420), pygame.SRCALPHA)
        shade.fill((0, 4, 24, 215))
        screen.blit(shade, (WIDTH//2-260, 175))
        pygame.draw.rect(screen, CYAN, (WIDTH//2-260, 175, 520, 420), 3, border_radius=15)
        text(screen, "SELECT GAME MODE", BIG, CYAN, (WIDTH//2, 220))
        for i, item in enumerate(options):
            y = 290 + i*57
            rect = pygame.Rect(WIDTH//2-190, y-22, 380, 44)
            if i == choice:
                pygame.draw.rect(screen, (0, 48, 105), rect, border_radius=8)
                pygame.draw.rect(screen, CYAN, rect, 2, border_radius=8)
            text(screen, item, FONT, WHITE if i == choice else PALE, rect.center)
        text(screen, "UP/DOWN: SELECT     ENTER: CONFIRM", SMALL, MUTED,
             (WIDTH//2, 565))
        present()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()
                if event.key in (pygame.K_UP, pygame.K_w):
                    choice = (choice - 1) % len(options)
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    choice = (choice + 1) % len(options)
                elif event.key == pygame.K_RETURN:
                    if options[choice] == "QUIT":
                        pygame.quit(); sys.exit()
                    return options[choice]

def settings(mode):
    winning_score = 10
    difficulty_names = ["EASY", "MEDIUM", "HARD"]
    diff_index = 1

    # Each speed can be selected independently.
    speed_names = ["SLOW", "NORMAL", "FAST", "EXTREME"]
    paddle_speeds = [4, 6, 8, 10]
    ball_speeds = [3.5, 5, 6.5, 8]
    paddle_index = 1
    ball_index = 1

    slider = pygame.Rect(WIDTH//2-180, 260, 360, 8)

    # Clickable option boxes for the two speed settings.
    option_width = 150
    option_gap = 12
    total_width = option_width * 4 + option_gap * 3
    first_x = WIDTH//2 - total_width//2
    paddle_buttons = [
        pygame.Rect(first_x + i*(option_width+option_gap), 355, option_width, 42)
        for i in range(4)
    ]
    ball_buttons = [
        pygame.Rect(first_x + i*(option_width+option_gap), 445, option_width, 42)
        for i in range(4)
    ]

    while True:
        draw_bg()
        shade = pygame.Surface((760, 540), pygame.SRCALPHA)
        shade.fill((0, 4, 24, 225))
        screen.blit(shade, (WIDTH//2-380, 75))
        pygame.draw.rect(screen, CYAN, (WIDTH//2-380, 75, 760, 540), 3, border_radius=15)

        text(screen, "MATCH SETTINGS", BIG, CYAN, (WIDTH//2, 125))
        text(screen, "POINTS TO WIN", FONT, PALE, (WIDTH//2, 190))
        text(screen, winning_score, BIG, WHITE, (WIDTH//2, 225))

        pygame.draw.line(screen, BLUE, slider.midleft, slider.midright, 8)
        for n in (1, 5, 10, 15, 20):
            x = slider.x + (n-1)/19*slider.width
            pygame.draw.circle(screen, PALE, (int(x), slider.centery), 5)
            text(screen, n, SMALL, PALE, (int(x), slider.y+25))
        knob_x = slider.x + (winning_score-1)/19*slider.width
        pygame.draw.circle(screen, WHITE, (int(knob_x), slider.centery), 12)
        pygame.draw.circle(screen, CYAN, (int(knob_x), slider.centery), 15, 2)

        text(screen, "PADDLE SPEED", FONT, PALE, (WIDTH//2, 325))
        for i, rect in enumerate(paddle_buttons):
            selected = i == paddle_index
            pygame.draw.rect(screen, (0, 48, 105) if selected else (3, 15, 45),
                             rect, border_radius=7)
            pygame.draw.rect(screen, CYAN if selected else MUTED, rect, 2, border_radius=7)
            text(screen, speed_names[i], SMALL, WHITE if selected else PALE, rect.center)

        text(screen, "BALL SPEED", FONT, PALE, (WIDTH//2, 415))
        for i, rect in enumerate(ball_buttons):
            selected = i == ball_index
            pygame.draw.rect(screen, (0, 48, 105) if selected else (3, 15, 45),
                             rect, border_radius=7)
            pygame.draw.rect(screen, CYAN if selected else MUTED, rect, 2, border_radius=7)
            text(screen, speed_names[i], SMALL, WHITE if selected else PALE, rect.center)

        if mode == "SOLO VS BOT":
            text(screen, "BOT DIFFICULTY", FONT, PALE, (WIDTH//2, 515))
            text(screen, difficulty_names[diff_index], FONT, WHITE, (WIDTH//2, 550))
            text(screen, "UP/DOWN TO CHANGE", SMALL, MUTED, (WIDTH//2, 580))
        else:
            text(screen, "2 PLAYER MODE", SMALL, PALE, (WIDTH//2, 540))

        text(screen, "CLICK SPEED OPTIONS  |  LEFT/RIGHT: SCORE", SMALL, MUTED,
             (WIDTH//2, 295))
        text(screen, "ENTER: START     ESC: BACK", SMALL, CYAN, (WIDTH//2, 595))
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return None
                if event.key == pygame.K_LEFT:
                    winning_score = max(1, winning_score-1)
                elif event.key == pygame.K_RIGHT:
                    winning_score = min(20, winning_score+1)
                elif mode == "SOLO VS BOT" and event.key == pygame.K_UP:
                    diff_index = (diff_index-1) % 3
                elif mode == "SOLO VS BOT" and event.key == pygame.K_DOWN:
                    diff_index = (diff_index+1) % 3
                elif event.key == pygame.K_RETURN:
                    return (winning_score, difficulty_names[diff_index],
                            paddle_speeds[paddle_index], ball_speeds[ball_index])

            if event.type == pygame.MOUSEBUTTONDOWN:
                position = game_position(event.pos)
                if slider.inflate(0, 35).collidepoint(position):
                    ratio = max(0, min(1, (position[0]-slider.x)/slider.width))
                    winning_score = max(1, min(20, round(1+ratio*19)))
                for i, rect in enumerate(paddle_buttons):
                    if rect.collidepoint(position):
                        paddle_index = i
                for i, rect in enumerate(ball_buttons):
                    if rect.collidepoint(position):
                        ball_index = i

def match(mode, target, difficulty, player_speed, starting_ball_speed):
    left = Paddle(52)
    right = Paddle(WIDTH-77)
    scores = [0, 0]
    balls = [Ball(speed=starting_ball_speed)]
    paused = False
    elapsed = 0
    bot_speeds = {"EASY": 2.8, "MEDIUM": 4.5, "HARD": 6.2}
    bot_speed = bot_speeds[difficulty]

    while max(scores) < target:
        dt = clock.tick(FPS)
        elapsed += dt
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return
                if event.key == pygame.K_p:
                    paused = not paused

        keys = pygame.key.get_pressed()
        if not paused:
            if keys[pygame.K_w]:
                left.move(-player_speed)
            if keys[pygame.K_s]:
                left.move(player_speed)

            if mode == "2 PLAYER LOCAL":
                if keys[pygame.K_UP]:
                    right.move(-player_speed)
                if keys[pygame.K_DOWN]:
                    right.move(player_speed)
            else:
                target_ball = min(balls, key=lambda b: abs(b.rect.centerx-right.rect.centerx))
                aim = target_ball.rect.centery
                if difficulty == "EASY":
                    aim += math.sin(pygame.time.get_ticks()/450)*70
                elif difficulty == "MEDIUM":
                    aim += math.sin(pygame.time.get_ticks()/700)*20
                delta = aim - right.rect.centery
                right.move(max(-bot_speed, min(bot_speed, delta)))

            for ball in balls[:]:
                ball.move()
                if ball.rect.colliderect(left.rect) and ball.vx < 0:
                    ball.rect.left = left.rect.right
                    ball.vx = min(9, abs(ball.vx)*1.04)
                    ball.vy += (ball.rect.centery-left.rect.centery)/22
                if ball.rect.colliderect(right.rect) and ball.vx > 0:
                    ball.rect.right = right.rect.left
                    ball.vx = -min(9, abs(ball.vx)*1.04)
                    ball.vy += (ball.rect.centery-right.rect.centery)/22
                ball.vy = max(-7, min(7, ball.vy))

                if ball.rect.right < 0:
                    scores[1] += 1
                    balls.remove(ball)
                elif ball.rect.left > WIDTH:
                    scores[0] += 1
                    balls.remove(ball)

            if not balls:
                balls = [Ball(speed=min(12, starting_ball_speed+sum(scores)*0.15))]
            if mode == "CHAOS MODE" and random.random() < 0.002 and len(balls) < 4:
                balls.append(Ball(speed=random.uniform(starting_ball_speed*0.8, starting_ball_speed*1.2)))
            if mode == "SURVIVAL MODE":
                bot_speed = min(7.2, 3.0 + elapsed/25000)

        draw_bg()
        # The background contains the exact title, neon score frames, and center divider
        # from the user's screenshot. These live digits replace the sample zeros.
        text(screen, scores[0], SCORE_FONT, WHITE, (107, 80))
        text(screen, scores[1], SCORE_FONT, WHITE, (1090, 80))
        left.draw()
        right.draw()
        for ball in balls:
            ball.draw()

        if paused:
            shade = pygame.Surface((360, 100), pygame.SRCALPHA)
            shade.fill((0, 4, 24, 220))
            screen.blit(shade, (WIDTH//2-180, HEIGHT//2-50))
            pygame.draw.rect(screen, CYAN, (WIDTH//2-180, HEIGHT//2-50, 360, 100), 2)
            text(screen, "PAUSED - PRESS P", FONT, WHITE, (WIDTH//2, HEIGHT//2))
        present()

    winner = "PLAYER 1" if scores[0] >= target else ("PLAYER 2" if mode == "2 PLAYER LOCAL" else "BOT")
    while True:
        draw_bg()
        text(screen, scores[0], SCORE_FONT, WHITE, (107, 80))
        text(screen, scores[1], SCORE_FONT, WHITE, (1090, 80))
        shade = pygame.Surface((620, 260), pygame.SRCALPHA)
        shade.fill((0, 4, 24, 230))
        screen.blit(shade, (WIDTH//2-310, HEIGHT//2-130))
        pygame.draw.rect(screen, CYAN, (WIDTH//2-310, HEIGHT//2-130, 620, 260), 3, border_radius=15)
        text(screen, winner + " WINS!", BIG, CYAN, (WIDTH//2, HEIGHT//2-65))
        text(screen, f"FINAL SCORE  {scores[0]} - {scores[1]}", FONT, WHITE, (WIDTH//2, HEIGHT//2))
        text(screen, "ENTER: REMATCH     ESC: MAIN MENU", SMALL, PALE, (WIDTH//2, HEIGHT//2+75))
        present()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    match(mode, target, difficulty, player_speed, starting_ball_speed)
                    return
                if event.key == pygame.K_ESCAPE:
                    return

def main():
    while True:
        selected_mode = menu()
        selected_settings = settings(selected_mode)
        if selected_settings is None:
            continue
        target, difficulty, player_speed, starting_ball_speed = selected_settings
        match(selected_mode, target, difficulty, player_speed, starting_ball_speed)

if __name__ == "__main__":
    main()
