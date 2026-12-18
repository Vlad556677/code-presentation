
import os
import json
import time
import random
import tkinter as tk
from tkinter import messagebox, simpledialog, scrolledtext
from tkinter import font as tkfont

try:
    import winsound
    SOUND_ENGINE = "winsound"
except Exception:
    SOUND_ENGINE = "none"


APP_NAME = "Морской бой: Чёрный алмаз"
APP_VERSION = "2.0"
BOARD_SIZE = 10
CELL = 36
POLL_MS = 600
TURN_TIME = 60

GAME_FILE = "bd_battleship_room_{room}.json"
SETTINGS_FILE = "bd_battleship_settings.json"
STATS_FILE = "bd_battleship_stats.json"
PROFILE_FILE = "bd_battleship_profile.json"

SHIP_SIZES = [4, 3, 3, 2, 2, 2, 1, 1, 1, 1]
TOTAL_SHIP_CELLS = sum(SHIP_SIZES)

THEMES = {
    "Чёрный алмаз": {
        "bg": "#070b14",
        "panel": "#101a2b",
        "panel2": "#16243c",
        "sea": "#12325a",
        "sea2": "#0e2748",
        "border": "#4cc9f0",
        "text": "#e8f1ff",
        "muted": "#8ea9c9",
        "accent": "#ffd166",
        "danger": "#ff4d6d",
        "success": "#4ade80",
        "ship": "#94a3b8",
        "preview": "#38bdf8",
        "button": "#1e3a5f",
        "button_hover": "#2b527f",
    },
    "Неоновый океан": {
        "bg": "#050510",
        "panel": "#101024",
        "panel2": "#181836",
        "sea": "#131a3a",
        "sea2": "#0d1229",
        "border": "#00e5ff",
        "text": "#e6faff",
        "muted": "#7fd8e8",
        "accent": "#ff2bd6",
        "danger": "#ff3860",
        "success": "#00ff9d",
        "ship": "#7f8cff",
        "preview": "#00e5ff",
        "button": "#1b1b3a",
        "button_hover": "#2b2b5c",
    },
    "Полярная ночь": {
        "bg": "#0b1120",
        "panel": "#111827",
        "panel2": "#1f2937",
        "sea": "#1e3a5f",
        "sea2": "#172554",
        "border": "#93c5fd",
        "text": "#e5e7eb",
        "muted": "#9ca3af",
        "accent": "#fbbf24",
        "danger": "#f87171",
        "success": "#34d399",
        "ship": "#cbd5e1",
        "preview": "#60a5fa",
        "button": "#1e293b",
        "button_hover": "#334155",
    },
    "Огонь и лёд": {
        "bg": "#0d0d12",
        "panel": "#171721",
        "panel2": "#22222e",
        "sea": "#263449",
        "sea2": "#1b2536",
        "border": "#7dd3fc",
        "text": "#f8fafc",
        "muted": "#94a3b8",
        "accent": "#fb923c",
        "danger": "#ef4444",
        "success": "#22c55e",
        "ship": "#a8a29e",
        "preview": "#38bdf8",
        "button": "#27272a",
        "button_hover": "#3f3f46",
    },
}


def now():
    return time.time()


def safe_room_name(room):
    return "".join(ch for ch in room if ch.isalnum() or ch in "-_")


def game_path(room):
    return GAME_FILE.format(room=safe_room_name(room))


def load_json(path, default=None):
    if not os.path.exists(path):
        return default

    try:
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)
    except Exception:
        return default


def save_json(path, data):
    temporary = path + ".tmp"

    try:
        with open(temporary, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)

        os.replace(temporary, path)
        return True
    except Exception:
        return False


def load_state(room):
    return load_json(game_path(room))


def save_state(room, state):
    return save_json(game_path(room), state)


def create_state(room):
    return {
        "version": 3,
        "room": room,
        "created": now(),
        "updated": now(),
        "phase": "placing",
        "players": [],
        "names": {},
        "ready": [],
        "boards": {},
        "shots": {},
        "fleet": {},
        "turn": "",
        "winner": "",
        "turn_started": 0,
        "chat": [],
        "history": [],
        "rematch_votes": [],
        "last_action": "",
    }


def empty_board():
    return [["." for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]


def can_place(board, row, col, size, horizontal):
    cells = []

    if horizontal:
        if col + size > BOARD_SIZE:
            return False, []
        cells = [(row, col + i) for i in range(size)]
    else:
        if row + size > BOARD_SIZE:
            return False, []
        cells = [(row + i, col) for i in range(size)]

    for r, c in cells:
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                nr, nc = r + dr, c + dc

                if 0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE:
                    if board[nr][nc] != ".":
                        return False, []

    return True, cells


def place_ship(board, cells):
    for row, col in cells:
        board[row][col] = "S"


def random_board():
    board = empty_board()

    for size in SHIP_SIZES:
        placed = False
        attempts = 0

        while not placed and attempts < 1000:
            attempts += 1
            row = random.randint(0, BOARD_SIZE - 1)
            col = random.randint(0, BOARD_SIZE - 1)
            horizontal = random.choice([True, False])

            ok, cells = can_place(board, row, col, size, horizontal)

            if ok:
                place_ship(board, cells)
                placed = True

        if not placed:
            return random_board()

    return board


def find_ship_cells(board, row, col):
    if board[row][col] != "S":
        return []

    cells = [(row, col)]
    visited = {(row, col)}
    queue = [(row, col)]

    while queue:
        current_row, current_col = queue.pop(0)

        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = current_row + dr, current_col + dc

            if 0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE:
                if (nr, nc) not in visited and board[nr][nc] == "S":
                    visited.add((nr, nc))
                    cells.append((nr, nc))
                    queue.append((nr, nc))

    return cells


def ship_sunk(board, shots, cells):
    return all(shots[r][c] == "hit" for r, c in cells)


def ships_alive(board, shots):
    alive = 0

    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):
            if board[row][col] == "S" and shots[row][col] != "hit":
                alive += 1

    return alive


def ship_cells_alive(board, shots, cells):
    return [cell for cell in cells if shots[cell[0]][cell[1]] != "hit"]


def format_cell(row, col):
    return f"{chr(65 + col)}{row + 1}"


def play_sound(kind, enabled=True):
    if not enabled or SOUND_ENGINE != "winsound":
        return

    try:
        if kind == "click":
            winsound.MessageBeep(winsound.MB_OK)
        elif kind == "place":
            winsound.MessageBeep(winsound.MB_OK)
        elif kind == "hit":
            winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
        elif kind == "miss":
            winsound.MessageBeep(winsound.MB_OK)
        elif kind == "sunk":
            winsound.MessageBeep(winsound.MB_ICONHAND)
        elif kind == "win":
            winsound.MessageBeep(winsound.MB_ICONASTERISK)
        elif kind == "lose":
            winsound.MessageBeep(winsound.MB_ICONHAND)
        elif kind == "message":
            winsound.MessageBeep(winsound.MB_OK)
    except Exception:
        pass


def default_settings():
    return {
        "theme": "Чёрный алмаз",
        "sound": True,
        "animations": True,
        "timer": True,
        "turn_time": TURN_TIME,
        "poll_ms": POLL_MS,
        "show_coordinates": True,
        "show_grid": True,
        "auto_scroll_chat": True,
    }


def default_stats():
    return {
        "games": 0,
        "wins": 0,
        "losses": 0,
        "shots": 0,
        "hits": 0,
        "sunk": 0,
        "best_accuracy": 0.0,
        "achievements": [],
    }


def default_profile():
    return {
        "name": "Игрок",
        "created": now(),
        "last_room": "",
    }


class Achievement:
    def __init__(self, key, title, description, condition):
        self.key = key
        self.title = title
        self.description = description
        self.condition = condition


ACHIEVEMENTS = [
    Achievement(
        "first_win",
        "Первая победа",
        "Победите в первой партии.",
        lambda stats: stats["wins"] >= 1
    ),
    Achievement(
        "five_wins",
        "Морской волк",
        "Победите в 5 партиях.",
        lambda stats: stats["wins"] >= 5
    ),
    Achievement(
        "ten_wins",
        "Адмирал",
        "Победите в 10 партиях.",
        lambda stats: stats["wins"] >= 10
    ),
    Achievement(
        "sharpshooter",
        "Снайпер",
        "Добейтесь точности не ниже 50%.",
        lambda stats: stats.get("best_accuracy", 0) >= 50
    ),
    Achievement(
        "hunter",
        "Охотник",
        "Потопите 10 кораблей.",
        lambda stats: stats.get("sunk", 0) >= 10
    ),
    Achievement(
        "veteran",
        "Ветеран",
        "Сыграйте 10 партий.",
        lambda stats: stats["games"] >= 10
    ),
]


def check_achievements(stats):
    unlocked = []

    for achievement in ACHIEVEMENTS:
        if achievement.key in stats["achievements"]:
            continue

        try:
            if achievement.condition(stats):
                stats["achievements"].append(achievement.key)
                unlocked.append(achievement)
        except Exception:
            pass

    return unlocked


class Theme:
    def __init__(self, name):
        self.name = name
        self.colors = THEMES.get(name, THEMES["Чёрный алмаз"])

    def get(self, key):
        return self.colors.get(key, "#ffffff")


class SoundManager:
    def __init__(self, settings):
        self.settings = settings

    def play(self, kind):
        play_sound(kind, self.settings.get("sound", True))


class ProfileManager:
    def __init__(self):
        self.profile = load_json(PROFILE_FILE, default_profile())

    def save(self):
        save_json(PROFILE_FILE, self.profile)


class StatsManager:
    def __init__(self):
        self.stats = load_json(STATS_FILE, default_stats())

    def save(self):
        save_json(STATS_FILE, self.stats)

    def add_result(self, won):
        self.stats["games"] += 1

        if won:
            self.stats["wins"] += 1
        else:
            self.stats["losses"] += 1

        if self.stats["shots"] > 0:
            accuracy = round(100 * self.stats["hits"] / self.stats["shots"], 1)
        else:
            accuracy = 0.0

        self.stats["best_accuracy"] = max(
            self.stats.get("best_accuracy", 0),
            accuracy
        )

        unlocked = check_achievements(self.stats)
        self.save()

        return unlocked


class SettingsManager:
    def __init__(self):
        self.settings = load_json(SETTINGS_FILE, default_settings())

        for key, value in default_settings().items():
            self.settings.setdefault(key, value)

    def save(self):
        save_json(SETTINGS_FILE, self.settings)


class AnimatedButton(tk.Button):
    def __init__(self, master, theme, command=None, text="", **kwargs):
        self.theme = theme
        self.command = command

        super().__init__(
            master,
            text=text,
            command=self.on_click,
            font=("Segoe UI", 10, "bold"),
            bg=theme.get("button"),
            fg=theme.get("text"),
            activebackground=theme.get("button_hover"),
            activeforeground=theme.get("text"),
            relief="flat",
            bd=0,
            padx=14,
            pady=7,
            cursor="hand2",
            **kwargs,
        )

        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)

    def on_click(self):
        if self.command:
            self.command()

    def on_enter(self, event):
        self.config(bg=self.theme.get("button_hover"))

    def on_leave(self, event):
        self.config(bg=self.theme.get("button"))


class Field:
    def __init__(self, app, canvas, offset_x, offset_y, is_enemy=False):
        self.app = app
        self.canvas = canvas
        self.offset_x = offset_x
        self.offset_y = offset_y
        self.is_enemy = is_enemy

    def cell_at(self, event):
        col = (event.x - self.offset_x) // CELL
        row = (event.y - self.offset_y) // CELL

        if 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE:
            return row, col

        return None

    def cell_coords(self, row, col):
        x1 = self.offset_x + col * CELL
        y1 = self.offset_y + row * CELL
        x2 = x1 + CELL
        y2 = y1 + CELL

        return x1, y1, x2, y2

    def draw_labels(self):
        theme = self.app.theme

        for i in range(BOARD_SIZE):
            x = self.offset_x + i * CELL
            y = self.offset_y + i * CELL

            self.canvas.create_text(
                x + CELL // 2,
                self.offset_y - 18,
                text=str(i + 1),
                fill=theme.get("muted"),
                font=("Segoe UI", 9, "bold"),
            )

            self.canvas.create_text(
                self.offset_x - 18,
                y + CELL // 2,
                text=str(i + 1),
                fill=theme.get("muted"),
                font=("Segoe UI", 9, "bold"),
            )

    def draw_cell(self, row, col, fill, outline, width=1):
        x1, y1, x2, y2 = self.cell_coords(row, col)

        self.canvas.create_rectangle(
            x1, y1, x2, y2,
            fill=fill,
            outline=outline,
            width=width,
        )

    def draw_hit(self, row, col):
        x1, y1, x2, y2 = self.cell_coords(row, col)
        theme = self.app.theme

        self.canvas.create_line(
            x1 + 8, y1 + 8, x2 - 8, y2 - 8,
            fill=theme.get("danger"),
            width=4,
        )

        self.canvas.create_line(
            x1 + 8, y2 - 8, x2 - 8, y1 + 8,
            fill=theme.get("danger"),
            width=4,
        )

    def draw_miss(self, row, col):
        x1, y1, x2, y2 = self.cell_coords(row, col)
        theme = self.app.theme

        self.canvas.create_oval(
            x1 + CELL // 2 - 5, y1 + CELL // 2 - 5,
            x1 + CELL // 2 + 5, y1 + CELL // 2 + 5,
            fill=theme.get("muted"),
            outline="",
        )


class GameLogic:
    @staticmethod
    def is_valid_shot(shots, row, col):
        return shots[row][col] == "."

    @staticmethod
    def apply_shot(board, shots, row, col):
        if board[row][col] == "S":
            shots[row][col] = "hit"
            return "hit"

        shots[row][col] = "miss"
        return "miss"

    @staticmethod
    def check_victory(board, shots):
        return ships_alive(board, shots) == 0


class ChatManager:
    def __init__(self, app):
        self.app = app

    def add_message(self, player, text, system=False):
        self.app.state.setdefault("chat", []).append(
            {
                "player": player,
                "text": text,
                "time": time.strftime("%H:%M:%S"),
                "system": system,
            }
        )

        if len(self.app.state["chat"]) > 300:
            self.app.state["chat"] = self.app.state["chat"][-300:]

    def render(self):
        chat_box = self.app.chat_box
        chat_box.config(state="normal")
        chat_box.delete("1.0", "end")

        for message in self.app.state.get("chat", []):
            prefix = "СИСТЕМА" if message.get("system") else message.get("player", "Игрок")
            chat_box.insert(
                "end",
                f"[{message.get('time', '')}] {prefix}: {message.get('text', '')}\n"
            )

        chat_box.config(state="disabled")

        if self.app.settings.get("auto_scroll_chat", True):
            chat_box.see("end")


class HistoryManager:
    def __init__(self, app):
        self.app = app

    def add(self, text):
        self.app.state.setdefault("history", []).append(
            {
                "time": time.strftime("%H:%M:%S"),
                "text": text,
            }
        )

        if len(self.app.state["history"]) > 200:
            self.app.state["history"] = state_history_trim(
                self.app.state["history"]
            )

    def render(self):
        history_box = self.app.history_box
        history_box.config(state="normal")
        history_box.delete("1.0", "end")

        for item in self.app.state.get("history", []):
            history_box.insert(
                "end",
                f"[{item.get('time', '')}] {item.get('text', '')}\n"
            )

        history_box.config(state="disabled")
        history_box.see("end")


def state_history_trim(history):
    return history[-200:]


class BattleshipApp:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_NAME)
        self.root.configure(bg="#070b14")
        self.root.resizable(False, False)

        self.settings_manager = SettingsManager()
        self.settings = self.settings_manager.settings

        self.theme = Theme(self.settings.get("theme", "Чёрный алмаз"))
        self.sound = SoundManager(self.settings)
        self.profile_manager = ProfileManager()
        self.stats_manager = StatsManager()

        self.profile = self.profile_manager.profile
        self.stats = self.stats_manager.stats

        self.room = ""
        self.player = ""
        self.opponent = ""
        self.spectator = False
        self.state = None

        self.ship_index = 0
        self.horizontal = True
        self.preview = []
        self.last_updated = 0
        self.message = ""
        self.last_winner = ""
        self.animation_cells = []
        self.animation_step = 0
        self.turn_deadline = 0

        self.build_menu()

    def apply_theme(self):
        theme = self.theme

        self.root.configure(bg=theme.get("bg"))

        for widget in self.root.winfo_children():
            try:
                widget.configure(bg=theme.get("bg"))
            except Exception:
                pass

    def build_menu(self):
        self.clear_window()

        frame = tk.Frame(self.root, bg=self.theme.get("bg"))
        frame.pack(fill="both", expand=True, padx=30, pady=30)

        title = tk.Label(
            frame,
            text=APP_NAME,
            font=("Segoe UI", 28, "bold"),
            fg=self.theme.get("accent"),
            bg=self.theme.get("bg"),
        )
        title.pack(pady=(0, 6))

        subtitle = tk.Label(
            frame,
            text=f"Версия {APP_VERSION} | Сетевая игра через общую папку",
            font=("Segoe UI", 11),
            fg=self.theme.get("muted"),
            bg=self.theme.get("bg"),
        )
        subtitle.pack(pady=(0, 24))

        name_frame = tk.Frame(frame, bg=self.theme.get("panel"))
        name_frame.pack(fill="x", pady=8, ipady=10, padx=10)

        tk.Label(
            name_frame,
            text="Ваше имя:",
            font=("Segoe UI", 11),
            fg=self.theme.get("text"),
            bg=self.theme.get("panel"),
        ).pack(side="left", padx=12)

        self.name_entry = tk.Entry(
            name_frame,
            font=("Segoe UI", 12),
            bg=self.theme.get("panel2"),
            fg=self.theme.get("text"),
            insertbackground=self.theme.get("text"),
            relief="flat",
            width=28,
        )
        self.name_entry.insert(0, self.profile.get("name", "Игрок"))
        self.name_entry.pack(side="left", padx=8, ipady=6)

        room_frame = tk.Frame(frame, bg=self.theme.get("panel"))
        room_frame.pack(fill="x", pady=8, ipady=10, padx=10)

        tk.Label(
            room_frame,
            text="Комната:",
            font=("Segoe UI", 11),
            fg=self.theme.get("text"),
            bg=self.theme.get("panel"),
        ).pack(side="left", padx=12)

        self.room_entry = tk.Entry(
            room_frame,
            font=("Segoe UI", 12),
            bg=self.theme.get("panel2"),
            fg=self.theme.get("text"),
            insertbackground=self.theme.get("text"),
            relief="flat",
            width=28,
        )
        self.room_entry.insert(0, self.profile.get("last_room", "sea1"))
        self.room_entry.pack(side="left", padx=8, ipady=6)

        buttons = tk.Frame(frame, bg=self.theme.get("bg"))
        buttons.pack(pady=20)

        AnimatedButton(
            buttons,
            self.theme,
            text="Создать / войти в комнату",
            command=self.join_room,
        ).pack(side="left", padx=6)

        AnimatedButton(
            buttons,
            self.theme,
            text="Настройки",
            command=self.open_settings,
        ).pack(side="left", padx=6)

        AnimatedButton(
            buttons,
            self.theme,
            text="Статистика",
            command=self.show_stats,
        ).pack(side="left", padx=6)

        AnimatedButton(
            buttons,
            self.theme,
            text="Правила",
            command=self.show_rules,
        ).pack(side="left", padx=6)

        self.menu_status = tk.Label(
            frame,
            text="Выберите имя и комнату, затем нажмите «Создать / войти в комнату».",
            font=("Segoe UI", 10),
            fg=self.theme.get("muted"),
            bg=self.theme.get("bg"),
        )
        self.menu_status.pack(pady=12)

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def join_room(self):
        name = self.name_entry.get().strip() or "Игрок"
        room = self.room_entry.get().strip()

        if not room:
            messagebox.showerror(APP_NAME, "Введите имя комнаты.")
            return

        self.profile["name"] = name
        self.profile["last_room"] = room
        self.profile_manager.save()

        self.player_name = name
        self.room = room

        state = load_state(room)

        if state is None:
            state = create_state(room)

        state.setdefault("players", [])
        state.setdefault("names", {})
        state.setdefault("ready", [])
        state.setdefault("boards", {})
        state.setdefault("shots", {})
        state.setdefault("fleet", {})
        state.setdefault("chat", [])
        state.setdefault("history", [])
        state.setdefault("rematch_votes", [])

        if len(state["players"]) >= 2:
            self.player = state["players"][0]
            self.spectator = True
        else:
            self.spectator = False

            if "player1" not in state["players"]:
                self.player = "player1"
            else:
                self.player = "player2"

            state["players"].append(self.player)
            state["names"][self.player] = name
            state["boards"][self.player] = empty_board()
            state["shots"][self.player] = empty_board()
            state["fleet"][self.player] = {
                "ships": len(SHIP_SIZES),
                "cells": TOTAL_SHIP_CELLS,
            }

        self.opponent = "player2" if self.player == "player1" else "player1"

        state["updated"] = now()
        save_state(room, state)

        self.state = state
        self.last_updated = state.get("updated", 0)

        self.build_game()

    def build_game(self):
        self.clear_window()

        self.canvas = tk.Canvas(
            self.root,
            width=BOARD_SIZE * CELL * 2 + 250,
            height=BOARD_SIZE * CELL + 150,
            bg=self.theme.get("bg"),
            highlightthickness=0,
        )
        self.canvas.pack(padx=18, pady=(18, 8))

        self.canvas.bind("<Motion>", self.on_motion)
        self.canvas.bind("<Button-1>", self.on_click)
        self.root.bind("<space>", self.rotate_ship)
        self.root.bind("<Return>", self.send_chat_event)

        self.my_field = Field(self, self.canvas, 55, 55, is_enemy=False)
        self.enemy_field = Field(
            self,
            self.canvas,
            BOARD_SIZE * CELL + 145,
            55,
            is_enemy=True,
        )

        self.status_var = tk.StringVar()
        self.info_var = tk.StringVar()
        self.fleet_var = tk.StringVar()
        self.timer_var = tk.StringVar()

        top_panel = tk.Frame(self.root, bg=self.theme.get("panel"))
        top_panel.pack(fill="x", padx=18, pady=(0, 8))

        tk.Label(
            top_panel,
            textvariable=self.status_var,
            font=("Segoe UI", 13, "bold"),
            fg=self.theme.get("text"),
            bg=self.theme.get("panel"),
        ).pack(side="left", padx=10, pady=8)

        tk.Label(
            top_panel,
            textvariable=self.fleet_var,
            font=("Segoe UI", 11),
            fg=self.theme.get("accent"),
            bg=self.theme.get("panel"),
        ).pack(side="left", padx=18)

        tk.Label(
            top_panel,
            textvariable=self.timer_var,
            font=("Segoe UI", 11, "bold"),
            fg=self.theme.get("danger"),
            bg=self.theme.get("panel"),
        ).pack(side="right", padx=10)

        control_panel = tk.Frame(self.root, bg=self.theme.get("bg"))
        control_panel.pack(fill="x", padx=18, pady=(0, 8))

        self.ready_button = AnimatedButton(
            control_panel,
            self.theme,
            text="Готов",
            command=self.mark_ready,
            state="disabled",
        )
        self.ready_button.pack(side="left", padx=4)

        AnimatedButton(
            control_panel,
            self.theme,
            text="Случайно",
            command=self.random_placement,
        ).pack(side="left", padx=4)

        AnimatedButton(
            control_panel,
            self.theme,
            text="Очистить",
            command=self.clear_board,
        ).pack(side="left", padx=4)

        AnimatedButton(
            control_panel,
            self.theme,
            text="Повернуть",
            command=self.rotate_ship,
        ).pack(side="left", padx=4)

        AnimatedButton(
            control_panel,
            self.theme,
            text="Настройки",
            command=self.open_settings,
        ).pack(side="right", padx=4)

        AnimatedButton(
            control_panel,
            self.theme,
            text="В меню",
            command=self.back_to_menu,
        ).pack(side="right", padx=4)

        bottom_panel = tk.Frame(self.root, bg=self.theme.get("bg"))
        bottom_panel.pack(fill="x", padx=18, pady=(0, 18))

        chat_frame = tk.LabelFrame(
            bottom_panel,
            text="Чат",
            bg=self.theme.get("panel"),
            fg=self.theme.get("text"),
            font=("Segoe UI", 10, "bold"),
        )
        chat_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))

        self.chat_box = scrolledtext.ScrolledText(
            chat_frame,
            width=58,
            height=9,
            bg="#081226",
            fg=self.theme.get("text"),
            font=("Consolas", 10),
            state="disabled",
            wrap="word",
            relief="flat",
        )
        self.chat_box.pack(fill="both", expand=True, padx=8, pady=8)

        chat_input = tk.Frame(chat_frame, bg=self.theme.get("panel"))
        chat_input.pack(fill="x", padx=8, pady=(0, 8))

        self.chat_entry = tk.Entry(
            chat_input,
            font=("Segoe UI", 11),
            bg="#081226",
            fg=self.theme.get("text"),
            insertbackground=self.theme.get("text"),
            relief="flat",
        )
        self.chat_entry.pack(side="left", fill="x", expand=True, padx=(0, 8), ipady=5)
        self.chat_entry.bind("<Return>", self.send_chat_event)

        AnimatedButton(
            chat_input,
            self.theme,
            text="Отправить",
            command=self.send_chat,
        ).pack(side="right")

        history_frame = tk.LabelFrame(
            bottom_panel,
            text="История боя",
            bg=self.theme.get("panel"),
            fg=self.theme.get("text"),
            font=("Segoe UI", 10, "bold"),
        )
        history_frame.pack(side="right", fill="both", expand=True)

        self.history_box = scrolledtext.ScrolledText(
            history_frame,
            width=48,
            height=9,
            bg="#081226",
            fg=self.theme.get("text"),
            font=("Consolas", 10),
            state="disabled",
            wrap="word",
            relief="flat",
        )
        self.history_box.pack(fill="both", expand=True, padx=8, pady=8)

        self.update_status()
        self.draw()
        self.render_chat()
        self.render_history()

        self.root.after(self.settings.get("poll_ms", POLL_MS), self.poll)

    def back_to_menu(self):
        self.root.unbind("<space>")
        self.root.unbind("<Return>")
        self.build_menu()

    def board(self, player):
        return self.state.setdefault("boards", {}).setdefault(player, empty_board())

    def shots(self, player):
        return self.state.setdefault("shots", {}).setdefault(player, empty_board())

    def fleet(self, player):
        return self.state.setdefault("fleet", {}).setdefault(
            player,
            {"ships": len(SHIP_SIZES), "cells": TOTAL_SHIP_CELLS}
        )

    def update_status(self):
        if self.spectator:
            self.status_var.set("Вы наблюдатель.")
            self.fleet_var.set("")
            self.info_var.set(self.message)
            return

        if self.state["phase"] == "placing":
            if self.ship_index >= len(SHIP_SIZES):
                text = "Все корабли расставлены. Нажмите «Готов»."
            else:
                size = SHIP_SIZES[self.ship_index]
                orientation = "горизонтально" if self.horizontal else "вертикально"
                text = f"Поставьте корабль на {size} клеток ({orientation})"

            if self.player in self.state["ready"]:
                text += " | Ожидаем соперника…"

            self.status_var.set(text)
            self.ready_button.config(
                state="normal" if self.ship_index >= len(SHIP_SIZES) else "disabled"
            )

            placed = sum(row.count("S") for row in self.board(self.player))
            self.fleet_var.set(
                f"Кораблей: {self.ship_index}/{len(SHIP_SIZES)} | "
                f"Клеток: {placed}/{TOTAL_SHIP_CELLS}"
            )

        elif self.state["phase"] == "battle":
            if self.state["winner"]:
                if self.state["winner"] == self.player:
                    text = "Вы победили!"
                else:
                    text = "Победил соперник."
            elif self.state["turn"] == self.player:
                text = "Ваш ход"
            else:
                text = "Ход соперника…"

            self.status_var.set(text)

            my_ships = self.fleet(self.player).get("ships", len(SHIP_SIZES))
            enemy_ships = self.fleet(self.opponent).get("ships", len(SHIP_SIZES))

            self.fleet_var.set(
                f"Ваши корабли: {my_ships} | Корабли соперника: {enemy_ships}"
            )
            self.ready_button.config(state="disabled")

        self.info_var.set(self.message)

    def draw(self):
        self.canvas.delete("all")

        self.draw_title()
        self.my_field.draw_labels()
        self.enemy_field.draw_labels()

        self.draw_my_field()
        self.draw_enemy_field()

        if self.preview:
            self.draw_preview()

        if self.animation_cells:
            self.draw_animation()

    def draw_title(self):
        self.canvas.create_text(
            55,
            25,
            text="ВАШ ФЛОТ",
            fill=self.theme.get("text"),
            font=("Segoe UI", 13, "bold"),
            anchor="w",
        )

        self.canvas.create_text(
            BOARD_SIZE * CELL + 145,
            25,
            text="ПОЛЕ СОПЕРНИКА",
            fill=self.theme.get("text"),
            font=("Segoe UI", 13, "bold"),
            anchor="w",
        )

    def draw_my_field(self):
        my_board = self.board(self.player)
        my_shots = self.shots(self.player)

        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                fill = self.theme.get("sea")
                outline = self.theme.get("border")

                self.my_field.draw_cell(row, col, fill, outline)

                if my_board[row][col] == "S":
                    x1, y1, x2, y2 = self.my_field.cell_coords(row, col)

                    self.canvas.create_rectangle(
                        x1 + 3, y1 + 3, x2 - 3, y2 - 3,
                        fill=self.theme.get("ship"),
                        outline="#1f2937",
                        width=2,
                    )

                if my_shots[row][col] == "miss":
                    self.my_field.draw_miss(row, col)

                elif my_shots[row][col] == "hit":
                    self.my_field.draw_hit(row, col)

    def draw_enemy_field(self):
        if self.opponent not in self.state.get("shots", {}):
            return

        enemy_shots = self.shots(self.opponent)

        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                self.enemy_field.draw_cell(
                    row, col,
                    self.theme.get("sea"),
                    self.theme.get("border"),
                )

                if enemy_shots[row][col] == "miss":
                    self.enemy_field.draw_miss(row, col)

                elif enemy_shots[row][col] == "hit":
                    self.enemy_field.draw_hit(row, col)

    def draw_preview(self):
        for row, col in self.preview:
            self.my_field.draw_cell(
                row, col,
                self.theme.get("preview"),
                self.theme.get("border"),
                width=2,
            )

    def draw_animation(self):
        progress = self.animation_step / 12

        if progress < 0.5:
            color = self.theme.get("danger")
        else:
            color = self.theme.get("accent")

        for row, col in self.animation_cells:
            self.enemy_field.draw_cell(row, col, color, "#660708", width=2)

        self.animation_step += 1

        if self.animation_step < 12:
            self.root.after(40, self.draw)

        else:
            self.animation_cells = []
            self.animation_step = 0
            self.draw()

    def on_motion(self, event):
        if self.spectator or self.state["phase"] != "placing":
            return

        if self.ship_index >= len(SHIP_SIZES):
            self.preview = []
            self.draw()
            return

        cell = self.my_field.cell_at(event)
        self.preview = []

        if cell:
            row, col = cell
            size = SHIP_SIZES[self.ship_index]

            ok, cells = can_place(
                self.board(self.player),
                row,
                col,
                size,
                self.horizontal,
            )

            if ok:
                self.preview = cells

        self.draw()

    def on_click(self, event):
        current = load_state(self.room)

        if current is None:
            self.message = "Файл комнаты не найден."
            self.update_status()
            return

        self.state = current

        if self.spectator:
            self.message = "Наблюдатель не может делать ходы."
            self.update_status()
            return

        if self.state["phase"] == "placing":
            self.place_ship_click(event)

        elif self.state["phase"] == "battle":
            self.shoot_click(event)

        self.draw()
        self.update_status()

    def place_ship_click(self, event):
        if self.ship_index >= len(SHIP_SIZES):
            self.message = "Все корабли уже расставлены."
            return

        cell = self.my_field.cell_at(event)

        if not cell:
            return

        row, col = cell
        size = SHIP_SIZES[self.ship_index]
        board = self.board(self.player)

        ok, cells = can_place(board, row, col, size, self.horizontal)

        if not ok:
            self.message = "Здесь нельзя поставить корабль."
            return

        place_ship(board, cells)
        self.ship_index += 1
        self.preview = []
        self.message = "Корабль установлен."

        if self.ship_index >= len(SHIP_SIZES):
            self.message = "Все корабли расставлены. Нажмите «Готов»."

        self.sound.play("place")

        self.state["updated"] = now()
        save_state(self.room, self.state)

    def rotate_ship(self, event=None):
        if self.state["phase"] == "placing":
            self.horizontal = not self.horizontal

            self.message = (
                "Ориентация: горизонтальная."
                if self.horizontal
                else "Ориентация: вертикальная."
            )

            self.update_status()
            self.draw()

    def random_placement(self):
        if self.spectator or self.state["phase"] != "placing":
            return

        self.state["boards"][self.player] = random_board()
        self.ship_index = len(SHIP_SIZES)
        self.preview = []

        self.message = "Корабли расставлены случайно."

        self.sound.play("place")

        self.state["updated"] = now()
        save_state(self.room, self.state)

        self.update_status()
        self.draw()

    def clear_board(self):
        if self.spectator or self.state["phase"] != "placing":
            return

        self.state["boards"][self.player] = empty_board()
        self.ship_index = 0
        self.preview = []

        self.message = "Поле очищено."

        self.state["updated"] = now()
        save_state(self.room, self.state)

        self.update_status()
        self.draw()

    def mark_ready(self):
        current = load_state(self.room)

        if current is None:
            self.message = "Файл комнаты не найден."
            self.update_status()
            return

        self.state = current

        if self.player in self.state["ready"]:
            self.message = "Вы уже готовы."
            self.update_status()
            return

        board = self.board(self.player)

        if sum(row.count("S") for row in board) != TOTAL_SHIP_CELLS:
            self.message = "Сначала расставьте все корабли."
            self.update_status()
            return

        self.state["ready"].append(self.player)
        self.message = "Вы готовы. Ожидаем соперника…"

        if len(self.state["ready"]) == 2:
            self.state["phase"] = "battle"
            self.state["turn"] = random.choice(["player1", "player2"])
            self.state["turn_started"] = now()

            self.message = "Бой начинается!"

            self.add_history(
                "Бой начался. Первый ход: "
                + self.state["names"].get(self.state["turn"], self.state["turn"])
            )

        self.state["updated"] = now()
        save_state(self.room, self.state)

        self.update_status()
        self.draw()

    def shoot_click(self, event):
        if self.state["winner"]:
            self.message = "Игра уже окончена."
            self.update_status()
            return

        if self.state["turn"] != self.player:
            self.message = "Сейчас ход соперника."
            self.update_status()
            return

        cell = self.enemy_field.cell_at(event)

        if not cell:
            return

        row, col = cell
        enemy_board = self.board(self.opponent)
        my_shots = self.shots(self.player)

        if not GameLogic.is_valid_shot(my_shots, row, col):
            self.message = "Вы уже стреляли в эту клетку."
            self.update_status()
            return

        self.stats["shots"] += 1

        result = GameLogic.apply_shot(enemy_board, my_shots, row, col)

        if result == "hit":
            self.stats["hits"] += 1

            ship_cells = find_ship_cells(enemy_board, row, col)

            if ship_sunk(enemy_board, my_shots, ship_cells):
                self.message = "Попадание! Корабль потоплен."
                self.animation_cells = ship_cells
                self.animation_step = 0

                fleet = self.fleet(self.opponent)
                fleet["ships"] = max(0, fleet.get("ships", len(SHIP_SIZES)) - 1)

                self.stats["sunk"] += 1

                self.add_history(
                    f"{self.player_name} потопил корабль соперника "
                    f"({len(ship_cells)} палуб)."
                )

                self.sound.play("sunk")

            else:
                self.message = "Попадание! Стреляйте ещё раз."

                self.add_history(
                    f"{self.player_name}: попадание в {format_cell(row, col)}."
                )

                self.sound.play("hit")

        else:
            self.message = "Мимо. Ход переходит сопернику."

            self.add_history(
                f"{self.player_name}: промах по {format_cell(row, col)}."
            )

            self.sound.play("miss")

            self.state["turn"] = self.opponent
            self.state["turn_started"] = now()

        if GameLogic.check_victory(enemy_board, my_shots):
            self.state["winner"] = self.player
            self.finish_game()

        self.update_accuracy()
        self.stats_manager.save()

        self.state["updated"] = now()
        save_state(self.room, self.state)

    def update_accuracy(self):
        if self.stats["shots"] > 0:
            self.stats["accuracy"] = round(
                100 * self.stats["hits"] / self.stats["shots"],
                1,
            )
        else:
            self.stats["accuracy"] = 0.0

    def finish_game(self):
        won = self.state["winner"] == self.player

        unlocked = self.stats_manager.add_result(won)

        if won:
            self.message = "Победа! Все корабли соперника потоплены."
            self.sound.play("win")
        else:
            self.message = "Поражение. Соперник потопил все ваши корабли."
            self.sound.play("lose")

        self.add_history(
            f"Игра окончена. Победитель: "
            f"{self.state['names'].get(self.state['winner'], self.state['winner'])}."
        )

        for achievement in unlocked:
            self.add_history(f"Достижение получено: {achievement.title}.")

    def add_history(self, text):
        self.history.add(text)
        self.state["updated"] = now()
        save_state(self.room, self.state)
        self.render_history()

    def render_history(self):
        self.history.render()

    def send_chat_event(self, event=None):
        self.send_chat()

    def send_chat(self):
        text = self.chat_entry.get().strip()

        if not text:
            return

        current = load_state(self.room)

        if current is None:
            self.message = "Файл комнаты не найден."
            self.update_status()
            return

        self.state = current

        self.chat.add_message(self.player_name, text)
        self.state["updated"] = now()
        save_state(self.room, self.state)

        self.chat_entry.delete(0, "end")
        self.render_chat()

        self.sound.play("message")

    def render_chat(self):
        self.chat.render()

    def show_rules(self):
        rules = """
ПРАВИЛА МОРСКОГО БОЯ

1. Каждый игрок расставляет 10 кораблей:
   - 1 четырёхпалубный
   - 2 трёхпалубных
   - 3 двухпалубных
   - 4 однопалубных

2. Корабли не могут соприкасаться даже углами.

3. Игроки по очереди стреляют по полю соперника.

4. При попадании игрок стреляет снова.

5. При промахе ход переходит сопернику.

6. Победа присуждается тому, кто первым потопит все корабли противника.

Управление:
- Мышь: выбор клетки.
- Пробел: поворот корабля.
- Enter: отправить сообщение в чат.
"""

        messagebox.showinfo(APP_NAME, rules)

    def show_stats(self):
        stats = self.stats

        if stats["shots"] > 0:
            accuracy = round(100 * stats["hits"] / stats["shots"], 1)
        else:
            accuracy = 0.0

        text = f"""
ЛОКАЛЬНАЯ СТАТИСТИКА

Игрок: {self.profile.get('name', 'Игрок')}
Партий: {stats.get('games', 0)}
Побед: {stats.get('wins', 0)}
Поражений: {stats.get('losses', 0)}
Выстрелов: {stats.get('shots', 0)}
Попаданий: {stats.get('hits', 0)}
Потоплено кораблей: {stats.get('sunk', 0)}
Точность: {accuracy}%
Лучшая точность: {stats.get('best_accuracy', 0)}%

Достижений получено: {len(stats.get('achievements', []))} из {len(ACHIEVEMENTS)}
"""

        messagebox.showinfo(APP_NAME, text)

    def open_settings(self):
        settings_window = tk.Toplevel(self.root)
        settings_window.title("Настройки")
        settings_window.configure(bg=self.theme.get("bg"))
        settings_window.resizable(False, False)

        frame = tk.Frame(settings_window, bg=self.theme.get("panel"))
        frame.pack(fill="both", expand=True, padx=18, pady=18)

        tk.Label(
            frame,
            text="Тема оформления",
            font=("Segoe UI", 11, "bold"),
            fg=self.theme.get("text"),
            bg=self.theme.get("panel"),
        ).pack(anchor="w", padx=10, pady=(10, 4))

        theme_var = tk.StringVar(value=self.settings.get("theme", "Чёрный алмаз"))

        for theme_name in THEMES:
            tk.Radiobutton(
                frame,
                text=theme_name,
                variable=theme_var,
                value=theme_name,
                font=("Segoe UI", 10),
                fg=self.theme.get("text"),
                bg=self.theme.get("panel"),
                selectcolor=self.theme.get("panel2"),
                activebackground=self.theme.get("panel"),
            ).pack(anchor="w", padx=16)

        sound_var = tk.BooleanVar(value=self.settings.get("sound", True))
        animation_var = tk.BooleanVar(value=self.settings.get("animations", True))
        timer_var = tk.BooleanVar(value=self.settings.get("timer", True))

        tk.Checkbutton(
            frame,
            text="Звуковые эффекты",
            variable=sound_var,
            font=("Segoe UI", 10),
            fg=self.theme.get("text"),
            bg=self.theme.get("panel"),
            selectcolor=self.theme.get("panel2"),
            activebackground=self.theme.get("panel"),
        ).pack(anchor="w", padx=16, pady=6)

        tk.Checkbutton(
            frame,
            text="Анимации",
            variable=animation_var,
            font=("Segoe UI", 10),
            fg=self.theme.get("text"),
            bg=self.theme.get("panel"),
            selectcolor=self.theme.get("panel2"),
            activebackground=self.theme.get("panel"),
        ).pack(anchor="w", padx=16, pady=6)

        tk.Checkbutton(
            frame,
            text="Таймер хода",
            variable=timer_var,
            font=("Segoe UI", 10),
            fg=self.theme.get("text"),
            bg=self.theme.get("panel"),
            selectcolor=self.theme.get("panel2"),
            activebackground=self.theme.get("panel"),
        ).pack(anchor="w", padx=16, pady=6)

        def save_settings():
            self.settings["theme"] = theme_var.get()
            self.settings["sound"] = sound_var.get()
            self.settings["animations"] = animation_var.get()
            self.settings["timer"] = timer_var.get()

            self.settings_manager.save()
            self.theme = Theme(self.settings["theme"])
            self.sound = SoundManager(self.settings)

            settings_window.destroy()

            if self.state:
                self.build_game()
            else:
                self.build_menu()

        AnimatedButton(
            frame,
            self.theme,
            text="Сохранить",
            command=save_settings,
        ).pack(pady=14)

    def poll(self):
        current = load_state(self.room)

        if current and current.get("updated", 0) != self.last_updated:
            self.state = current
            self.last_updated = current.get("updated", 0)

            if self.state["phase"] == "battle":
                self.message = "Бой начался!"

            if self.state["winner"] and self.state["winner"] != self.last_winner:
                self.last_winner = self.state["winner"]
                self.finish_game()

            self.update_status()
            self.draw()
            self.render_chat()
            self.render_history()

        self.root.after(self.settings.get("poll_ms", POLL_MS), self.poll)


def main():
    root = tk.Tk()
    app = BattleshipApp(root)
    app.chat = ChatManager(app)
    app.history = HistoryManager(app)
    root.mainloop()


if __name__ == "__main__":
    main()
