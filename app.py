from flask import Flask , render_template , request , session , redirect
from database import get_db
from werkzeug.security import generate_password_hash 
from werkzeug.security import check_password_hash
app = Flask(__name__)
app.secret_key = "123456"

@app.route("/")
def home ():
    return render_template("index.html")

@app.route("/register" , methods=["POST"])
def register():
    username = request.form["username"]
    password = generate_password_hash(request.form["password"])

    conn = get_db()
    conn.execute(
        "INSERT INTO users (username  , password) VALUES (? , ?)",
        (username , password)
    )
    conn.commit()
    conn.close()
    return "User Registered Successfully"

@app.route("/login")
def login_page():
    return render_template("login.html")
@app.route("/login" , methods=["POST"])
def login():
    username = request.form["username"]
    password = request.form["password"]
    conn = get_db()
    user = conn.execute(
        "SELECT * FROM users WHERE username = ?",
        (username,)   
    ) .fetchone()
    conn.close()
    if user and check_password_hash(user["password"] , password):
        session["user_id"] = user["id"]
        return "Login Successfully"
    return "Invalid Username or Password"
@app.route("/add_note")
def add_note_page():
    if "user_id" not in session:
        return redirect("/login")
    return render_template("add_note.html")
@app.route("/add_note", methods=["POST"])
def add_note():
    if "user_id" not in session:
        return redirect("/login")
    title = request.form["title"]
    content = request.form["content"]
    conn = get_db()
    conn.execute(
        "INSERT INTO notes(title , content , user_id) VALUES(? , ? , ?)" , 
        (title , content , session["user_id"])

    )
    conn.commit()
    conn.close()
    return "Note Saved Successfully"
@app.route("/my_notes")
def my_notes():
    if "user_id" not in session:
        return redirect("/login")
    conn = get_db()
    notes = conn.execute(
        """ SELECT * FROM notes
           WHERE user_id = ? """,
           (session["user_id"],)
    ).fetchall()
    conn.close()
    return render_template("my_notes.html", notes=notes)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

if __name__ == "__main__":
    app.run(debug=True)