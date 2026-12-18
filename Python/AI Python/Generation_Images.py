import threading
import tkinter as tk
from tkinter import filedialog
from deep_translator import GoogleTranslator
from diffusers import StableDiffusionPipeline
from PIL import ImageTk
import torch

# Легкая базовая модель (быстро качается и работает даже на процессоре)
MODEL_ID = "segmind/tiny-sd"
pipe = None
current_image = None


def load_model():
  global pipe
  device = "cuda" if torch.cuda.is_available() else "cpu"
  dtype = torch.float16 if device == "cuda" else torch.float32

  pipe = StableDiffusionPipeline.from_pretrained(MODEL_ID, torch_dtype=dtype)
  pipe = pipe.to(device)
  pipe.safety_checker = None  # Отключаем фильтр черных квадратов

  root.after(
      0, lambda: status_label.config(text=f"Готово! ({device})", fg="green")
  )
  root.after(0, lambda: gen_btn.config(state="normal"))


def generate():
  ru_text = entry.get().strip()
  if not ru_text:
    return
  gen_btn.config(state="disabled")
  status_label.config(text="Перевожу и рисую...", fg="orange")
  threading.Thread(target=run_gen, args=(ru_text,), daemon=True).start()


def run_gen(ru_text):
  global current_image
  try:
    # Пытаемся перевести; если Google заблокировал IP — берем текст как есть
    try:
      en_text = GoogleTranslator(source="auto", target="en").translate(ru_text)
    except Exception:
      en_text = ru_text

    prompt = f"{en_text}, high quality, detailed"
    root.after(
        0, lambda: status_label.config(text=f"Рисую: {en_text}...", fg="orange")
    )

    # Берем первый элемент [0] из списка картинок
    result = pipe(prompt, num_inference_steps=25)
    image = result.images[0]
    current_image = image

    display_img = image.resize((400, 400))
    tk_img = ImageTk.PhotoImage(display_img)
    root.after(0, lambda: update_ui(tk_img, en_text))
  except Exception as e:
    root.after(0, lambda: status_label.config(text=f"Ошибка: {e}", fg="red"))
    root.after(0, lambda: gen_btn.config(state="normal"))


def update_ui(tk_img, en_text):
  img_label.config(image=tk_img)
  img_label.image = tk_img
  status_label.config(text=f"Готово: {en_text}", fg="green")
  gen_btn.config(state="normal")
  save_btn.config(state="normal")


def save_img():
  if current_image:
    path = filedialog.asksaveasfilename(
        defaultextension=".png", filetypes=[("PNG", "*.png")]
    )
    if path:
      current_image.save(path)


# Интерфейс окна
root = tk.Tk()
root.title("Генератор картинок")
root.geometry("450x560")

entry = tk.Entry(root, width=45, font=("Arial", 11))
entry.pack(pady=10)
entry.insert(0, "Рыжий кот в космосе")

gen_btn = tk.Button(
    root, text="Сгенерировать", command=generate, state="disabled"
)
gen_btn.pack(pady=5)

status_label = tk.Label(root, text="Загрузка модели (первый раз ~1 ГБ)...")
status_label.pack(pady=5)

img_label = tk.Label(root)
img_label.pack(pady=10)

save_btn = tk.Button(
    root, text="Сохранить картинку", command=save_img, state="disabled"
)
save_btn.pack(pady=5)

# Запуск загрузки модели в фоне
threading.Thread(target=load_model, daemon=True).start()
root.mainloop()
