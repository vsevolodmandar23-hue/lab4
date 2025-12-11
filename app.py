from flask import Flask, render_template, request, redirect, url_for, flash, session, make_response

app = Flask(__name__)
app.secret_key = "super_secret_key_123"  # будь-який рядок, потрібен для сесій і flash


# --- Допоміжні налаштування ---
# наші "правильні" логін/пароль (заглушка без БД)
VALID_USERNAME = "user1"
VALID_PASSWORD = "1234"


@app.route("/")
def index():
    return render_template("base.html")


# ------------------ LOGIN ------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if username == VALID_USERNAME and password == VALID_PASSWORD:
            # записуємо в сесію
            session["username"] = username
            flash("Вхід успішний!", "success")
            return redirect(url_for("profile"))
        else:
            flash("Невірний логін або пароль", "danger")
            return redirect(url_for("login"))

    return render_template("login.html")


# ------------------ LOGOUT ------------------
@app.route("/logout")
def logout():
    session.pop("username", None)
    flash("Ви вийшли із системи", "info")
    return redirect(url_for("login"))


# ------------------ PROFILE + COOKIES ------------------
@app.route("/profile", methods=["GET", "POST"])
def profile():
    # перевіряємо, чи є користувач у сесії
    username = session.get("username")
    if not username:
        flash("Спочатку увійдіть у систему", "warning")
        return redirect(url_for("login"))

    # беремо поточні кукі з request
    current_cookies = request.cookies

    response = make_response(render_template(
        "profile.html",
        username=username,
        cookies=current_cookies
    ))

    # Обробка форм (add/delete cookie)
    if request.method == "POST":
        action = request.form.get("action")

        # Додавання кукі
        if action == "add_cookie":
            key = request.form.get("cookie_key")
            value = request.form.get("cookie_value")
            max_age = request.form.get("cookie_max_age")

            if not key:
                flash("Ключ кукі не може бути порожнім", "danger")
                return redirect(url_for("profile"))

            try:
                max_age_int = int(max_age) if max_age else None
            except ValueError:
                max_age_int = None

            response = make_response(redirect(url_for("profile")))
            response.set_cookie(key, value or "", max_age=max_age_int)
            flash(f"Кукі '{key}' додано/оновлено", "success")
            return response

        # Видалення одного кукі
        if action == "delete_cookie":
            key = request.form.get("delete_cookie_key")
            response = make_response(redirect(url_for("profile")))
            response.delete_cookie(key)
            flash(f"Кукі '{key}' видалено", "info")
            return response

        # Видалення всіх кукі
        if action == "delete_all_cookies":
            response = make_response(redirect(url_for("profile")))
            for k in request.cookies.keys():
                response.delete_cookie(k)
            flash("Всі кукі видалено", "info")
            return response

    return response


# ------------------ ВИБІР КОЛЬОРОВОЇ СХЕМИ ------------------
@app.route("/set_theme/<theme>")
def set_theme(theme):
    # theme може бути "light" або "dark"
    if theme not in ["light", "dark"]:
        flash("Невідома тема", "danger")
        return redirect(url_for("profile"))

    response = make_response(redirect(url_for("profile")))
    response.set_cookie("theme", theme, max_age=60 * 60 * 24 * 365)  # зберігаємо на рік
    flash(f"Тему змінено на {theme}", "success")
    return response


if __name__ == "__main__":
    app.run(debug=True)
