import random
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

# Данные игрока и прогресса сохраняются на сервере
player_data = {}

ENEMY_TEMPLATES = [
    {
        "name": "Слизень",
        "emoji": "🟢",
        "hp": 30,
        "speed": 1.3,
        "dmg": 8,
        "xp": 15,
        "radius": 14,
    },
    {
        "name": "Летучая мышь",
        "emoji": "🦇",
        "hp": 20,
        "speed": 2.6,
        "dmg": 6,
        "xp": 20,
        "radius": 12,
    },
    {
        "name": "Скелет",
        "emoji": "💀",
        "hp": 45,
        "speed": 1.8,
        "dmg": 12,
        "xp": 30,
        "radius": 14,
    },
    {
        "name": "Орк",
        "emoji": "👹",
        "hp": 80,
        "speed": 1.5,
        "dmg": 18,
        "xp": 50,
        "radius": 16,
    },
]

COLS, ROWS = 24, 16
TILE_SIZE = 32


def generate_level(floor):
    # 1 - стена, 0 - пол
    grid = [[1 for _ in range(COLS)] for _ in range(ROWS)]

    # Генерируем просторные комнаты для удобной стрельбы
    x, y = COLS // 2, ROWS // 2
    floor_tiles = set()
    for _ in range(220):
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                nx, ny = x + dx, y + dy
                if 1 <= nx < COLS - 1 and 1 <= ny < ROWS - 1:
                    grid[ny][nx] = 0
                    floor_tiles.add((nx, ny))
        step_x, step_y = random.choice([(0, 2), (0, -2), (2, 0), (-2, 0)])
        x = max(2, min(COLS - 3, x + step_x))
        y = max(2, min(ROWS - 3, y + step_y))

    tiles = list(floor_tiles)
    random.shuffle(tiles)

    p_tile = tiles.pop()
    stairs_tile = tiles.pop()

    # Убедимся, что лестница далеко от игрока
    while abs(p_tile[0] - stairs_tile[0]) + abs(p_tile[1] - stairs_tile[1]) < 8:
        stairs_tile = random.choice(tiles)

    enemies = []
    scale = 1 + (floor - 1) * 0.25

    # Каждый 3-й этаж — БИТВА С БОССОМ
    is_boss_floor = floor % 3 == 0

    if is_boss_floor:
        bx, by = stairs_tile
        enemies.append({
            "id": 999,
            "name": "ДРЕВНИЙ ДРАКОН (БОСС)",
            "emoji": "🐉",
            "is_boss": True,
            "hp": int(350 * (floor / 3)),
            "max_hp": int(350 * (floor / 3)),
            "speed": 1.4,
            "dmg": int(20 * scale),
            "xp": 150 * floor,
            "radius": 26,
            "x": bx * TILE_SIZE + 16,
            "y": by * TILE_SIZE + 16,
        })
    else:
        # Обычный этаж со множеством врагов
        num_enemies = min(len(tiles) // 3, 5 + floor * 2)
        for i in range(num_enemies):
            ex, ey = tiles.pop()
            # Не спавним врагов прямо на голове у игрока
            if abs(ex - p_tile[0]) + abs(ey - p_tile[1]) < 4:
                continue
            tpl = random.choice(ENEMY_TEMPLATES)
            enemies.append({
                "id": i,
                "name": tpl["name"],
                "emoji": tpl["emoji"],
                "is_boss": False,
                "hp": int(tpl["hp"] * scale),
                "max_hp": int(tpl["hp"] * scale),
                "speed": tpl["speed"],
                "dmg": int(tpl["dmg"] * scale),
                "xp": int(tpl["xp"] * scale),
                "radius": tpl["radius"],
                "x": ex * TILE_SIZE + 16,
                "y": ey * TILE_SIZE + 16,
            })

    # Спавн зелий лечения
    items = []
    for _ in range(3):
        ix, iy = tiles.pop()
        items.append({"x": ix * TILE_SIZE + 16, "y": iy * TILE_SIZE + 16})

    return {
        "floor": floor,
        "is_boss_floor": is_boss_floor,
        "grid": grid,
        "player_start": {
            "x": p_tile[0] * TILE_SIZE + 16,
            "y": p_tile[1] * TILE_SIZE + 16,
        },
        "stairs": {
            "x": stairs_tile[0] * TILE_SIZE + 16,
            "y": stairs_tile[1] * TILE_SIZE + 16,
        },
        "enemies": enemies,
        "items": items,
    }


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/new_game", methods=["POST"])
def new_game():
    player_data.clear()
    player_data.update({
        "hp": 100,
        "max_hp": 100,
        "dmg": 15,
        "fire_rate": 350,  # задержка между выстрелами в мс
        "speed": 3.2,
        "lvl": 1,
        "xp": 0,
        "next_xp": 60,
        "points": 0,
    })
    level = generate_level(1)
    return jsonify({"player": player_data, "level": level})


@app.route("/api/next_floor", methods=["POST"])
def next_floor():
    data = request.get_json()
    floor = data.get("floor", 1) + 1
    # Сохраняем текущее HP игрока при переходе
    player_data["hp"] = data.get("hp", player_data["hp"])
    level = generate_level(floor)
    return jsonify({"player": player_data, "level": level})


@app.route("/api/gain_xp", methods=["POST"])
def gain_xp():
    data = request.get_json()
    player_data["xp"] += data.get("xp", 0)

    leveled_up = False
    while player_data["xp"] >= player_data["next_xp"]:
        player_data["xp"] -= player_data["next_xp"]
        player_data["lvl"] += 1
        player_data["next_xp"] = int(player_data["next_xp"] * 1.45)
        player_data["points"] += 1
        player_data["hp"] = player_data["max_hp"]  # Лечение при уровне
        leveled_up = True

    return jsonify({"player": player_data, "leveled_up": leveled_up})


@app.route("/api/upgrade", methods=["POST"])
def upgrade():
    stat = request.get_json().get("stat")
    if player_data["points"] > 0:
        if stat == "dmg":
            player_data["dmg"] += 6
        elif stat == "rate":
            player_data["fire_rate"] = max(100, int(player_data["fire_rate"] * 0.82))
        elif stat == "speed":
            player_data["speed"] = round(min(6.0, player_data["speed"] + 0.4), 1)
        elif stat == "hp":
            player_data["max_hp"] += 30
            player_data["hp"] = player_data["max_hp"]
        player_data["points"] -= 1
    return jsonify({"player": player_data})


if __name__ == "__main__":
    app.run(debug=True)
