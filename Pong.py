import pygame
import random
import sys
from math import sin, cos, radians

WIDTH, HEIGHT = 800, 500
FPS = 144
WINNING_SCORE = 15

CLR_BG = (15, 15, 25)
CLR_PADDLE = (236, 240, 241)
CLR_BALL = (244, 208, 63)
CLR_ACCENT_L = (52, 152, 219)
CLR_ACCENT_R = (231, 76, 60)
CLR_LINE = (40, 40, 60)
CLR_FPS = (46, 204, 113)

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Ping Pong - Ayaan Khan")
clock = pygame.time.Clock()

font_score = pygame.font.SysFont("Arial", 50, bold=True)
font_ui = pygame.font.SysFont("Arial", 20, bold=True)
font_win = pygame.font.SysFont("Arial", 60, bold=True)
font_fps = pygame.font.SysFont("Arial", 14)

class Paddle:
    def __init__(self, side):
        self.width = 12
        self.height = 90
        self.base_speed = 450
        self.speed = self.base_speed
        self.side = side
        self.reset()

    def reset(self):
        self.speed = self.base_speed
        if self.side == "left":
            self.rect = pygame.Rect(30, HEIGHT // 2 - self.height // 2, self.width, self.height)
        else:
            self.rect = pygame.Rect(WIDTH - 30 - self.width, HEIGHT // 2 - self.height // 2, self.width, self.height)

    def move(self, dt, up_key, down_key):
        keys = pygame.key.get_pressed()
        if keys[up_key] and self.rect.top > 10:
            self.rect.y -= self.speed * dt
        if keys[down_key] and self.rect.bottom < HEIGHT - 10:
            self.rect.y += self.speed * dt

    def draw(self, surface):
        pygame.draw.rect(surface, CLR_PADDLE, self.rect, border_radius=6)


class Ball:
    def __init__(self):
        self.radius = 10
        self.max_ball_speed = 1300
        self.reset()

    def reset(self):
        self.x, self.y = WIDTH // 2, HEIGHT // 2
        self.speed = 350
        side = random.choice([-1, 1])
        angle = random.uniform(-45, 45)
        self.dx = self.speed * cos(radians(angle)) * side
        self.dy = self.speed * sin(radians(angle))
        self.active = False
        self.start_timer = pygame.time.get_ticks()

    def update(self, dt, left_p, right_p):
        if not self.active:
            if pygame.time.get_ticks() - self.start_timer > 1500:
                self.active = True
            return 0

        self.x += self.dx * dt
        self.y += self.dy * dt

        if self.y - self.radius <= 0 or self.y + self.radius >= HEIGHT:
            self.dy *= -1

        ball_rect = pygame.Rect(self.x - self.radius, self.y - self.radius, self.radius * 2, self.radius * 2)

        if ball_rect.colliderect(left_p.rect) and self.dx < 0:
            self.handle_hit(left_p)
            self.dx = abs(self.dx)
            self.x = left_p.rect.right + self.radius

        if ball_rect.colliderect(right_p.rect) and self.dx > 0:
            self.handle_hit(right_p)
            self.dx = -abs(self.dx)
            self.x = right_p.rect.left - self.radius

        if self.x < 0: return 2
        if self.x > WIDTH: return 1
        return 0

    def handle_hit(self, paddle):
        if abs(self.dx) < self.max_ball_speed:
            self.dx *= 1.1
            self.dy *= 1.1
        if paddle.speed < 1000:
            paddle.speed *= 1.025

    def draw(self, surface):
        pygame.draw.circle(surface, CLR_BALL, (int(self.x), int(self.y)), self.radius)

def main():
    left_paddle = Paddle("left")
    right_paddle = Paddle("right")
    ball = Ball()

    score_l, score_r = 0, 0
    running = True
    game_over = False
    winner_text = ""

    while running:
        dt = clock.tick(FPS) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    score_l, score_r, game_over = 0, 0, False
                    left_paddle.reset()
                    right_paddle.reset()
                    ball.reset()
                if event.key == pygame.K_ESCAPE:
                    running = False

        if not game_over:
            left_paddle.move(dt, pygame.K_w, pygame.K_s)
            right_paddle.move(dt, pygame.K_UP, pygame.K_DOWN)
            result = ball.update(dt, left_paddle, right_paddle)

            if result == 1:
                score_l += 1
                if score_l >= WINNING_SCORE:
                    game_over = True
                    winner_text = "LEFT PLAYER WINS!"
                else:
                    ball.reset()
            elif result == 2:
                score_r += 1
                if score_r >= WINNING_SCORE:
                    game_over = True
                    winner_text = "RIGHT PLAYER WINS!"
                else:
                    ball.reset()

        screen.fill(CLR_BG)

        for i in range(0, HEIGHT, 40):
            pygame.draw.rect(screen, CLR_LINE, (WIDTH // 2 - 2, i + 10, 4, 20))

        fps_val = int(clock.get_fps())
        fps_txt = font_fps.render(f"FPS: {fps_val}", True, CLR_FPS)
        screen.blit(fps_txt, (10, 10))

        lbl_l = font_score.render(str(score_l), True, CLR_ACCENT_L)
        lbl_r = font_score.render(str(score_r), True, CLR_ACCENT_R)
        screen.blit(lbl_l, (WIDTH // 4 - lbl_l.get_width() // 2, 40))
        screen.blit(lbl_r, (WIDTH * 3 // 4 - lbl_r.get_width() // 2, 40))

        left_paddle.draw(screen)
        right_paddle.draw(screen)
        if not game_over:
            ball.draw(screen)
        else:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 200))
            screen.blit(overlay, (0, 0))
            win_lbl = font_win.render(winner_text, True, CLR_PADDLE)
            screen.blit(win_lbl, (WIDTH // 2 - win_lbl.get_width() // 2, HEIGHT // 2 - 40))

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
# This game is created by Ayaan Khan on 15th March 2026.