from flask import Flask, render_template, request, redirect, session
import requests
import sqlite3

app = Flask(__name__)

app.secret_key = "movieverse_secret_key"

OMDB_API_KEY = "da5f9246"

@app.route('/')
def home():
    return render_template('dashboard.html')

@app.route('/search')
def search():

    if 'username' not in session:
        return redirect('/login')

    query = request.args.get('query')
    movies = []

    if query:
        url = f"http://www.omdbapi.com/?apikey={OMDB_API_KEY}&s={query}"
        response = requests.get(url)
        data = response.json()

        if data.get("Response") == "True":
            movies = data["Search"]

    return render_template("search.html", movies=movies)

@app.route('/movie/<imdb_id>')
def movie_detail(imdb_id):

    if 'username' not in session:
        return redirect('/login')

    url = f"http://www.omdbapi.com/?apikey={OMDB_API_KEY}&i={imdb_id}"

    response = requests.get(url)
    movie = response.json()

    return render_template('detail.html', movie=movie)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password)
        )

        user = cursor.fetchone()

        conn.close()

        if user:
            session['username'] = username
            return redirect('/search')
        else:
            return "Username atau Password salah!"

    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
            (username, email, password)
        )

        conn.commit()
        conn.close()

        return redirect('/login')

    return render_template('register.html')

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect('/login')

if __name__ == '__main__':
    app.run(debug=True)