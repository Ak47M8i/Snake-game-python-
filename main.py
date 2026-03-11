import pygame
import random
import sys
import os

# ── Constants ──────────────────────────────────────────────────────────────────
WINDOW_W, WINDOW_H = 600, 400
CELL               = 20
COLS               = WINDOW_W // CELL
ROWS               = WINDOW_H // CELL
FPS                = 10
HIGHSCORE_FILE     = "highscore.txt"

# Colours
BG_DARK   = (15,  15,  25)
GRID_LINE = (25,  25,  40)
SNAKE_H   = (80,  220, 100)   # head
SNAKE_B   = (50,  180,  70)   # body
FOOD_C    = (220,  60,  60)
FOOD_GL   = (255, 120,  80)   # food glow
WHITE     = (240, 240, 240)
YELLOW    = (255, 210,  60)
GREY      = (140, 140, 160)
OVERLAY   = (0,    0,   0, 180)

# Directions
UP    = ( 0, -1)
DOWN  = ( 0,  1)
LEFT  = (-1,  0)
RIGHT = ( 1,  0)

# ── High-score persistence ─────────────────────────────────────────────────────
def load_high_score():
    if os.path.exists(HIGHSCORE_FILE):
        try:
            with open(HIGHSCORE_FILE, "r") as f:
                return int(f.read().strip())
        except (ValueError, IOError):
            return 0
    return 0

def save_high_score(score: int):
    try:
        with open(HIGHSCORE_FILE, "w") as f:
            f.write(str(score))
    except IOError:
        pass

# ── Helper: draw rounded rectangle ────────────────────────────────────────────
def draw_rounded_rect(surf, colour, rect, radius=6):
    pygame.draw.rect(surf, colour, rect, border_radius=radius)

# ── Game class ─────────────────────────────────────────────────────────────────
class SnakeGame:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_W, WINDOW_H))
        pygame.display.set_caption("🐍  Snake")
        self.clock  = pygame.time.Clock()

        self.font_lg = pygame.font.SysFont("Segoe UI", 42, bold=True)
        self.font_md = pygame.font.SysFont("Segoe UI", 26, bold=True)
        self.font_sm = pygame.font.SysFont("Segoe UI", 18)

        self.high_score = load_high_score()
        self._new_game()

    # ── Setup / reset ──────────────────────────────────────────────────────────
    def _new_game(self):
        cx, cy       = COLS // 2, ROWS // 2
        self.snake   = [(cx, cy), (cx - 1, cy), (cx - 2, cy)]
        self.direction      = RIGHT
        self.next_direction = RIGHT
        self.score   = 0
        self.alive   = True
        self._place_food()

    def _place_food(self):
        empty = [
            (c, r)
            for c in range(COLS)
            for r in range(ROWS)
            if (c, r) not in self.snake
        ]
        self.food = random.choice(empty) if empty else (0, 0)

    # ── Update ─────────────────────────────────────────────────────────────────
    def _update(self):
        self.direction = self.next_direction
        hx, hy = self.snake[0]
        dx, dy = self.direction
        new_head = (hx + dx, hy + dy)

        # Boundary collision
        if not (0 <= new_head[0] < COLS and 0 <= new_head[1] < ROWS):
            self._die(); return

        # Self collision
        if new_head in self.snake:
            self._die(); return

        self.snake.insert(0, new_head)

        if new_head == self.food:
            self.score += 10
            if self.score > self.high_score:
                self.high_score = self.score
            self._place_food()
        else:
            self.snake.pop()

    def _die(self):
        self.alive = False
        save_high_score(self.high_score)

    # ── Draw helpers ───────────────────────────────────────────────────────────
    def _draw_grid(self):
        for c in range(0, WINDOW_W, CELL):
            pygame.draw.line(self.screen, GRID_LINE, (c, 0), (c, WINDOW_H))
        for r in range(0, WINDOW_H, CELL):
            pygame.draw.line(self.screen, GRID_LINE, (0, r), (WINDOW_W, r))

    def _draw_snake(self):
        for i, (c, r) in enumerate(self.snake):
            rect   = pygame.Rect(c * CELL + 1, r * CELL + 1, CELL - 2, CELL - 2)
            colour = SNAKE_H if i == 0 else SNAKE_B
            draw_rounded_rect(self.screen, colour, rect, radius=5)
            # eye on head
            if i == 0:
                ex_off = {RIGHT: (12, 5), LEFT: (3, 5), UP: (5, 3), DOWN: (5, 12)}
                ex, ey = ex_off.get(self.direction, (12, 5))
                pygame.draw.circle(self.screen, BG_DARK,
                                   (c * CELL + ex, r * CELL + ey), 2)

    def _draw_food(self):
        fx, fy = self.food
        cx_px  = fx * CELL + CELL // 2
        cy_px  = fy * CELL + CELL // 2
        # glow
        glow = pygame.Surface((CELL * 2, CELL * 2), pygame.SRCALPHA)
        pygame.draw.circle(glow, (*FOOD_GL, 60), (CELL, CELL), CELL)
        self.screen.blit(glow, (cx_px - CELL, cy_px - CELL))
        # dot
        pygame.draw.circle(self.screen, FOOD_C, (cx_px, cy_px), CELL // 2 - 1)
        pygame.draw.circle(self.screen, FOOD_GL, (cx_px - 2, cy_px - 2), 3)

    def _draw_hud(self):
        # score pill (left)
        score_txt  = self.font_md.render(f"Score: {self.score}", True, WHITE)
        hs_txt     = self.font_md.render(f"Best: {self.high_score}", True, YELLOW)

        pad = 8
        for surf, x in ((score_txt, 10), (hs_txt, WINDOW_W - hs_txt.get_width() - 10)):
            bg = pygame.Rect(x - pad, 6, surf.get_width() + pad * 2,
                             surf.get_height() + pad)
            draw_rounded_rect(self.screen, (30, 30, 50), bg, radius=8)
            self.screen.blit(surf, (x, 10))

    # ── Game-over overlay ──────────────────────────────────────────────────────
    def _draw_game_over(self):
        overlay = pygame.Surface((WINDOW_W, WINDOW_H), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 170))
        self.screen.blit(overlay, (0, 0))

        panel_w, panel_h = 340, 200
        panel_x = (WINDOW_W - panel_w) // 2
        panel_y = (WINDOW_H - panel_h) // 2
        draw_rounded_rect(self.screen, (25, 25, 45),
                          pygame.Rect(panel_x, panel_y, panel_w, panel_h), radius=14)

        title = self.font_lg.render("GAME OVER", True, (220, 80, 80))
        self.screen.blit(title, title.get_rect(center=(WINDOW_W // 2, panel_y + 45)))

        score_line = self.font_md.render(f"Score: {self.score}   Best: {self.high_score}",
                                         True, WHITE)
        self.screen.blit(score_line,
                         score_line.get_rect(center=(WINDOW_W // 2, panel_y + 100)))

        hint = self.font_sm.render("Press  SPACE / ENTER  to restart   |   Q to quit",
                                   True, GREY)
        self.screen.blit(hint, hint.get_rect(center=(WINDOW_W // 2, panel_y + 155)))

    # ── Main loop ──────────────────────────────────────────────────────────────
    def run(self):
        while True:
            # ── Events ──
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    save_high_score(self.high_score)
                    pygame.quit(); sys.exit()

                if event.type == pygame.KEYDOWN:
                    if not self.alive:
                        if event.key in (pygame.K_SPACE, pygame.K_RETURN):
                            self._new_game()
                        elif event.key == pygame.K_q:
                            save_high_score(self.high_score)
                            pygame.quit(); sys.exit()
                    else:
                        if event.key == pygame.K_UP    and self.direction != DOWN:
                            self.next_direction = UP
                        elif event.key == pygame.K_DOWN  and self.direction != UP:
                            self.next_direction = DOWN
                        elif event.key == pygame.K_LEFT  and self.direction != RIGHT:
                            self.next_direction = LEFT
                        elif event.key == pygame.K_RIGHT and self.direction != LEFT:
                            self.next_direction = RIGHT

            # ── Logic ──
            if self.alive:
                self._update()

            # ── Draw ──
            self.screen.fill(BG_DARK)
            self._draw_grid()
            self._draw_food()
            self._draw_snake()
            self._draw_hud()

            if not self.alive:
                self._draw_game_over()

            pygame.display.flip()
            self.clock.tick(FPS)

# ── Entry point ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    SnakeGame().run()