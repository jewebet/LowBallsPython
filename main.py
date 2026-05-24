from flask import Flask, render_template, request, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash
from json import load, dump
from time import time

const = {
    "db": "./database/users.json"
}

app = Flask(__name__)
app.secret_key = "big_secret"

MAX_ATTEMPTS = 10

ip_attempts = {}

def check_ip(ip):

    now = time()

    if ip not in ip_attempts:

        ip_attempts[ip] = {
            "count": 0,
            "time": now
        }

    if now - ip_attempts[ip]["time"] > 3600:

        ip_attempts[ip] = {
            "count": 0,
            "time": now
        }

    if ip_attempts[ip]["count"] >= MAX_ATTEMPTS:

        return False

    ip_attempts[ip]["count"] += 1

    return True

def load_db():

    with open(const["db"], "r", encoding="utf-8") as f:
        return load(f)

def save_db(data):

    with open(const["db"], "w", encoding="utf-8") as f:
        dump(data, f, indent=4)

@app.route('/', methods=['GET'])
def main_ball():

    return render_template("index.html")

@app.route("/register", methods=["POST"])
def register_ball():

    ip = request.remote_addr

    if not check_ip(ip):

        return '''
        <h1>
        раскажи где продаешь эти автореги
        </h1>
        '''

    name = request.form.get("name")
    email = request.form.get("email")
    password = request.form.get("password")

    if not email.endswith("@gmail.com"):

        return '''
        <h1>
        мы не принимаем антраст домена
        </h1>
        '''

    data = load_db()

    if name in data["lowBalls"]:

        return "Пользователь уже существует"

    for user in data["lowBalls"].values():

        if user["email"] == email:

            return "Email уже используется"

    data["lowBalls"][name] = {

        "email": email,

        "password": generate_password_hash(password),

        "credit": 0,

        "status": "PoorBall"
    }

    save_db(data)

    return f"{name} зарегистрирован"

@app.route("/login", methods=["POST"])
def login_ball():

    ip = request.remote_addr

    if not check_ip(ip):

        return '''
        <h1>
        В следующий раз добавим капчу,
        хватит брутить се равно все нищии
        </h1>
        '''

    email = request.form.get("email")
    password = request.form.get("password")

    data = load_db()

    for username, user in data["lowBalls"].items():

        if user["email"] == email:

            if check_password_hash(user["password"], password):

                session["user"] = username

                return redirect("/profile")

            return "Неверный пароль"

    return "Пользователь не найден"

@app.route("/profile")
def profile():

    if "user" not in session:

        return redirect("/")

    username = session["user"]

    data = load_db()

    user = data["lowBalls"][username]

    return f'''
    <h1>Профиль {username}</h1>

    <p>Email: {user["email"]}</p>

    <p>Кредит: {user["credit"]}</p>

    <p>Статус: {user["status"]}</p>

    <a href="/logout">Выйти</a>
    '''

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")

app.run(debug=True, port=5000)