import pygame
import math
import sys

# Инициализация Pygame
pygame.init()

# Настройки окна симуляции
WIDTH, HEIGHT = 900, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Solar System Simulation (Gravity Physics)")

# Цвета для космоса и планет
BACKGROUND = (10, 10, 18)
WHITE = (255, 255, 255)
YELLOW = (255, 220, 0)
BLUE = (60, 130, 240)
GREY = (150, 150, 150)
ORANGE = (255, 140, 0)
RED = (220, 60, 40)
BROWN = (190, 150, 100)

clock = pygame.time.Clock()

# --- ФИЗИЧЕСКИЕ КОНСТАНТЫ (Масштабированные для 2D экрана) ---
G = 0.5  # Гравитационная постоянная для симуляции
TIMESTEP = 1  # Скорость течения времени (шаг симуляции)

class CelestialBody:
    def __init__(self, name, x, y, radius, color, mass, vy=0):
        self.name = name
        self.x = x  # Позиция X
        self.y = y  # Позиция Y
        self.radius = radius  # Визуальный размер
        self.color = color
        self.mass = mass  # Масса объекта
        
        self.vx = 0  # Начальная скорость X
        self.vy = vy  # Начальная скорость Y (задаёт вращение)
        
        self.trail = []  # Список прошлых позиций для отрисовки орбиты

    def draw(self, screen, camera_offset, zoom_level):
        # Рассчитываем координаты на экране с учетом зума и сдвига камеры
        screen_x = int((self.x + camera_offset[0]) * zoom_level + WIDTH // 2)
        screen_y = int((self.y + camera_offset[1]) * zoom_level + HEIGHT // 2)
        scaled_radius = max(2, int(self.radius * zoom_level))

        # Отрисовка траектории (орбиты) планеты
        if len(self.trail) > 1:
            scaled_trail = []
            for tx, ty in self.trail:
                sx = int((tx + camera_offset[0]) * zoom_level + WIDTH // 2)
                sy = int((ty + camera_offset[1]) * zoom_level + HEIGHT // 2)
                scaled_trail.append((sx, sy))
            
            # Рисуем тонкую линию орбиты
            if len(scaled_trail) > 1:
                pygame.draw.lines(screen, (self.color[0]//3, self.color[1]//3, self.color[2]//3), False, scaled_trail, 1)

        # Отрисовка самого космического тела
        pygame.draw.circle(screen, self.color, (screen_x, screen_y), scaled_radius)

    def calculate_attraction(self, other):
        # Расстояние между телами
        dx = other.x - self.x
        dy = other.y - self.y
        distance = math.hypot(dx, dy)

        if distance == 0:
            return 0, 0

        # Закон всемирного тяготения: F = G * (m1 * m2) / r^2
        force = G * (self.mass * other.mass) / (distance ** 2)
        
        # Разложение силы на векторы X и Y
        angle = math.atan2(dy, dx)
        fx = math.cos(angle) * force
        fy = math.sin(angle) * force
        return fx, fy

    def update_position(self, bodies):
        total_fx = 0
        total_fy = 0
        
        # Считаем суммарную силу притяжения от всех остальных космических тел
        for body in bodies:
            if self == body:
                continue
            fx, fy = self.calculate_attraction(body)
            total_fx += fx
            total_fy += fy

        # Изменение скорости на основе силы и массы (a = F / m)
        self.vx += total_fx / self.mass * TIMESTEP
        self.vy += total_fy / self.mass * TIMESTEP

        # Изменение координат положения
        self.x += self.vx * TIMESTEP
        self.y += self.vy * TIMESTEP
        
        # Добавляем позицию в след орбиты
        self.trail.append((self.x, self.y))
        if len(self.trail) > 300:  # Ограничение длины следа орбиты
            self.trail.pop(0)


def main():
    # --- СОЗДАНИЕ КОСМИЧЕСКИХ ТЕЛ ---
    # Параметры: Имя, X, Y, Визуальный Радиус, Цвет, Масса, Начальная скорость Y
    sun = CelestialBody("Sun", 0, 0, 24, YELLOW, 20000)
    
    # Скорости подобраны так, чтобы планеты удерживались на стабильных эллиптических орбитах
    mercury = CelestialBody("Mercury", 50, 0, 4, GREY, 5, vy=14)
    venus = CelestialBody("Venus", 90, 0, 7, ORANGE, 15, vy=10.5)
    earth = CelestialBody("Earth", 140, 0, 8, BLUE, 20, vy=8.5)
    mars = CelestialBody("Mars", 190, 0, 6, RED, 12, vy=7.2)
    jupiter = CelestialBody("Jupiter", 290, 0, 16, BROWN, 150, vy=5.8)
    
    bodies = [sun, mercury, venus, earth, mars, jupiter]

    # Переменные управления камерой
    zoom_level = 1.5
    camera_offset = [0, 0]
    is_dragging = False
    last_mouse_pos = (0, 0)
    paused = False

    running = True
    while running:
        screen.fill(BACKGROUND)
        
        # Обработка пользовательского ввода и мыши
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    paused = not paused  # Пауза по пробелу
                    
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Нажата левая кнопка мыши (перетаскивание)
                    is_dragging = True
                    last_mouse_pos = pygame.mouse.get_pos()
                elif event.button == 4:  # Колесико вверх (приближение)
                    zoom_level = min(5.0, zoom_level + 0.1)
                elif event.button == 5:  # Колесико вниз (отдаление)
                    zoom_level = max(0.2, zoom_level - 0.1)
                    
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    is_dragging = False
                    
            elif event.type == pygame.MOUSEMOTION:
                if is_dragging:
                    mouse_x, mouse_y = pygame.mouse.get_pos()
                    # Меняем сдвиг камеры в зависимости от движения мыши
                    camera_offset[0] += (mouse_x - last_mouse_pos[0]) / zoom_level
                    camera_offset[1] += (mouse_y - last_mouse_pos[1]) / zoom_level
                    last_mouse_pos = (mouse_x, mouse_y)

        # Обновление физики движения планет (если нет паузы)
        if not paused:
            for body in bodies:
                body.update_position(bodies)

        # Отрисовка всех объектов на экране
        for body in bodies:
            body.draw(screen, camera_offset, zoom_level)

        # Отображение панели инструкций на экране
        font = pygame.font.SysFont("Arial", 16)
        text_pause = "[SPACE] - Пауза" if not paused else "[SPACE] - Возобновить"
        hud_lines = [
            text_pause,
            "Колёсико мыши — Масштаб (Зум)",
            "Зажмите ЛКМ и двигайте — Перемещение камеры"
        ]
        
        for i, line in enumerate(hud_lines):
            render_text = font.render(line, True, WHITE)
            screen.blit(render_text, (20, 20 + i * 22))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
