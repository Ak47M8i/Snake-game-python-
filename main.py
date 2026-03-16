import pygame
import random
import sys
import os

# ── Constants ──────────────────────────────────────────────────────────────────
WINDOW_W, WINDOW_H = 600, 400
CELL               = 20
COLS               = WINDOW_W // CELL
ROWS               = WINDOW_H // CELL
HIGHSCORE_FILE     = "highscore.txt"

# Difficulty: name → (fps, accent colour, badge bg)
DIFFICULTIES = {
    "EASY":   {"fps": 7,  "colour": (80,  210, 120), "badge": (30, 100,  55)},
    "MEDIUM": {"fps": 11, "colour": (80,  160, 230), "badge": (25,  75, 150)},
    "HARD":   {"fps": 17, "colour": (230, 165,  50), "badge": (130,  85,  15)},
    "PRO":    {"fps": 24, "colour": (230,  70,  70), "badge": (140,  25,  25)},
}
DIFF_ORDER = ["EASY", "MEDIUM", "HARD", "PRO"]

# Colours
BG_DARK   = (15,  15,  25)
GRID_LINE = (25,  25,  40)
SNAKE_H   = (80,  220, 100)
SNAKE_B   = (50,  180,  70)
FOOD_C    = (220,  60,  60)
FOOD_GL   = (255, 120,  80)
WHITE     = (240, 240, 240)
YELLOW    = (255, 210,  60)
GREY      = (140, 140, 160)
CYAN      = (80,  220, 210)
DIM       = (55,   55,  75)

# Directions
UP    = ( 0, -1)
DOWN  = ( 0,  1)
LEFT  = (-1,  0)
RIGHT = ( 1,  0)
w    = ( 0, -1)
S  = ( 0,  1)
A  = (-1,  0)
D = ( 1,  0)

# States
STATE_MENU     = "menu"
STATE_PLAYING  = "playing"
STATE_PAUSED   = "paused"
STATE_GAMEOVER = "gameover"

# ── Persistence ────────────────────────────────────────────────────────────────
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

# ── Helpers ────────────────────────────────────────────────────────────────────
def rrect(surf, colour, rect, r=6, bw=0, bc=None):
    pygame.draw.rect(surf, colour, rect, border_radius=r)
    if bw and bc:
        pygame.draw.rect(surf, bc, rect, width=bw, border_radius=r)

def overlay(surf, alpha=160):
    o = pygame.Surface((WINDOW_W, WINDOW_H), pygame.SRCALPHA)
    o.fill((0, 0, 0, alpha))
    surf.blit(o, (0, 0))

# ── Game ───────────────────────────────────────────────────────────────────────
class SnakeGame:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_W, WINDOW_H))
        pygame.display.set_caption("🐍  Snake")
        self.clock  = pygame.time.Clock()

        self.font_xl = pygame.font.SysFont("Segoe UI", 50, bold=True)
        self.font_lg = pygame.font.SysFont("Segoe UI", 36, bold=True)
        self.font_md = pygame.font.SysFont("Segoe UI", 23, bold=True)
        self.font_sm = pygame.font.SysFont("Segoe UI", 17)
        self.font_xs = pygame.font.SysFont("Segoe UI", 13)

        self.high_score    = load_high_score()
        self.difficulty    = "MEDIUM"
        self.sel           = 1          # menu cursor index
        self.state         = STATE_MENU
        self._reset()

    # ── Game state ─────────────────────────────────────────────────────────────
    def _reset(self):
        cx, cy              = COLS // 2, ROWS // 2
        self.snake          = [(cx, cy), (cx - 1, cy), (cx - 2, cy)]
        self.direction      = RIGHT
        self.next_dir       = RIGHT
        self.score          = 0
        self._place_food()

    def _place_food(self):
        empty = [(c, r) for c in range(COLS) for r in range(ROWS)
                 if (c, r) not in self.snake]
        self.food = random.choice(empty) if empty else (0, 0)

    def _step(self):
        self.direction = self.next_dir
        hx, hy = self.snake[0]
        dx, dy = self.direction
        nh = (hx + dx, hy + dy)
        if not (0 <= nh[0] < COLS and 0 <= nh[1] < ROWS) or nh in self.snake:
            self.state = STATE_GAMEOVER
            save_high_score(self.high_score)
            return
        self.snake.insert(0, nh)
        if nh == self.food:
            self.score += 10
            if self.score > self.high_score:
                self.high_score = self.score
            self._place_food()
        else:
            self.snake.pop()

    # ── Draw: background grid ──────────────────────────────────────────────────
    def _draw_bg(self):
        self.screen.fill(BG_DARK)
        for c in range(0, WINDOW_W, CELL):
            pygame.draw.line(self.screen, GRID_LINE, (c, 0), (c, WINDOW_H))
        for r in range(0, WINDOW_H, CELL):
            pygame.draw.line(self.screen, GRID_LINE, (0, r), (WINDOW_W, r))

    def _draw_snake(self):
        for i, (c, r) in enumerate(self.snake):
            rect = pygame.Rect(c * CELL + 1, r * CELL + 1, CELL - 2, CELL - 2)
            rrect(self.screen, SNAKE_H if i == 0 else SNAKE_B, rect, r=5)
            if i == 0:
                eye = {RIGHT: (12, 5), LEFT: (3, 5), UP: (5, 3), DOWN: (5, 12)}
                ex, ey = eye.get(self.direction, (12, 5))
                pygame.draw.circle(self.screen, BG_DARK,
                                   (c * CELL + ex, r * CELL + ey), 2)

    def _draw_food(self):
        fx, fy = self.food
        px, py = fx * CELL + CELL // 2, fy * CELL + CELL // 2
        glow = pygame.Surface((CELL * 2, CELL * 2), pygame.SRCALPHA)
        pygame.draw.circle(glow, (*FOOD_GL, 55), (CELL, CELL), CELL)
        self.screen.blit(glow, (px - CELL, py - CELL))
        pygame.draw.circle(self.screen, FOOD_C,  (px, py), CELL // 2 - 1)
        pygame.draw.circle(self.screen, FOOD_GL, (px - 2, py - 2), 3)

    def _draw_hud(self):
        cfg = DIFFICULTIES[self.difficulty]
        pad = 7

        # Score (left)
        s = self.font_md.render(f"Score: {self.score}", True, WHITE)
        rrect(self.screen, (30, 30, 50),
              pygame.Rect(10 - pad, 6, s.get_width() + pad * 2, s.get_height() + pad), r=8)
        self.screen.blit(s, (10, 9))

        # Best (right)
        h = self.font_md.render(f"Best: {self.high_score}", True, YELLOW)
        hx = WINDOW_W - h.get_width() - 10
        rrect(self.screen, (30, 30, 50),
              pygame.Rect(hx - pad, 6, h.get_width() + pad * 2, h.get_height() + pad), r=8)
        self.screen.blit(h, (hx, 9))

        # Difficulty badge (centre top)
        d = self.font_xs.render(self.difficulty, True, cfg["colour"])
        dx = WINDOW_W // 2 - d.get_width() // 2
        rrect(self.screen, cfg["badge"],
              pygame.Rect(dx - 7, 7, d.get_width() + 14, d.get_height() + 7), r=6)
        self.screen.blit(d, (dx, 10))

        # Pause hint (bottom right)
        ph = self.font_xs.render("P / ESC  pause", True, DIM)
        self.screen.blit(ph, (WINDOW_W - ph.get_width() - 5,
                               WINDOW_H - ph.get_height() - 4))

    # ── Draw: Difficulty menu ──────────────────────────────────────────────────
    def _draw_menu(self):
        self._draw_bg()

        title = self.font_xl.render("🐍  SNAKE", True, (80, 220, 100))
        self.screen.blit(title, title.get_rect(center=(WINDOW_W // 2, 65)))

        sub = self.font_sm.render("Select difficulty to start", True, GREY)
        self.screen.blit(sub, sub.get_rect(center=(WINDOW_W // 2, 112)))

        # Cards
        cw, ch   = 112, 74
        gap      = 10
        total    = len(DIFF_ORDER) * cw + (len(DIFF_ORDER) - 1) * gap
        sx       = (WINDOW_W - total) // 2
        cy_top   = 140

        for i, name in enumerate(DIFF_ORDER):
            cfg = DIFFICULTIES[name]
            cx  = sx + i * (cw + gap)
            sel = (i == self.sel)

            # Card glow
            if sel:
                gl = pygame.Surface((cw + 24, ch + 24), pygame.SRCALPHA)
                pygame.draw.rect(gl, (*cfg["colour"], 28),
                                 pygame.Rect(12, 12, cw, ch), border_radius=11)
                self.screen.blit(gl, (cx - 12, cy_top - 12))

            bg  = (42, 42, 68) if sel else (28, 28, 46)
            bdr = cfg["colour"] if sel else (45, 45, 65)
            rrect(self.screen, bg, pygame.Rect(cx, cy_top, cw, ch),
                  r=10, bw=2 if sel else 1, bc=bdr)

            # Name
            nc = cfg["colour"] if sel else GREY
            ns = self.font_md.render(name, True, nc)
            self.screen.blit(ns, ns.get_rect(center=(cx + cw // 2, cy_top + 22)))

            # Speed label
            sp = self.font_xs.render(f"Speed  {cfg['fps']} fps", True,
                                     WHITE if sel else DIM)
            self.screen.blit(sp, sp.get_rect(center=(cx + cw // 2, cy_top + 48)))

            # Selection arrow
            if sel:
                arr = self.font_sm.render("▲", True, cfg["colour"])
                self.screen.blit(arr, arr.get_rect(
                    center=(cx + cw // 2, cy_top + ch + 11)))

        # Controls
        ctrl = self.font_sm.render("◀ ▶  select    ENTER / SPACE  start", True, GREY)
        self.screen.blit(ctrl, ctrl.get_rect(center=(WINDOW_W // 2, 262)))

        hs = self.font_sm.render(f"High Score: {self.high_score}", True, YELLOW)
        self.screen.blit(hs, hs.get_rect(center=(WINDOW_W // 2, 292)))

        q = self.font_xs.render("Q  quit", True, DIM)
        self.screen.blit(q, q.get_rect(center=(WINDOW_W // 2, 320)))

    # ── Draw: Pause overlay ────────────────────────────────────────────────────
    def _draw_paused(self):
        overlay(self.screen, 155)
        pw, ph = 300, 165
        px, py = (WINDOW_W - pw) // 2, (WINDOW_H - ph) // 2
        rrect(self.screen, (28, 28, 50),
              pygame.Rect(px, py, pw, ph), r=14, bw=2, bc=CYAN)

        t = self.font_lg.render("⏸  PAUSED", True, CYAN)
        self.screen.blit(t, t.get_rect(center=(WINDOW_W // 2, py + 44)))

        cfg = DIFFICULTIES[self.difficulty]
        lv  = self.font_sm.render(f"Difficulty: {self.difficulty}", True, cfg["colour"])
        self.screen.blit(lv, lv.get_rect(center=(WINDOW_W // 2, py + 88)))

        h = self.font_sm.render("P / ESC  resume   |   M  menu   |   Q  quit",
                                 True, GREY)
        self.screen.blit(h, h.get_rect(center=(WINDOW_W // 2, py + 130)))

    # ── Draw: Game-over overlay ────────────────────────────────────────────────
    def _draw_gameover(self):
        overlay(self.screen, 168)
        pw, ph = 370, 210
        px, py = (WINDOW_W - pw) // 2, (WINDOW_H - ph) // 2
        rrect(self.screen, (25, 25, 45),
              pygame.Rect(px, py, pw, ph), r=14, bw=2, bc=(200, 60, 60))

        t = self.font_lg.render("GAME  OVER", True, (220, 80, 80))
        self.screen.blit(t, t.get_rect(center=(WINDOW_W // 2, py + 42)))

        sl = self.font_md.render(
            f"Score: {self.score}    Best: {self.high_score}", True, WHITE)
        self.screen.blit(sl, sl.get_rect(center=(WINDOW_W // 2, py + 95)))

        cfg = DIFFICULTIES[self.difficulty]
        dl = self.font_sm.render(f"Difficulty: {self.difficulty}", True, cfg["colour"])
        self.screen.blit(dl, dl.get_rect(center=(WINDOW_W // 2, py + 132)))

        hint = self.font_sm.render(
            "SPACE  play again   |   M  menu   |   Q  quit", True, GREY)
        self.screen.blit(hint, hint.get_rect(center=(WINDOW_W // 2, py + 175)))

    # ── Main loop ──────────────────────────────────────────────────────────────
    def run(self):
        while True:
            fps = DIFFICULTIES[self.difficulty]["fps"]

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    save_high_score(self.high_score)
                    pygame.quit(); sys.exit()

                if event.type == pygame.KEYDOWN:

                    if self.state == STATE_MENU:
                        if event.key in (pygame.K_LEFT , pygame.K_a):
                            self.sel = (self.sel - 1) % len(DIFF_ORDER)
                        elif event.key in (pygame.K_RIGHT, pygame.K_d):
                            self.sel = (self.sel + 1) % len(DIFF_ORDER)
                        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                            self.difficulty = DIFF_ORDER[self.sel]
                            self._reset()
                            self.state = STATE_PLAYING
                        elif event.key == pygame.K_q:
                            save_high_score(self.high_score)
                            pygame.quit(); sys.exit()


                    elif self.state == STATE_PLAYING:
                        if event.key in (pygame.K_p, pygame.K_ESCAPE):
                            self.state = STATE_PAUSED
                        elif event.key == pygame.K_UP    and self.direction != DOWN:
                            self.next_dir = UP
                        elif event.key == pygame.K_DOWN  and self.direction != UP:
                            self.next_dir = DOWN
                        elif event.key == pygame.K_LEFT  and self.direction != RIGHT:
                            self.next_dir = LEFT
                        elif event.key == pygame.K_RIGHT and self.direction != LEFT:
                            self.next_dir = RIGHT

                    elif self.state == STATE_PAUSED:
                        if event.key in (pygame.K_p, pygame.K_ESCAPE):
                            self.state = STATE_PLAYING
                        elif event.key == pygame.K_m:
                            self.state = STATE_MENU
                        elif event.key == pygame.K_q:
                            save_high_score(self.high_score)
                            pygame.quit(); sys.exit()

                    elif self.state == STATE_GAMEOVER:
                        if event.key in (pygame.K_SPACE, pygame.K_RETURN):
                            self._reset()
                            self.state = STATE_PLAYING
                        elif event.key == pygame.K_m:
                            self.state = STATE_MENU
                        elif event.key == pygame.K_q:
                            save_high_score(self.high_score)
                            pygame.quit(); sys.exit()

            # Logic
            if self.state == STATE_PLAYING:
                self._step()

            # Draw
            if self.state == STATE_MENU:
                self._draw_menu()
            else:
                self._draw_bg()
                self._draw_food()
                self._draw_snake()
                self._draw_hud()
                if self.state == STATE_PAUSED:
                    self._draw_paused()
                elif self.state == STATE_GAMEOVER:
                    self._draw_gameover()

            pygame.display.flip()
            self.clock.tick(fps)

# ── Entry point ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    SnakeGame().run()