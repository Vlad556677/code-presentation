import pygame
import random
import math

# Инициализация Pygame
pygame.init()

# Константы игры
CELL_SIZE = 30
MAZE_WIDTH = 19
MAZE_HEIGHT = 21
SCREEN_WIDTH = MAZE_WIDTH * CELL_SIZE
SCREEN_HEIGHT = MAZE_HEIGHT * CELL_SIZE + 40  # Дополнительное место для счета

BLACK = (0, 0, 0)
YELLOW = (255, 255, 0)
BLUE = (0, 0, 255)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
PINK = (255, 182, 193)
CYAN = (0, 255, 255)
ORANGE = (255, 140, 0)

FPS = 60

# Карта лабиринта: 1 - стена, 0 - точка, 2 - энерджайзер, 3 - пустота/дом
MAZE = [
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [1,2,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,2,1],
    [1,0,1,1,0,1,1,1,0,1,0,1,1,1,0,1,1,0,1],
    [1,0,1,1,0,1,1,1,0,1,0,1,1,1,0,1,1,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,1,1,0,1,0,1,1,1,1,1,0,1,0,1,1,0,1],
    [1,0,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,0,1],
    [1,1,1,1,0,1,1,1,3,1,3,1,1,1,0,1,1,1,1],
    [3,3,3,1,0,1,3,3,3,3,3,3,3,1,0,1,3,3,3],
    [1,1,1,1,0,1,3,1,1,3,1,1,3,1,0,1,1,1,1],
    [3,3,3,3,0,3,3,1,3,3,3,1,3,3,0,3,3,3,3],
    [1,1,1,1,0,1,3,1,1,1,1,1,3,1,0,1,1,1,1],
    [3,3,3,1,0,1,3,3,3,3,3,3,3,1,0,1,3,3,3],
    [1,1,1,1,0,1,3,1,1,1,1,1,3,1,0,1,1,1,1],
    [1,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,1],
    [1,2,1,1,0,1,1,1,0,1,0,1,1,1,0,1,1,2,1],
    [1,0,0,1,0,0,0,0,0,3,0,0,0,0,0,1,0,0,1],
    [1,1,0,1,0,1,0,1,1,1,1,1,0,1,0,1,0,1,1],
    [1,0,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,0,1],
    [1,0,1,1,1,1,1,1,0,1,0,1,1,1,1,1,1,0,1],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1]
]

class Pacman:
    def __init__(self):
        self.x = 9 * CELL_SIZE + CELL_SIZE // 2
        self.y = 16 * CELL_SIZE + CELL_SIZE // 2
        self.speed = 2
        self.direction = (0, 0)
        self.next_direction = (0, 0)

    def move(self):
        if self.next_direction != (0, 0) and self.can_move(self.next_direction):
            self.direction = self.next_direction
            self.next_direction = (0, 0)

        if self.can_move(self.direction):
            self.x += self.direction[0] * self.speed
            self.y += self.direction[1] * self.speed
            
            if self.x < 0: self.x = SCREEN_WIDTH
            elif self.x > SCREEN_WIDTH: self.x = 0

    def can_move(self, direction):
        if direction == (0, 0): return False
        next_x = self.x + direction[0] * self.speed
        next_y = self.y + direction[1] * self.speed
        r = CELL_SIZE // 2 - 2
        corners = [(next_x-r, next_y-r), (next_x+r, next_y-r), (next_x-r, next_y+r), (next_x+r, next_y+r)]
        
        for cx, cy in corners:
            if cx < 0 or cx >= SCREEN_WIDTH: continue
            grid_x = int(cx // CELL_SIZE)
            grid_y = int(cy // CELL_SIZE)
            if 0 <= grid_y < len(MAZE) and 0 <= grid_x < len(MAZE[0]):
                if MAZE[grid_y][grid_x] == 1: return False
        return True

    def draw(self, screen):
        pygame.draw.circle(screen, YELLOW, (int(self.x), int(self.y)), CELL_SIZE // 2 - 2)

class Ghost:
    def __init__(self, color, scatter_target):
        self.color = color
        self.scatter_target = scatter_target
        self.reset()

    def reset(self):
        self.x = 9 * CELL_SIZE + CELL_SIZE // 2
        self.y = 10 * CELL_SIZE + CELL_SIZE // 2
        self.speed = 2
        self.direction = (0, -1)
        self.mode = "CHASE"
        self.frightened_timer = 0

    def move(self, pacman_pos, blinky_pos=None):
        if self.frightened_timer > 0:
            self.frightened_timer -= 1
            if self.frightened_timer == 0:
                self.mode = "CHASE"
                self.speed = 2

        if int(self.x) % CELL_SIZE == CELL_SIZE // 2 and int(self.y) % CELL_SIZE == CELL_SIZE // 2:
            grid_x = int(self.x // CELL_SIZE)
            grid_y = int(self.y // CELL_SIZE)
            
            valid_directions = []
            for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                if dx == -self.direction[0] and dy == -self.direction[1]: continue
                nx, ny = grid_x + dx, grid_y + dy
                if 0 <= nx < MAZE_WIDTH and 0 <= ny < MAZE_HEIGHT and MAZE[ny][nx] != 1:
                    valid_directions.append((dx, dy))
            
            if not valid_directions: valid_directions.append((-self.direction[0], -self.direction[1]))

            if self.mode == "FRIGHTENED":
                self.direction = random.choice(valid_directions)
            else:
                target = self.get_target(pacman_pos, blinky_pos)
                best_dir = valid_directions[0]
                min_dist = float('inf')
                for dx, dy in valid_directions:
                    nx = (grid_x + dx) * CELL_SIZE + CELL_SIZE // 2
                    ny = (grid_y + dy) * CELL_SIZE + CELL_SIZE // 2
                    dist = math.hypot(nx - target[0], ny - target[1])
                    if dist < min_dist:
                        min_dist, best_dir = dist, (dx, dy)
                self.direction = best_dir

        self.x += self.direction[0] * self.speed
        self.y += self.direction[1] * self.speed

    def get_target(self, pacman_pos, blinky_pos):
        px, py, pdx, pdy = pacman_pos
        if self.color == RED: return (px, py)
        elif self.color == PINK: return (px + pdx * 4 * CELL_SIZE, py + pdy * 4 * CELL_SIZE)
        elif self.color == CYAN and blinky_pos:
            tx, ty = px + pdx * 2 * CELL_SIZE, py + pdy * 2 * CELL_SIZE
            return (tx + (tx - blinky_pos[0]), ty + (ty - blinky_pos[1]))
        elif self.color == ORANGE:
            if math.hypot(self.x - px, self.y - py) > 8 * CELL_SIZE: return (px, py)
            else: return self.scatter_target
        return (px, py)

    def draw(self, screen):
        color = (0, 0, 255) if self.mode == "FRIGHTENED" else self.color
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), CELL_SIZE // 2 - 2)
        pygame.draw.circle(screen, WHITE, (int(self.x) - 4, int(self.y) - 3), 3)
        pygame.draw.circle(screen, WHITE, (int(self.x) + 4, int(self.y) - 3), 3)

def main():
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Python Pacman")
    clock = pygame.time.Clock()
    
    pacman = Pacman()
    ghosts = [Ghost(RED, (SCREEN_WIDTH, 0)), Ghost(PINK, (0, 0)), 
              Ghost(CYAN, (SCREEN_WIDTH, SCREEN_HEIGHT)), Ghost(ORANGE, (0, SCREEN_HEIGHT))]
    
    score, lives = 0, 3
    font = pygame.font.SysFont("Arial", 24)
    current_maze = [row[:] for row in MAZE]
    running, game_over = True, False
    
    while running:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT: running = False
            elif event.type == pygame.KEYDOWN:
                if game_over and event.key == pygame.K_r:
                    pacman, score, lives, game_over = Pacman(), 0, 3, False
                    for g in ghosts: g.reset()
                    current_maze = [row[:] for row in MAZE]
                elif not game_over:
                    if event.key == pygame.K_LEFT: pacman.next_direction = (-1, 0)
                    elif event.key == pygame.K_RIGHT: pacman.next_direction = (1, 0)
                    elif event.key == pygame.K_UP: pacman.next_direction = (0, -1)
                    elif event.key == pygame.K_DOWN: pacman.next_direction = (0, 1)

        if not game_over:
            pacman.move()
            grid_x, grid_y = int(pacman.x // CELL_SIZE), int(pacman.y // CELL_SIZE)
            
            if 0 <= grid_x < MAZE_WIDTH and 0 <= grid_y < MAZE_HEIGHT:
                if current_maze[grid_y][grid_x] == 0:
                    current_maze[grid_y][grid_x], score = 3, score + 10
                elif current_maze[grid_y][grid_x] == 2:
                    current_maze[grid_y][grid_x], score = 3, score + 50
                    for g in ghosts:
                        g.mode, g.frightened_timer, g.speed = "FRIGHTENED", 360, 1
            
            blinky_pos = (ghosts[0].x, ghosts[0].y)
            for g in ghosts:
                g.move((pacman.x, pacman.y, pacman.direction[0], pacman.direction[1]), blinky_pos)
                if math.hypot(pacman.x - g.x, pacman.y - g.y) < CELL_SIZE // 2 + 5:
                    if g.mode == "FRIGHTENED":
                        g.reset()
                        score += 200
                    else:
                        lives -= 1
                        if lives <= 0: game_over = True
                        else:
                            pacman = Pacman()
                            for ghost in ghosts: ghost.reset()

            if not any(0 in row or 2 in row for row in current_maze): game_over = True

        screen.fill(BLACK)
        for row in range(MAZE_HEIGHT):
            for col in range(MAZE_WIDTH):
                val = current_maze[row][col]
                cx, cy = col * CELL_SIZE + CELL_SIZE // 2, row * CELL_SIZE + CELL_SIZE // 2
                if val == 1: pygame.draw.rect(screen, BLUE, (col*CELL_SIZE, row*CELL_SIZE, CELL_SIZE, CELL_SIZE), 1)
                elif val == 0: pygame.draw.circle(screen, WHITE, (cx, cy), 3)
                elif val == 2: pygame.draw.circle(screen, WHITE, (cx, cy), 7)

        pacman.draw(screen)
        for g in ghosts: g.draw(screen)
            
        score_text = font.render(f"SCORE: {score}   LIVES: {lives}", True, WHITE)
        screen.blit(score_text, (10, SCREEN_HEIGHT - 35))
        
        if game_over:
            msg = "GAME OVER! Press R to Restart" if lives <= 0 else "YOU WIN! Press R to Restart"
            over_text = font.render(msg, True, RED if lives <= 0 else YELLOW)
            screen.blit(over_text, (SCREEN_WIDTH // 6, SCREEN_HEIGHT // 2))

        pygame.display.flip()
    pygame.quit()

if __name__ == "__main__":
    main()
