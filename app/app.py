

import os
from functools import wraps

from dotenv import load_dotenv
from flask import (
    Flask,
    render_template_string,
    request,
    redirect,
    url_for,
    session,
    flash,
)
from supabase import create_client

load_dotenv()

app = Flask(__name__)

app.secret_key = os.getenv(
    "FLASK_SECRET_KEY",
    "local-development-only-change-this"
)

if os.getenv("RENDER") == "true" and not os.getenv("FLASK_SECRET_KEY"):
    raise RuntimeError("FLASK_SECRET_KEY must be configured on Render.")

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.getenv("RENDER") == "true",
)


def get_supabase(access_token=None):
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise RuntimeError("Supabase environment variables are missing.")

    client = create_client(SUPABASE_URL, SUPABASE_KEY)

    if access_token:
        client.postgrest.auth(access_token)

    return client


def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if not session.get("access_token"):
            flash("Please log in to continue.")
            return redirect(url_for("auth"))

        return function(*args, **kwargs)

    return wrapper


HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Cloud Task Manager</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body {
            font-family: Arial, sans-serif;
            background: #eef2ff;
            text-align: center;
            padding: 30px 15px;
        }
        .container {
            background: white;
            padding: 30px;
            max-width: 550px;
            margin: auto;
            border-radius: 15px;
            box-shadow: 0 5px 20px #00000012;
        }
        input {
            padding: 12px;
            margin: 6px;
            width: 85%;
            max-width: 350px;
            box-sizing: border-box;
        }
        button {
            padding: 12px 18px;
            background: #4f46e5;
            color: white;
            border: none;
            border-radius: 6px;
            cursor: pointer;
            margin: 5px;
        }
        .delete {
            background: #dc2626;
        }
        li {
            padding: 10px;
            text-align: left;
            overflow-wrap: anywhere;
        }
        .message {
            background: #eef2ff;
            padding: 10px;
            border-radius: 8px;
        }
        .section {
            margin: 25px 0;
        }
        a {
            color: #4f46e5;
        }
    </style>
</head>
<body>
<div class="container">
    <h1>☁️ Cloud Task Manager</h1>
    <p>My Cloud Deployment Project</p>

    {% with messages = get_flashed_messages() %}
        {% for message in messages %}
            <p class="message">{{ message }}</p>
        {% endfor %}
    {% endwith %}

    {% if logged_in %}
        <p>Welcome! You are logged in.</p>

        <form method="POST" action="{{ url_for('home') }}">
            <input name="task" placeholder="Enter a task" required>
            <button type="submit">Add Task</button>
        </form>

        <h3>My Tasks</h3>
        <ul>
            {% for task in tasks %}
                <li>
                    {{ task.task }}
                    <form method="POST"
                          action="{{ url_for('delete_task', task_id=task.id) }}"
                          style="display:inline">
                        <button class="delete" type="submit">Delete</button>
                    </form>
                </li>
            {% else %}
                <li>No tasks yet. Add your first task!</li>
            {% endfor %}
        </ul>

        <form method="POST" action="{{ url_for('logout') }}">
            <button type="submit">Logout</button>
        </form>

    {% else %}
        <div class="section">
            <h2>Login</h2>
            <form method="POST" action="{{ url_for('login') }}">
                <input type="email" name="email"
                       placeholder="Email address" required>
                <input type="password" name="password"
                       placeholder="Password" required>
                <button type="submit">Login</button>
            </form>
        </div>

        <hr>

        <div class="section">
            <h2>Create an Account</h2>
            <form method="POST" action="{{ url_for('signup') }}">
                <input type="email" name="email"
                       placeholder="Email address" required>
                <input type="password" name="password"
                       placeholder="Password (at least 6 characters)"
                       minlength="6" required>
                <button type="submit">Register</button>
            </form>
        </div>
    {% endif %}
</div>
</body>
</html>
"""


@app.route("/", methods=["GET", "POST"])
@login_required
def home():
    if request.method == "POST":
        return add_task()
    try:
        client = get_supabase(session["access_token"])

        response = (
            client.table("tasks")
            .select("*")
            .eq("user_id", session["user_id"])
            .order("created_at", desc=True)
            .execute()
        )

        return render_template_string(
            HTML,
            tasks=response.data,
            logged_in=True
        )

    except Exception:
        session.clear()
        flash("Your session may have expired. Please log in again.")
        return redirect(url_for("auth"))


@app.route("/auth")
def auth():
    if session.get("access_token"):
        return redirect(url_for("home"))

    return render_template_string(
        HTML,
        tasks=[],
        logged_in=False
    )


@app.route("/signup", methods=["POST"])
def signup():
    email = request.form.get("email", "").strip()
    password = request.form.get("password", "")

    try:
        client = get_supabase()

        response = client.auth.sign_up({
            "email": email,
            "password": password
        })

        if response.session:
            session["access_token"] = response.session.access_token
            session["user_id"] = response.user.id
            flash("Account created successfully!")
            return redirect(url_for("home"))

        flash("Registration successful! Check your email to confirm your account.")

    except Exception:
        flash("Registration failed. Check your details or try another email.")

    return redirect(url_for("auth"))


@app.route("/login", methods=["POST"])
def login():
    email = request.form.get("email", "").strip()
    password = request.form.get("password", "")

    try:
        client = get_supabase()

        response = client.auth.sign_in_with_password({
            "email": email,
            "password": password
        })

        session.clear()
        session["access_token"] = response.session.access_token
        session["user_id"] = response.user.id

        flash("Login successful!")
        return redirect(url_for("home"))

    except Exception:
        flash("Login failed. Check your email and password.")

    return redirect(url_for("auth"))


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You have been logged out.")
    return redirect(url_for("auth"))


@app.route("/delete/<int:task_id>", methods=["POST"])
@login_required
def delete_task(task_id):
    try:
        client = get_supabase(session["access_token"])

        (
            client.table("tasks")
            .delete()
            .eq("id", task_id)
            .eq("user_id", session["user_id"])
            .execute()
        )

        flash("Task deleted.")

    except Exception:
        flash("Could not delete the task.")

    return redirect(url_for("home"))


@app.route("/", methods=["POST"])
@login_required
def add_task():
    task = request.form.get("task", "").strip()

    if task:
        try:
            client = get_supabase(session["access_token"])

            client.table("tasks").insert({
                "task": task,
                "user_id": session["user_id"]
            }).execute()

            flash("Task added successfully!")

        except Exception:
            flash("Could not add the task. Please log in again.")

    return redirect(url_for("home"))


@app.route("/health")
def health():
    return {"status": "healthy"}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
