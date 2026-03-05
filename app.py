import webbrowser
from flask import Flask, render_template, redirect, url_for, request, flash
from flask_pymongo import PyMongo
from flask_bcrypt import Bcrypt
from flask_login import LoginManager, login_user, login_required, logout_user, UserMixin, current_user

app = Flask(__name__)
app.config["SECRET_KEY"] = "moviemagicsecret"
app.config["MONGO_URI"] = "mongodb://localhost:27017/moviemagic"

mongo = PyMongo(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"

class User(UserMixin):
    def __init__(self, user_data):
        self.id = str(user_data["_id"])
        self.email = user_data["email"]

from bson.objectid import ObjectId   # add this at top

@login_manager.user_loader
def load_user(user_id):
    user = mongo.db.users.find_one({"_id": ObjectId(user_id)})
    if user:
        return User(user)
    return None

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/signup", methods=["GET","POST"])
def signup():
    if request.method == "POST":
        email = request.form["email"]

        existing_user = mongo.db.users.find_one({"email": email})
        if existing_user:
            flash("Email already exists! Please login.", "danger")
            return redirect(url_for("signup"))

        password = bcrypt.generate_password_hash(
            request.form["password"]
        ).decode("utf-8")

        mongo.db.users.insert_one({
            "email": email,
            "password": password
        })

        flash("Account created successfully!", "success")
        return redirect(url_for("login"))

    return render_template("signup.html")
@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        user = mongo.db.users.find_one({"email": request.form["email"]})

        if user and bcrypt.check_password_hash(user["password"], request.form["password"]):
            login_user(User(user))
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid credentials", "danger")

    return render_template("login.html")

@app.route("/dashboard")
@login_required
def dashboard():
    total_bookings = mongo.db.bookings.count_documents({"user": current_user.email})
    return render_template("dashboard.html", total=total_bookings)

@app.route("/booking", methods=["GET","POST"])
@login_required
def booking():
    if request.method == "POST":
        movie = request.form["movie"]
        seats = request.form["seats"]

        mongo.db.bookings.insert_one({
            "user": current_user.email,
            "movie": movie,
            "seats": seats
        })

        flash("Booking Confirmed!", "success")

    bookings = list(mongo.db.bookings.find({"user": current_user.email}))
    return render_template("booking.html", bookings=bookings)

@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("index"))

if __name__ == "__main__":
    import threading
    def open_browser():
        webbrowser.open("http://127.0.0.1:5000")
    threading.Timer(1,open_browser).start()
    app.run(debug=True)
