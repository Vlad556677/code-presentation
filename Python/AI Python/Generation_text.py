import threading
import tkinter as tk
from tkinter import scrolledtext
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, TextIteratorStreamer

MODEL_NAME = "Qwen/Qwen2.5-1.5B-Instruct"
tokenizer = None
model = None
chat_history = []


def load_model():
    global tokenizer, model
    try:
        device_info = "GPU (CUDA)" if torch.cuda.is_available() else "CPU (может быть медленно)"
        root.after(0, lambda: status_label.config(text=f"Загрузка модели на {device_info}...", fg="#E65100"))
        
        tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
        model = AutoModelForCausalLM.from_pretrained(
            MODEL_NAME, torch_dtype="auto", device_map="auto"
        )
        root.after(0, lambda: on_model_ready(device_info))
    except Exception as e:
        root.after(0, lambda: status_label.config(text=f"Ошибка загрузки: {e}", fg="red"))


def on_model_ready(device_info):
    status_label.config(text=f"Готов! Режим: {device_info}", fg="green")
    send_btn.config(state="normal")
    append_message("ИИ", "Привет! Я на связи. О чем пообщаемся?", "ai")


def append_message(sender, text, tag):
    chat_box.config(state="normal")
    chat_box.insert(tk.END, f"{sender}: ", f"{tag}_name")
    chat_box.insert(tk.END, f"{text}\n\n", tag)
    chat_box.config(state="disabled")
    chat_box.see(tk.END)


def append_token(token_text):
    chat_box.config(state="normal")
    chat_box.insert(tk.END, token_text, "ai")
    chat_box.config(state="disabled")
    chat_box.see(tk.END)


def generate_reply(user_text, system_prompt):
    global chat_history
    try:
        messages = [{"role": "system", "content": system_prompt}] + chat_history
        messages.append({"role": "user", "content": user_text})

        prompt_text = tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
        model_inputs = tokenizer([prompt_text], return_tensors="pt").to(model.device)

        # Настройка стримера для вывода текста по словам
        streamer = TextIteratorStreamer(tokenizer, skip_prompt=True, skip_special_tokens=True)
        
        generation_kwargs = dict(
            **model_inputs,
            streamer=streamer,
            max_new_tokens=512,
            temperature=0.7,
            do_sample=True,
            repetition_penalty=1.1  # Защита от зацикливания фраз
        )

        # Подготавливаем заголовок ответа ИИ в чате
        root.after(0, lambda: prepare_ai_stream())

        # Запускаем генерацию в отдельном потоке, чтобы читать стример в реальном времени
        with torch.no_grad():
            thread = threading.Thread(target=model.generate, kwargs=generation_kwargs)
            thread.start()

            full_response = ""
            for new_text in streamer:
                full_response += new_text
                root.after(0, append_token, new_text)

            thread.join()

        # Завершаем абзац после окончания генерации
        root.after(0, lambda: append_token("\n\n"))

        # Сохраняем строку (full_response), а не список!
        chat_history.append({"role": "user", "content": user_text})
        chat_history.append({"role": "assistant", "content": full_response})
        chat_history = chat_history[-10:]  # Увеличили память до 10 сообщений

        root.after(0, finish_reply)
    except Exception as e:
        root.after(0, lambda: append_token(f"\n[Ошибка генерации: {e}]\n\n"))
        root.after(0, finish_reply)


def prepare_ai_stream():
    chat_box.config(state="normal")
    chat_box.insert(tk.END, "ИИ: ", "ai_name")
    chat_box.config(state="disabled")


def finish_reply():
    status_label.config(text="Готов к следующему сообщению", fg="green")
    send_btn.config(state="normal")


def handle_return(event):
    # Если зажат Shift — делаем обычный перенос строки
    if event.state & 0x0001:
        return None
    on_send()
    return "break"


def on_send():
    user_text = user_input.get("1.0", tk.END).strip()
    if not user_text or model is None:
        return

    system_prompt = role_entry.get().strip()
    user_input.delete("1.0", tk.END)
    append_message("Ты", user_text, "user")

    send_btn.config(state="disabled")
    status_label.config(text="Нейросеть печатает...", fg="#E65100")

    threading.Thread(
        target=generate_reply, args=(user_text, system_prompt), daemon=True
    ).start()


def clear_chat():
    global chat_history
    chat_history = []
    chat_box.config(state="normal")
    chat_box.delete("1.0", tk.END)
    chat_box.config(state="disabled")


# --- Настройка окна ---
root = tk.Tk()
root.title("Локальный ИИ Собеседник v2.0")
root.geometry("600x680")
root.configure(bg="#F5F5F5")

top_frame = tk.Frame(root, bg="#F5F5F5")
top_frame.pack(fill="x", padx=15, pady=(10, 5))

tk.Label(
    top_frame,
    text="Роль / Характер ИИ:",
    font=("Arial", 10, "bold"),
    bg="#F5F5F5",
).pack(anchor="w")

role_entry = tk.Entry(top_frame, font=("Arial", 10), bd=2, relief="groove")
role_entry.insert(
    0,
    "Ты саркастичный и веселый программист, который отвечает коротко и с юмором.",
)
role_entry.pack(fill="x", pady=3)

status_label = tk.Label(
    root,
    text="Инициализация...",
    font=("Arial", 9),
    bg="#F5F5F5",
    fg="#E65100",
)
status_label.pack()

chat_box = scrolledtext.ScrolledText(
    root, font=("Arial", 11), wrap="word", state="disabled", bg="white", bd=2
)
chat_box.pack(fill="both", expand=True, padx=15, pady=8)
chat_box.tag_config("user_name", foreground="#1565C0", font=("Arial", 11, "bold"))
chat_box.tag_config("ai_name", foreground="#2E7D32", font=("Arial", 11, "bold"))

bottom_frame = tk.Frame(root, bg="#F5F5F5")
bottom_frame.pack(fill="x", padx=15, pady=(0, 12))

user_input = tk.Text(
    bottom_frame, height=3, font=("Arial", 11), bd=2, relief="groove", wrap="word"
)
user_input.pack(side="left", fill="x", expand=True, padx=(0, 8))
user_input.bind("<Return>", handle_return)

btn_frame = tk.Frame(bottom_frame, bg="#F5F5F5")
btn_frame.pack(side="right")

send_btn = tk.Button(
    btn_frame,
    text="Отправить",
    font=("Arial", 10, "bold"),
    bg="#2196F3",
    fg="white",
    relief="flat",
    padx=12,
    pady=6,
    state="disabled",
    command=on_send,
)
send_btn.pack(fill="x", pady=(0, 4))

clear_btn = tk.Button(
    btn_frame,
    text="Очистить",
    font=("Arial", 9),
    bg="#E0E0E0",
    relief="flat",
    padx=12,
    pady=3,
    command=clear_chat,
)
clear_btn.pack(fill="x")

threading.Thread(target=load_model, daemon=True).start()
root.mainloop()
