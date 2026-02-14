from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "hackathon"

def db():
    return sqlite3.connect("database.db")

@app.route("/")
def role():
    return render_template("role.html")

@app.route("/pharmacy", methods=["POST","GET"])
def pharmacy():
    if request.method == "POST":
        name = request.form["name"]
        address = request.form["address"]
        phone = request.form["phone"]

        # for now just print / store later
        print(name, address, phone)

        return redirect("/add_patient")  # or next page

    return render_template("pharmacy.html")
@app.route("/add_patient", methods=["POST","GET"])
def add_patient():
    if request.method == "POST":
        session["patient"] = {
            "name": request.form["name"],
            "phone": request.form["phone"]
        }
        return redirect("/billing")   # CORRECT
    return render_template("patient_add.html")

@app.route("/patient_profile", methods=["POST","GET"])
def patient_profile():
    if request.method == "POST":
        session["patient"] = {
            "name": request.form["name"],
            "phone": request.form["phone"]
        }
        return redirect("/questionnaire")
    return render_template("patient_profile.html")


@app.route("/billing", methods=["GET","POST"])
def billing():
    conn = db()
    meds = conn.execute("SELECT * FROM medicines").fetchall()
    conn.close()

    if request.method == "POST":
        conn = db()
        med = request.form["medicine"]
        qty = int(request.form["qty"])
        price = conn.execute(
            "SELECT price FROM medicines WHERE name=?",(med,)
        ).fetchone()[0]
        amount = price * qty
        conn.execute(
            "INSERT INTO prescriptions VALUES(NULL,?,?,?,?)",
            (session["patient"]["phone"], med, qty, amount)
        )
        conn.commit()
        conn.close()
        return redirect("/billing")

    return render_template("billing.html", meds=meds)

@app.route("/questionnaire", methods=["POST","GET"])
def questionnaire():
    if "patient" not in session:
        return redirect("/patient_profile")

    if request.method == "POST":
        data = request.form
        conn = db()
        conn.execute("""
        INSERT INTO patients
        VALUES(NULL,?,?,?,?,?,?,?)
        """,(
            session["patient"]["name"],
            session["patient"]["phone"],
            data["wake"],
            data["breakfast"],
            data["lunch"],
            data["dinner"],
            data["sleep"]
        ))
        conn.commit()
        conn.close()
        return redirect("/patient_home")

    return render_template("questionnaire.html")


@app.route("/patient_home")
def patient_home():
    conn = db()
    meds = conn.execute(
        "SELECT medicine,quantity FROM prescriptions WHERE patient_phone=?",
        (session["patient"]["phone"],)
    ).fetchall()
    conn.close()
    return render_template("patient_home.html", meds=meds)

@app.route("/medicine/<name>")
def medicine(name):
    conn = db()
    med = conn.execute(
        "SELECT * FROM medicines WHERE name=?",(name,)
    ).fetchone()
    conn.close()
    return render_template("medicine_detail.html", med=med)

app.run(debug=True)
