import threading
import tkinter as tk
from tkinter import filedialog, ttk
from deep_translator import MyMemoryTranslator
from diffusers import AutoPipelineForText2Image
from PIL import ImageTk
import torch

MODEL_ID = "stabilityai/sd-turbo"
pipe = None
current_image = None

# Пресеты стилей (добавляются к вашему промпту)
STYLES = {
    "Автофото / Реклама": (
        "automotive photography, glossy reflections, dramatic lighting, sharp"
        " focus, 8k"
    ),
    "Кинематографичное фото": (
        "cinematic photo, realistic, highly detailed, sharp focus, 8k"
    ),
    "Киберпанк / Неон": (
        "cyberpunk style, neon lights, night city, wet asphalt reflections,"
        " cinematic, 8k"
    ),
    "3D-рендер (Unreal Engine)": (
        "3d render, Unreal Engine 5, studio lighting, octane render, masterpiece"
    ),
    "Аниме": (
        "anime style, Makoto Shinkai style, vibrant colors, detailed background"
    ),
    "Без стиля (чистый запрос)": "highly detailed, sharp focus",
}


def load_model():
  global pipe
  device = "cuda" if torch.cuda.is_available() else "cpu"
  dtype = torch.float16 if device == "cuda" else torch.float32

  pipe = AutoPipelineForText2Image.from_pretrained(MODEL_ID, torch_dtype=dtype)
  pipe = pipe.to(device)

  mode = "GPU (Быстро)" if device == "cuda" else "CPU (Процессор)"
  root.after(
      0,
      lambda: status_label.config(text=f"● Модель готова ({mode})", fg="#4CAF50"),
  )
  root.after(0, lambda: gen_btn.config(state="normal"))


def generate():
  ru_text = prompt_box.get("1.0", "end-1c").strip()
  if not ru_text:
    return
  gen_btn.config(state="disabled")
  status_label.config(text="⏳ Перевожу и рисую...", fg="#FF9800")
  selected_style = style_var.get()
  threading.Thread(
      target=run_gen, args=(ru_text, selected_style), daemon=True
  ).start()


def run_gen(ru_text, selected_style):
  global current_image
  try:
    try:
      en_text = MyMemoryTranslator(source="ru-RU", target="en-GB").translate(
          ru_text
      )
    except Exception:
      en_text = ru_text

    style_suffix = STYLES.get(selected_style, "")
    full_prompt = f"{en_text}, {style_suffix}"

    root.after(
        0,
        lambda: status_label.config(
            text=f"🎨 Рисую: {en_text[:45]}...", fg="#FF9800"
        ),
    )

    result = pipe(
        prompt=full_prompt,
        num_inference_steps=3,
        guidance_scale=0.0,
        height=512,
        width=512,
    )
    image = result.images
    current_image = image

    display_img = image.resize((420, 420))
    tk_img = ImageTk.PhotoImage(display_img)
    root.after(0, lambda: update_ui(tk_img, en_text))
  except Exception as e:
    root.after(0, lambda: status_label.config(text=f"❌ Ошибка: {e}", fg="#F44336"))
    root.after(0, lambda: gen_btn.config(state="normal"))


def update_ui(tk_img, en_text):
  img_label.config(image=tk_img, text="")
  img_label.image = tk_img
  status_label.config(text=f"✔ Готово: {en_text[:50]}", fg="#4CAF50")
  gen_btn.config(state="normal")
  save_btn.config(state="normal")


def save_img():
  if current_image:
    path = filedialog.asksaveasfilename(
        defaultextension=".png", filetypes=[("PNG изображение", "*.png")]
    )
    if path:
      current_image.save(path)


# --- Функции буфера обмена (Вырезать, Копировать, Вставить, Выделить всё) ---
def do_cut():
  prompt_box.event_generate("<<Cut>>")


def do_copy():
  prompt_box.event_generate("<<Copy>>")


def do_paste():
  prompt_box.event_generate("<<Paste>>")


def do_select_all():
  prompt_box.tag_add("sel", "1.0", "end")
  return "break"


def show_context_menu(event):
  context_menu.tk_popup(event.x_root, event.y_root)


# Исправление горячих клавиш Ctrl+C/V/X/A для русской раскладки клавиатуры
def handle_hotkeys(event):
  if event.state & 0x4:  # Зажат Ctrl
    if event.keycode == 86:  # V (М)
      do_paste()
      return "break"
    elif event.keycode == 67:  # C (С)
      do_copy()
      return "break"
    elif event.keycode == 88:  # X (Ч)
      do_cut()
      return "break"
    elif event.keycode == 65:  # A (Ф)
      return do_select_all()


# --- Настройка окна и цветов ---
BG_DARK = "#1E1E2E"
BG_CARD = "#2A2A3C"
FG_TEXT = "#FFFFFF"
ACCENT = "#7C4DFF"

root = tk.Tk()
root.title("AI Image Studio • SD-Turbo")
root.geometry("500x730")
root.configure(bg=BG_DARK)
root.resizable(False, False)

# Заголовок
header = tk.Label(
    root,
    text="Генератор изображений",
    font=("Segoe UI", 15, "bold"),
    bg=BG_DARK,
    fg=FG_TEXT,
)
header.pack(pady=(12, 5))

# Рамка для ввода текста
input_frame = tk.Frame(root, bg=BG_DARK)
input_frame.pack(padx=20, fill="x")

lbl_prompt = tk.Label(
    input_frame,
    text="Введите запрос (промпт):",
    font=("Segoe UI", 10),
    bg=BG_DARK,
    fg="#B0B0C0",
)
lbl_prompt.pack(anchor="w")

prompt_box = tk.Text(
    input_frame,
    height=3,
    font=("Segoe UI", 10),
    bg=BG_CARD,
    fg=FG_TEXT,
    insertbackground="white",
    relief="flat",
    padx=10,
    pady=8,
    wrap="word",
)
prompt_box.pack(fill="x", pady=(4, 6))
prompt_box.insert(
    "1.0",
    "Черный матовый спорткар Lamborghini на мокрой горной дороге на"
    " рассвете",
)

# Привязка горячих клавиш и правой кнопки мыши
prompt_box.bind("<KeyPress>", handle_hotkeys)
prompt_box.bind("<Button-3>", show_context_menu)

# Контекстное меню (ПКМ)
context_menu = tk.Menu(
    root,
    tearoff=0,
    bg=BG_CARD,
    fg=FG_TEXT,
    activebackground=ACCENT,
    activeforeground="white",
)
context_menu.add_command(label="Вырезать       Ctrl+X", command=do_cut)
context_menu.add_command(label="Копировать   Ctrl+C", command=do_copy)
context_menu.add_command(label="Вставить       Ctrl+V", command=do_paste)
context_menu.add_separator()
context_menu.add_command(label="Выделить всё Ctrl+A", command=do_select_all)

# Панель быстрых кнопок (Вставить / Очистить) и выбор стиля
tools_frame = tk.Frame(root, bg=BG_DARK)
tools_frame.pack(padx=20, fill="x", pady=(0, 8))

btn_paste = tk.Button(
    tools_frame,
    text="📋 Вставить",
    command=do_paste,
    bg=BG_CARD,
    fg=FG_TEXT,
    relief="flat",
    font=("Segoe UI", 9),
    padx=8,
    cursor="hand2",
)
btn_paste.pack(side="left", padx=(0, 5))

btn_clear = tk.Button(
    tools_frame,
    text="🗑 Очистить",
    command=lambda: prompt_box.delete("1.0", "end"),
    bg=BG_CARD,
    fg=FG_TEXT,
    relief="flat",
    font=("Segoe UI", 9),
    padx=8,
    cursor="hand2",
)
btn_clear.pack(side="left")

# Выбор стиля
style_var = tk.StringVar(value="Автофото / Реклама")
style_menu = ttk.Combobox(
    tools_frame,
    textvariable=style_var,
    values=list(STYLES.keys()),
    state="readonly",
    width=23,
    font=("Segoe UI", 9),
)
style_menu.pack(side="right")

# Главная кнопка генерации
gen_btn = tk.Button(
    root,
    text="✨ Сгенерировать",
    command=generate,
    state="disabled",
    bg=ACCENT,
    fg="white",
    disabledforeground="#CCCCCC",
    font=("Segoe UI", 11, "bold"),
    relief="flat",
    height=1,
    cursor="hand2",
)
gen_btn.pack(padx=20, fill="x", pady=4)

# Статус
status_label = tk.Label(
    root,
    text="⏳ Загрузка модели SD-Turbo...",
    font=("Segoe UI", 9),
    bg=BG_DARK,
    fg="#FFC107",
)
status_label.pack(pady=4)

# Область картинки (420x420)
img_container = tk.Frame(root, width=420, height=420, bg=BG_CARD)
img_container.pack(pady=5)
img_container.pack_propagate(False)

img_label = tk.Label(
    img_container,
    text="Здесь появится изображение",
    bg=BG_CARD,
    fg="#707085",
    font=("Segoe UI", 10),
)
img_label.pack(expand=True, fill="both")

# Кнопка сохранения
save_btn = tk.Button(
    root,
    text="💾 Сохранить картинку",
    command=save_img,
    state="disabled",
    bg="#2E7D32",
    fg="white",
    disabledforeground="#888888",
    font=("Segoe UI", 10, "bold"),
    relief="flat",
    cursor="hand2",
)
save_btn.pack(padx=20, fill="x", pady=(6, 12))

threading.Thread(target=load_model, daemon=True).start()
root.mainloop()
