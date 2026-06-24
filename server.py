from flask import Flask, jsonify, request
from flask_cors import CORS
import sqlite3
import requests

app = Flask(__name__)
CORS(app)

DB = 'quotes.db'

def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS quotes
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  content TEXT,
                  author TEXT)''')
    conn.commit()
    conn.close()

@app.route('/quote', methods=['GET'])
def get_quote():
    res = requests.get('https://api.quotable.io/random')
    data = res.json()

    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("INSERT INTO quotes (content, author) VALUES (?, ?)",
              (data['content'], data['author']))
    conn.commit()
    conn.close()

    return jsonify(data)

@app.route('/history', methods=['GET'])
def history():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT content, author FROM quotes ORDER BY id DESC")
    rows = c.fetchall()
    conn.close()

    return jsonify([{'content': r[0], 'author': r[1]} for r in rows])

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
