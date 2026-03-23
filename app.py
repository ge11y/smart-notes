from flask import Flask, render_template, request, jsonify, redirect, url_for
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)
DB_PATH = os.path.expanduser("~/smart-notes/notes.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    c.execute('''CREATE TABLE IF NOT EXISTS categories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        color TEXT DEFAULT '#00ff88',
        pattern TEXT
    )''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS notes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        content TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        category_id INTEGER,
        FOREIGN KEY (category_id) REFERENCES categories(id)
    )''')
    
    # Add default categories
    default_cats = [
        ('Keys', '#ff8c00', r'.*(key|api|secret|password).*'),
        ('Ideas', '#a855f7', r'.*(idea|concept|build|create).*'),
        ('Tasks', '#00bfff', r'.*(todo|task|do|fix).*'),
        ('Links', '#00ff88', r'.*(http|https|www).*'),
        ('General', '#888888', r'.*')
    ]
    
    for name, color, pattern in default_cats:
        try:
            c.execute("INSERT INTO categories (name, color, pattern) VALUES (?, ?, ?)", (name, color, pattern))
        except:
            pass
    
    conn.commit()
    conn.close()

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    conn = get_db()
    categories = conn.execute("SELECT * FROM categories").fetchall()
    notes = conn.execute("SELECT n.*, c.name as category_name, c.color as category_color FROM notes n LEFT JOIN categories c ON n.category_id = c.id ORDER BY n.created_at DESC").fetchall()
    conn.close()
    return render_template('index.html', categories=categories, notes=notes)

@app.route('/add_note', methods=['POST'])
def add_note():
    content = request.form.get('content', '').strip()
    if not content:
        return redirect(url_for('index'))
    
    conn = get_db()
    
    # Auto-categorize based on patterns
    categories = conn.execute("SELECT * FROM categories WHERE pattern IS NOT NULL").fetchall()
    category_id = None
    
    for cat in categories:
        if cat['pattern'] and __import__('re').search(cat['pattern'], content, __import__('re').I):
            category_id = cat['id']
            break
    
    conn.execute("INSERT INTO notes (content, category_id) VALUES (?, ?)", (content, category_id))
    conn.commit()
    conn.close()
    
    return redirect(url_for('index'))

@app.route('/delete_note/<int:note_id>')
def delete_note(note_id):
    conn = get_db()
    conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

@app.route('/category/<int:category_id>')
def category(category_id):
    conn = get_db()
    categories = conn.execute("SELECT * FROM categories").fetchall()
    notes = conn.execute("SELECT n.*, c.name as category_name, c.color as category_color FROM notes n LEFT JOIN categories c ON n.category_id = c.id WHERE n.category_id = ? ORDER BY n.created_at DESC", (category_id,)).fetchall()
    current_cat = conn.execute("SELECT * FROM categories WHERE id = ?", (category_id,)).fetchone()
    conn.close()
    return render_template('index.html', categories=categories, notes=notes, current_category=current_cat)

@app.route('/search')
def search():
    query = request.args.get('q', '')
    conn = get_db()
    categories = conn.execute("SELECT * FROM categories").fetchall()
    notes = conn.execute("SELECT n.*, c.name as category_name, c.color as category_color FROM notes n LEFT JOIN categories c ON n.category_id = c.id WHERE n.content LIKE ? ORDER BY n.created_at DESC", (f'%{query}%',)).fetchall()
    conn.close()
    return render_template('index.html', categories=categories, notes=notes, search_query=query)

if __name__ == '__main__':
    init_db()
    app.run(host='127.0.0.1', port=5000, debug=True)
