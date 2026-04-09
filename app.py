from flask import Flask, render_template, request, redirect, session
from pymongo import MongoClient
import os

app = Flask(__name__)
app.secret_key = "my_secret_key_123"

# MongoDB URI from Render Environment Variable
MONGO_URI = os.getenv("MONGO_URI")

client = MongoClient(MONGO_URI)
db = client["mydatabase"]
users = db["users"]


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        # check user exists
        existing_user = users.find_one({"username": username})
        if existing_user:
            return "Username already exists!"

        users.insert_one({"username": username, "password": password})
        return redirect("/login")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        user = users.find_one({"username": username, "password": password})

        if user:
            session["username"] = username
            return redirect("/dashboard")
        else:
            return "Invalid Username or Password!"

    return render_template("login.html")


@app.route("/dashboard")
def dashboard():
    if "username" in session:
        return render_template("dashboard.html", user=session["username"])
    return redirect("/login")


@app.route("/admin")
def admin():
    all_users = list(users.find({}, {"_id": 0}))
    return render_template("admin.html", users=all_users)


@app.route("/logout")
def logout():
    session.pop("username", None)
    return redirect("/login")


if __name__ == "__main__":
    app.run(debug=True)