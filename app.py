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
    mood_id = request.form ["mood_id"]
    tag_id = request.form ["tag_id"]
    content = request.form["content"]
    conn = get_db()
    conn.execute(
        "INSERT INTO notes(title , content , mood_id , user_id) VALUES(? , ? , ? , ?)",
        (title , content , mood_id, session["user_id"])
    )
    note_id = conn.execute("SELECT last_insert_rowid()"
    ).fetchone()[0]

    conn.execute("INSERT INTO note_tags(note_id , tag_id) VALUES(? , ?)", 
                 (note_id , tag_id) 
                 )

    conn.commit()
    conn.close()
    return redirect ("/my_notes")
@app.route("/my_notes")
def my_notes():
    if "user_id" not in session:
        return redirect("/login")
    conn = get_db()
    notes = conn.execute( 
        """SELECT notes.*, moods.emoji, tags.name AS tag_name FROM notes
        LEFT JOIN moods ON notes.mood_id = moods.id
        LEFT JOIN note_tags ON notes.id = note_tags.note_id
        LEFT JOIN tags ON note_tags.tag_id = tags.id
        WHERE notes.user_id = ?
        """,
    (session["user_id"],)
).fetchall()
    conn.close()
    return render_template("my_notes.html", notes=notes)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")
@app.route("/delete_note/<int:id>")
def delete_note(id):
    conn = get_db()
    conn.execute(
        "DELETE FROM notes WHERE id = ?",(id,)


    )
    conn.commit()
    conn.close()
    return redirect("/my_notes")


@app.route("/edit_note/<int:id>", methods=["GET","POST"])
def edit_note(id):
    conn = get_db()
    if request.method == "POST":
        title = request.form["title"]
        content = request.form["content"]
        conn.execute(
            "UPDATE notes SET title = ?, content = ? WHERE id = ?",
            (title, content, id)
        )
        conn.commit()
        conn.close()
        return redirect("/my_notes")
    note = conn.execute(
        "SELECT * FROM notes WHERE id = ?",(id,)
    ).fetchone()
    conn.close()
    return render_template("edit_note.html", note=note)
@app.route("/add_mood", methods=["GET", "POST"])
def add_mood():
    if request.method == "POST":
        pass

    return render_template("add_mood.html")


if __name__ == "__main__":
    app.run(debug=True)
