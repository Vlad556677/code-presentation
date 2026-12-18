import urllib.parse
import uvicorn
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
import os

app = FastAPI(title="Атмосферная Кофейня «Crema & Bean»")
templates = Jinja2Templates(directory="templates")

os.makedirs("static/images", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Для карточек меню используем красивые стоковые фото
COFFEE_MENU = [
    {"id": 1, "name": "Эспрессо", "category": "Кофе", "price": 140, "description": "Плотный канонический вкус с яркой кислинкой.", "image": "Z:\1 Курс\111РУ\Vishnevskiy Narkevich\Information\website\first\static"},
    {"id": 2, "name": "Капучино", "category": "Кофе", "price": 210, "description": "Классический баланс эспрессо и глянцевой молочной пены.", "image": "https://images.pexels.com/photos/1233528/pexels-photo-1233528.jpeg?auto=compress&cs=tinysrgb&w=600"},
    {"id": 3, "name": "Флэт Уайт", "category": "Кофе", "price": 240, "description": "Двойной шот ристретто для любителей насыщенного кофейного тела.", "image": "https://images.pexels.com/photos/2696064/pexels-photo-2696064.jpeg?auto=compress&cs=tinysrgb&w=600"},
    {"id": 4, "name": "Круассан с миндалем", "category": "Выпечка", "price": 190, "description": "Хрустящее слоеное тесто с нежным марципановым кремом.", "image": "https://images.pexels.com/photos/2135/food-france-morning-breakfast.jpg?auto=compress&cs=tinysrgb&w=600"},
    {"id": 5, "name": "Чизкейк Сан-Себастьян", "category": "Десерты", "price": 280, "description": "Карамельная корочка снаружи и нежнейшая текстура внутри.", "image": "https://images.pexels.com/photos/1126359/pexels-photo-1126359.jpeg?auto=compress&cs=tinysrgb&w=600"},
]

TABLES = {
    1: {"booked": False, "name": "", "phone": "", "time": "", "seats": 2, "location": "У панорамного окна", "image": "https://images.pexels.com/photos/12065825/pexels-photo-12065825.jpeg?auto=compress&cs=tinysrgb&w=400"},
    2: {"booked": False, "name": "", "phone": "", "time": "", "seats": 4, "location": "В центре зала", "image": "https://images.pexels.com/photos/941861/pexels-photo-941861.jpeg?auto=compress&cs=tinysrgb&w=400"},
    3: {"booked": False, "name": "", "phone": "", "time": "", "seats": 2, "location": "У окна, уединенное место", "image": "https://images.pexels.com/photos/10309817/pexels-photo-10309817.jpeg?auto=compress&cs=tinysrgb&w=400"},
    4: {"booked": False, "name": "", "phone": "", "time": "", "seats": 4, "location": "Центральный, рядом с баром", "image": "https://images.pexels.com/photos/1267320/pexels-photo-1267320.jpeg?auto=compress&cs=tinysrgb&w=400"},
    5: {"booked": False, "name": "", "phone": "", "time": "", "seats": 6, "location": "Большой стол для компаний", "image": "https://images.pexels.com/photos/1058277/pexels-photo-1058277.jpeg?auto=compress&cs=tinysrgb&w=400"},
    6: {"booked": False, "name": "", "phone": "", "time": "", "seats": 2, "location": "Уютный уголок", "image": "https://images.pexels.com/photos/2074130/pexels-photo-2074130.jpeg?auto=compress&cs=tinysrgb&w=400"},
    7: {"booked": False, "name": "", "phone": "", "time": "", "seats": 4, "location": "Рядом с барной стойкой", "image": "https://images.pexels.com/photos/1307698/pexels-photo-1307698.jpeg?auto=compress&cs=tinysrgb&w=400"},
    8: {"booked": False, "name": "", "phone": "", "time": "", "seats": 2, "location": "Вдоль стены", "image": "https://images.pexels.com/photos/1132558/pexels-photo-1132558.jpeg?auto=compress&cs=tinysrgb&w=400"},
    9: {"booked": False, "name": "", "phone": "", "time": "", "seats": 4, "location": "У окна, правый ряд", "image": "https://images.pexels.com/photos/67468/pexels-photo-67468.jpeg?auto=compress&cs=tinysrgb&w=400"},
    10: {"booked": False, "name": "", "phone": "", "time": "", "seats": 2, "location": "Входная зона", "image": "https://images.pexels.com/photos/1579739/pexels-photo-1579739.jpeg?auto=compress&cs=tinysrgb&w=400"},
}

def get_recommended_table():
    search_order = [3, 4] + [i for i in range(1, 11) if i not in (3, 4)]
    for preferred in search_order:
        if not TABLES[preferred]["booked"]:
            return preferred
    return None

REVIEWS = {i: [
    {"author": "Алексей", "rating": 5, "text": "Очень вкусно, рекомендую!"},
    {"author": "Мария", "rating": 4, "text": "Приятный вкус, но принесли чуть остывшим."}
] for i in range(1, 6)}

@app.get("/", response_class=HTMLResponse)
async def home(request: Request, success: str = None, error: str = None):
    free_tables_count = sum(1 for t in TABLES.values() if not t["booked"])
    rec_table = get_recommended_table()
    return templates.TemplateResponse(
        request=request, name="index.html", 
        context={"menu": COFFEE_MENU, "tables": TABLES, "free_tables": free_tables_count, "recommended": rec_table, "success": success, "error": error, "reviews": REVIEWS}
    )

@app.post("/book-specific-table")
async def book_specific_table(table_id: int = Form(...), name: str = Form(...), phone: str = Form(...), time: str = Form(...)):
    if table_id not in TABLES or TABLES[table_id]["booked"]:
        return RedirectResponse(url="/?error=Этот+столик+уже+занят+кем-то+другим!", status_code=303)

    TABLES[table_id]["booked"] = True
    TABLES[table_id]["name"] = name
    TABLES[table_id]["phone"] = phone
    TABLES[table_id]["time"] = time
    
    encoded_name = urllib.parse.quote(name)
    return RedirectResponse(url=f"/?success=Столик+№{table_id}+успешно+забронирован+на+имя+{encoded_name}!", status_code=303)

@app.post("/add-review")
async def add_review(product_id: int = Form(...), author: str = Form(...), rating: int = Form(...), text: str = Form(...)):
    if product_id in REVIEWS:
        REVIEWS[product_id].insert(0, {"author": author, "rating": rating, "text": text})
    return RedirectResponse(url="/?success=Спасибо!+Ваш+отзыв+успешно+добавлен.", status_code=303)

if __name__ == "__main__":
    uvicorn.run("main:app", reload=True)