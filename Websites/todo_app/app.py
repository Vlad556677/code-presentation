from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

# Временное хранилище задач в памяти сервера
tasks = [
    {"id": 1, "title": "Изучить основы Flask", "done": True},
    {"id": 2, "title": "Написать фронтенд на JS", "done": False},
]


# Главная страница (отдает HTML-шаблон)
@app.route("/")
def index():
    return render_template("index.html")


# API: Получить список всех задач
@app.route("/api/tasks", methods=["GET"])
def get_tasks():
    return jsonify(tasks)


# API: Добавить новую задачу
@app.route("/api/tasks", methods=["POST"])
def add_task():
    data = request.get_json()
    if not data or not data.get("title"):
        return jsonify({"error": "Название задачи обязательно"}), 400

    new_task = {
        "id": len(tasks) + 1,
        "title": data["title"],
        "done": False,
    }
    tasks.append(new_task)
    return jsonify(new_task), 201


if __name__ == "__main__":
    app.run(debug=True)
