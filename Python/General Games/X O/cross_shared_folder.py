
import os
import json
import time
import tkinter as tk
from tkinter import messagebox, simpledialog

CELL = 130
BOARD = 3
POLL_MS = 700
GAME_FILE = "tictactoe_room_{room}.json"


def game_path(room):
    safe_room = "".join(ch for ch in room if ch.isalnum() or ch in "-_")
    return GAME_FILE.format(room=safe_room)


def load_state(room):
    path = game_path(room)
    if not os.path.exists(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)
    except Exception:
        return None


def save_state(room, state):
    path = game_path(room)
    temporary = path + ".tmp"
    with open(temporary, "w", encoding="utf-8") as file:
        json.dump(state, file, ensure_ascii=False, indent=2)
    # Атомарная замена снижает риск повреждения файла при одновременной записи.
    os.replace(temporary, path)


def create_state(room):
    return {
        "room": room,
        "board": ["", "", "", "", "", "", "", "", ""],
        "turn": "X",
        "winner": "",
        "players": [],
        "updated": time.time(),
    }


def winner_of(board):
    lines = [
        (0, 1, 2), (3, 4, 5), (6, 7, 8),
        (0, 3, 6), (1, 4, 7), (2, 5, 8),
        (0, 4, 8), (2, 4, 6),
    ]
    for a, b, c in lines:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a]
    if all(board):
        return "draw"
    return ""


class SharedTicTacToe:
    def __init__(self, root):
        self.root = root
        self.root.title("Крестики-нолики через общую папку")
        self.root.resizable(False, False)

        self.room = simpledialog.askstring(
            "Комната",
            "Введите одинаковое имя комнаты на обоих компьютерах:",
            initialvalue="room1"
        )

        if not self.room:
            messagebox.showerror("Ошибка", "Имя комнаты обязательно.")
            root.destroy()
            return

        self.state = load_state(self.room)
        if self.state is None:
            self.state = create_state(self.room)
            save_state(self.room, self.state)

        if len(self.state["players"]) < 2:
            symbol = "X" if "X" not in self.state["players"] else "O"
            self.state["players"].append(symbol)
            save_state(self.room, self.state)
        else:
            symbol = self.state["players"][0]
            messagebox.showinfo(
                "Комната заполнена",
                "В комнате уже два игрока. Вы будете наблюдать за партией."
            )

        self.my_symbol = symbol
        self.status_var = tk.StringVar()
        self.last_updated = self.state.get("updated", 0)

        self.canvas = tk.Canvas(
            root,
            width=BOARD * CELL,
            height=BOARD * CELL,
            bg="#202020",
            highlightthickness=0,
        )
        self.canvas.pack(padx=14, pady=(14, 8))
        self.canvas.bind("<Button-1>", self.on_click)

        controls = tk.Frame(root, bg="#202020")
        controls.pack(fill="x", padx=14, pady=(0, 14))

        tk.Label(
            controls,
            text=f"Вы: {self.my_symbol} | Комната: {self.room}",
            font=("Arial", 12, "bold"),
            fg="white",
            bg="#202020",
        ).pack(side="left", padx=6)

        tk.Label(
            controls,
            textvariable=self.status_var,
            font=("Arial", 12),
            fg="#ffd166",
            bg="#202020",
        ).pack(side="right", padx=6)

        self.draw()
        self.update_status()
        self.root.after(POLL_MS, self.poll)

    def update_status(self):
        if self.state["winner"]:
            if self.state["winner"] == "draw":
                text = "Ничья!"
            elif self.state["winner"] == self.my_symbol:
                text = "Вы победили!"
            else:
                text = "Победил соперник."
        elif self.state["turn"] == self.my_symbol:
            text = "Ваш ход"
        else:
            text = "Ход соперника…"

        self.status_var.set(text)

    def draw(self):
        self.canvas.delete("all")

        for i in range(1, BOARD):
            self.canvas.create_line(
                i * CELL, 0, i * CELL, BOARD * CELL,
                fill="#e0e0e0", width=5
            )
            self.canvas.create_line(
                0, i * CELL, BOARD * CELL, i * CELL,
                fill="#e0e0e0", width=5
            )

        for index, value in enumerate(self.state["board"]):
            if not value:
                continue

            row, col = divmod(index, BOARD)
            x = col * CELL + CELL // 2
            y = row * CELL + CELL // 2

            color = "#4cc9f0" if value == "X" else "#f72585"
            self.canvas.create_text(
                x, y, text=value,
                font=("Arial", 64, "bold"),
                fill=color,
            )

        if self.state["winner"] and self.state["winner"] != "draw":
            win = winner_of(self.state["board"])
            if win in ("X", "O"):
                pass

    def on_click(self, event):
        if self.state["winner"]:
            return

        if self.state["turn"] != self.my_symbol:
            messagebox.showinfo("Подождите", "Сейчас ход соперника.")
            return

        col = event.x // CELL
        row = event.y // CELL
        index = row * BOARD + col

        if not (0 <= index < BOARD * BOARD):
            return

        current = load_state(self.room)
        if current is None:
            messagebox.showerror("Ошибка", "Файл комнаты не найден.")
            return

        if current["board"][index]:
            return

        if current["turn"] != self.my_symbol:
            messagebox.showinfo("Подождите", "Соперник уже сделал ход.")
            return

        current["board"][index] = self.my_symbol
        current["winner"] = winner_of(current["board"])

        if not current["winner"]:
            current["turn"] = "O" if self.my_symbol == "X" else "X"

        current["updated"] = time.time()
        save_state(self.room, current)
        self.state = current

        self.draw()
        self.update_status()

    def poll(self):
        current = load_state(self.room)

        if current and current.get("updated", 0) != self.last_updated:
            self.state = current
            self.last_updated = current.get("updated", 0)
            self.draw()
            self.update_status()

            if current["winner"]:
                if current["winner"] == "draw":
                    messagebox.showinfo("Игра окончена", "Ничья!")
                elif current["winner"] == self.my_symbol:
                    messagebox.showinfo("Игра окончена", "Вы победили!")
                else:
                    messagebox.showinfo("Игра окончена", "Победил соперник.")

        self.root.after(POLL_MS, self.poll)


def main():
    root = tk.Tk()
    SharedTicTacToe(root)
    root.mainloop()


if __name__ == "__main__":
    main()
