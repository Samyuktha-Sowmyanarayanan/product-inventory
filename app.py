from flask import Flask, render_template, request, redirect, session
from pymongo import MongoClient
from bson.objectid import ObjectId
import os

app = Flask(__name__)
app.secret_key = "secret123"

MONGO_URI = "mongodb+srv://SAMYUKTHA:Samyu%401218@berrygirl.rykryn1.mongodb.net/inventory?retryWrites=true&w=majority"

client = MongoClient(MONGO_URI)
db = client["inventory"]
collection = db["products"]  # ✅ FIX 1: Define collection once, use everywhere

# ✅ FIX 2: Removed the test insert_one — it was running on every app start
# The DB/collection will be created automatically on first real insert

# HOME + SEARCH
@app.route("/")
def index():
    if "user" not in session:
        return redirect("/login")

    search = request.args.get("search")

    if search:
        products = list(collection.find({
            "name": {"$regex": search, "$options": "i"}
        }))
    else:
        products = list(collection.find())

    return render_template("index.html", products=products)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "1234":
            session["user"] = username
            return redirect("/")
        else:
            return "Invalid Credentials"

    return render_template("login.html")


# ADD
@app.route("/add", methods=["POST"])
def add():
    if "user" not in session:       # ✅ FIX 3: Protect this route too
        return redirect("/login")

    name = request.form["name"]
    price = request.form["price"]
    quantity = request.form["quantity"]

    if not name:
        return "Name required"
    if not price or not quantity:
        return "Price and Quantity required"

    collection.insert_one({
        "name": name,
        "price": float(price),
        "quantity": int(quantity)
    })

    return redirect("/")


# DELETE
@app.route("/delete/<id>")
def delete(id):
    if "user" not in session:       # ✅ FIX 4: Protect delete route
        return redirect("/login")

    collection.delete_one({"_id": ObjectId(id)})
    return redirect("/")


# EDIT PAGE
@app.route("/edit/<id>")
def edit(id):
    if "user" not in session:       # ✅ FIX 5: Protect edit route
        return redirect("/login")

    product = collection.find_one({"_id": ObjectId(id)})
    return render_template("edit.html", product=product)


# UPDATE
@app.route("/update/<id>", methods=["POST"])
def update(id):
    if "user" not in session:       # ✅ FIX 6: Protect update route
        return redirect("/login")

    collection.update_one(
        {"_id": ObjectId(id)},
        {"$set": {
            "name": request.form["name"],
            "price": float(request.form["price"]),
            "quantity": int(request.form["quantity"])
        }}
    )
    return redirect("/")


@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")


@app.route("/dashboard")
def dashboard():
    if "user" not in session:       # ✅ FIX 7: Protect dashboard route
        return redirect("/login")

    total = collection.count_documents({})
    return render_template("dashboard.html", total=total)


if __name__ == "__main__":
    app.run(debug=True)             # ✅ FIX 8: debug=True helps during development