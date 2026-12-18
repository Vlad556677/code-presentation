from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

game_stats = {"deaths": 0}

# Новые механики Версии 2.0:
# "saw"          — вращающаяся пила (едет из x в target_x при пересечении trigger_x)
# "gravity_flip" — зона/триггер переворота гравитации
# "invert"       — триггер инверсии кнопок A и D
# "slide_wall"   — стена, которая внезапно выезжает перед лицом игрока
# "fake_door"    — фальшивая дверь (убивает при касании)

LEVELS_V2 = [
    # УРОВЕНЬ 1: Бешеная пила сзади и спереди
    {
        "id": 1,
        "title": "Уровень 1 (v2): Осторожно, пилы!",
        "spawn": {"x": 60, "y": 300},
        "door": {"x": 710, "y": 290, "w": 40, "h": 60},
        "invert_x": None,
        "gravity_flip_x": None,
        "blocks": [
            {"x": 0, "y": 350, "w": 800, "h": 100, "type": "solid"},
            # Обычный прыжок для отвлечения внимания
            {"x": 260, "y": 325, "w": 45, "h": 25, "type": "spike"},
            # Пила, которая вылетает навстречу из-за двери!
            {
                "x": 820,
                "y": 325,
                "w": 44,
                "h": 44,
                "type": "saw",
                "trigger_x": 380,
                "vx": -7.5,
                "vy": 0,
            },
        ],
    },
    # УРОВЕНЬ 2: Зеркальный мозг (Инверсия управления)
    {
        "id": 2,
        "title": "Уровень 2 (v2): Сломанная клавиатура",
        "spawn": {"x": 60, "y": 300},
        "door": {"x": 710, "y": 290, "w": 40, "h": 60},
        "invert_x": 240,  # На x=240 кнопки A и D меняются местами!
        "gravity_flip_x": None,
        "blocks": [
            {"x": 0, "y": 350, "w": 360, "h": 100, "type": "solid"},
            # Пропасть в самый неподходящий момент после инверсии
            {"x": 450, "y": 350, "w": 350, "h": 100, "type": "solid"},
            {"x": 580, "y": 325, "w": 50, "h": 25, "type": "spike"},
        ],
    },
      # УРОВЕНЬ 3: Переворот гравитации
    {
        "id": 3,
        "title": "Уровень 3 (v2): Потолок — это новый пол",
        "spawn": {"x": 60, "y": 300},
        "door": {"x": 710, "y": 80, "w": 40, "h": 60},  # Дверь висит на потолке!
        "invert_x": None,
        "gravity_flip_x": 240,  # Гравитация переворачивается вверх!
        "blocks": [
            # Нижний пол и шипы в конце
            {"x": 0, "y": 350, "w": 450, "h": 100, "type": "solid"},
            {"x": 320, "y": 325, "w": 130, "h": 25, "type": "spike"},
            # Сплошной верхний потолок по всей ширине (чтобы не улетать в дыру)
            {"x": 0, "y": 0, "w": 800, "h": 80, "type": "solid"},
            # Шипы на потолке, которые нужно перепрыгнуть вверх ногами
            {"x": 460, "y": 80, "w": 55, "h": 25, "type": "ceiling_spike"},
        ],
    },
    # УРОВЕНЬ 4: Дверь-предатель
    {
        "id": 4,
        "title": "Уровень 4 (v2): Не верь глазам своим",
        "spawn": {"x": 60, "y": 300},
        # Настоящая дверь спрятана слева сверху!
        "door": {"x": 60, "y": 140, "w": 40, "h": 60},
        "invert_x": None,
        "gravity_flip_x": None,
        "blocks": [
            {"x": 0, "y": 350, "w": 800, "h": 100, "type": "solid"},
            # Платформы, чтобы забраться к настоящей двери
            {"x": 220, "y": 270, "w": 110, "h": 20, "type": "solid"},
            {"x": 40, "y": 200, "w": 120, "h": 20, "type": "solid"},
            # Фальшивая дверь справа (выглядит как настоящая, но убивает!)
            {"x": 700, "y": 290, "w": 40, "h": 60, "type": "fake_door"},
        ],
    },
    # УРОВЕНЬ 5: Безумный микс
    {
        "id": 5,
        "title": "Уровень 5 (v2): Финальное безумие",
        "spawn": {"x": 50, "y": 300},
        "door": {"x": 720, "y": 290, "w": 40, "h": 60},
        "invert_x": 380,
        "gravity_flip_x": None,
        "blocks": [
            {"x": 0, "y": 350, "w": 230, "h": 100, "type": "solid"},
            # Проваливающийся мост
            {
                "x": 230,
                "y": 350,
                "w": 110,
                "h": 100,
                "type": "fall",
                "trigger_x": 190,
            },
            {"x": 340, "y": 350, "w": 460, "h": 100, "type": "solid"},
            # Внезапная стена перед самой дверью, которую надо перепрыгнуть с инверсией
            {
                "x": 630,
                "y": 350,
                "w": 30,
                "h": 95,
                "type": "popup_wall",
                "target_y": 255,
                "trigger_x": 540,
            },
            # Пила в догонку
            {
                "x": -50,
                "y": 325,
                "w": 44,
                "h": 44,
                "type": "saw",
                "trigger_x": 420,
                "vx": 5.2,
                "vy": 0,
            },
        ],
    },
]


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/level/<int:level_num>", methods=["GET"])
def get_level(level_num):
    if 1 <= level_num <= len(LEVELS_V2):
        return jsonify({
            "level": LEVELS_V2[level_num - 1],
            "total_levels": len(LEVELS_V2),
            "deaths": game_stats["deaths"],
        })
    return jsonify({"win": True, "deaths": game_stats["deaths"]})


@app.route("/api/death", methods=["POST"])
def record_death():
    game_stats["deaths"] += 1
    return jsonify({"deaths": game_stats["deaths"]})


@app.route("/api/reset", methods=["POST"])
def reset_stats():
    game_stats["deaths"] = 0
    return jsonify({"deaths": 0})


if __name__ == "__main__":
    app.run(debug=True)
