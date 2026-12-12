from pathlib import Path
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, send_from_directory, abort, flash
from werkzeug.utils import secure_filename

BASE = Path(__file__).resolve().parent
UPLOADS = BASE / 'static' / 'uploads'
DB = BASE / 'resources.db'
app = Flask(__name__)
app.secret_key = 'cambia-esta-clave-antes-de-publicar'
app.config['MAX_CONTENT_LENGTH'] = 20 * 1024 * 1024
ALLOWED = {'pdf', 'png', 'jpg', 'jpeg', 'webp', 'tex'}

def connect():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    UPLOADS.mkdir(parents=True, exist_ok=True)
    with connect() as con:
        con.execute('''CREATE TABLE IF NOT EXISTS resources (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            filename TEXT NOT NULL UNIQUE,
            category TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')

def allowed(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED

def category(filename):
    ext = Path(filename).suffix.lower()
    return 'Imagen' if ext in {'.png', '.jpg', '.jpeg', '.webp'} else ('LaTeX' if ext == '.tex' else 'PDF')

@app.route('/')
def index():
    with connect() as con:
        resources = con.execute('SELECT * FROM resources ORDER BY id DESC').fetchall()
    return render_template('index.html', resources=resources)

@app.post('/upload')
def upload():
    title = request.form.get('title', '').strip()
    file = request.files.get('file')
    if not title or len(title) > 100:
        flash('Escribe un título de hasta 100 caracteres.', 'error')
        return redirect(url_for('index') + '#biblioteca')
    if not file or not file.filename or not allowed(file.filename):
        flash('Selecciona un archivo PDF, PNG, JPG, WEBP o TEX.', 'error')
        return redirect(url_for('index') + '#biblioteca')
    original = secure_filename(file.filename)
    stem, suffix = Path(original).stem, Path(original).suffix.lower()
    filename, n = original, 1
    while (UPLOADS / filename).exists():
        filename = f'{stem}_{n}{suffix}'
        n += 1
    UPLOADS.mkdir(parents=True, exist_ok=True)
    file.save(UPLOADS / filename)
    try:
        with connect() as con:
            con.execute('INSERT INTO resources (title, filename, category) VALUES (?, ?, ?)', (title, filename, category(filename)))
    except Exception:
        (UPLOADS / filename).unlink(missing_ok=True)
        raise
    flash('Recurso publicado correctamente.', 'success')
    return redirect(url_for('index') + '#biblioteca')

@app.route('/download/<path:filename>')
def download(filename):
    safe = secure_filename(filename)
    if safe != filename or not allowed(safe):
        abort(404)
    return send_from_directory(UPLOADS, safe, as_attachment=True)

@app.post('/delete/<int:resource_id>')
def delete(resource_id):
    with connect() as con:
        item = con.execute('SELECT filename FROM resources WHERE id = ?', (resource_id,)).fetchone()
        if item is None:
            abort(404)
        filename = item['filename']
        target = (UPLOADS / filename).resolve()
        if target.parent != UPLOADS.resolve() or not allowed(filename):
            abort(400)
        target.unlink(missing_ok=True)
        con.execute('DELETE FROM resources WHERE id = ?', (resource_id,))
    flash('Publicación eliminada.', 'success')
    return redirect(url_for('index') + '#biblioteca')

@app.errorhandler(413)
def too_large(_):
    return 'El archivo supera el límite de 20 MB.', 413

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5002)
