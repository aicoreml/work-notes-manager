from flask import Flask, render_template, request, jsonify, send_from_directory
import sqlite3
from datetime import datetime
import os
import uuid
from werkzeug.utils import secure_filename

app = Flask(__name__)

# Database setup
DATABASE = 'notes.db'
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf', 'doc', 'docx', 'txt'}
MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB

# Create uploads directory if it doesn't exist
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def get_db_connection():
    """Create a database connection with row factory"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize the database with the notes table"""
    with get_db_connection() as conn:
        # Create the table with all columns
        conn.execute('''
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                category TEXT,
                attachment_path TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Add attachment_path column if it doesn't exist (for existing databases)
        try:
            conn.execute('ALTER TABLE notes ADD COLUMN attachment_path TEXT')
        except sqlite3.OperationalError:
            # Column already exists, which is fine
            pass
            
        conn.commit()

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_uploaded_file(file):
    """Save uploaded file and return its path"""
    if file and allowed_file(file.filename):
        # Generate unique filename
        extension = file.filename.rsplit('.', 1)[1].lower()
        filename = f"{uuid.uuid4().hex}.{extension}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        return f"/uploads/{filename}"
    return None

# Initialize database on startup
init_db()

# Routes
@app.route('/')
def index():
    """Main page showing all notes"""
    return render_template('index.html')

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    """Serve uploaded files"""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/api/notes', methods=['GET'])
def get_notes():
    """API endpoint to get all notes or search notes"""
    try:
        search_query = request.args.get('search', '')
        category_filter = request.args.get('category', '')
        
        with get_db_connection() as conn:
            if search_query or category_filter:
                # Build query with search and/or category filter
                query = "SELECT * FROM notes WHERE 1=1"
                params = []
                
                if search_query:
                    query += " AND (title LIKE ? OR content LIKE ?)"
                    params.extend([f'%{search_query}%', f'%{search_query}%'])
                
                if category_filter:
                    query += " AND category = ?"
                    params.append(category_filter)
                
                query += " ORDER BY created_at DESC"
                notes = conn.execute(query, params).fetchall()
            else:
                # Get all notes
                notes = conn.execute('SELECT * FROM notes ORDER BY created_at DESC').fetchall()
            
            # Convert rows to dictionaries
            notes_list = [dict(note) for note in notes]
            return jsonify(notes_list)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/notes', methods=['POST'])
def add_note():
    """API endpoint to add a new note"""
    try:
        # Handle both JSON and form data
        if request.is_json:
            data = request.get_json()
        else:
            # For form data with file uploads
            data = {
                'title': request.form.get('title', ''),
                'content': request.form.get('content', ''),
                'category': request.form.get('category', '')
            }
        
        attachment_path = None
        # Handle file upload if present
        if 'attachment' in request.files:
            file = request.files['attachment']
            if file and file.filename != '':
                attachment_path = save_uploaded_file(file)
        
        with get_db_connection() as conn:
            cursor = conn.execute('''
                INSERT INTO notes (title, content, category, attachment_path)
                VALUES (?, ?, ?, ?)
            ''', (
                data.get('title', ''),
                data.get('content', ''),
                data.get('category', ''),
                attachment_path
            ))
            conn.commit()
            return jsonify({'id': cursor.lastrowid, 'message': 'Note added successfully'}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/notes/<int:note_id>', methods=['PUT'])
def update_note(note_id):
    """API endpoint to update a note"""
    try:
        # Handle both JSON and form data
        if request.is_json:
            data = request.get_json()
        else:
            # For form data with file uploads
            data = {
                'title': request.form.get('title', ''),
                'content': request.form.get('content', ''),
                'category': request.form.get('category', '')
            }
        
        attachment_path = None
        remove_attachment = request.form.get('remove_attachment') == 'true'
        
        # Handle file upload if present
        if 'attachment' in request.files:
            file = request.files['attachment']
            if file and file.filename != '':
                attachment_path = save_uploaded_file(file)
        
        with get_db_connection() as conn:
            # Get current note to check if we need to remove old attachment
            current_note = conn.execute('SELECT attachment_path FROM notes WHERE id=?', (note_id,)).fetchone()
            
            # If removing attachment or uploading new one, clear old attachment
            if remove_attachment or attachment_path:
                # Update with new attachment path or NULL if removing
                new_attachment_path = attachment_path if attachment_path else None
                cursor = conn.execute('''
                    UPDATE notes
                    SET title=?, content=?, category=?, attachment_path=?, updated_at=CURRENT_TIMESTAMP
                    WHERE id=?
                ''', (
                    data.get('title', ''),
                    data.get('content', ''),
                    data.get('category', ''),
                    new_attachment_path,
                    note_id
                ))
            else:
                # Update without changing attachment
                cursor = conn.execute('''
                    UPDATE notes
                    SET title=?, content=?, category=?, updated_at=CURRENT_TIMESTAMP
                    WHERE id=?
                ''', (
                    data.get('title', ''),
                    data.get('content', ''),
                    data.get('category', ''),
                    note_id
                ))
            
            if cursor.rowcount == 0:
                return jsonify({'error': 'Note not found'}), 404
            conn.commit()
            return jsonify({'message': 'Note updated successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/notes/<int:note_id>', methods=['DELETE'])
def delete_note(note_id):
    """API endpoint to delete a note"""
    try:
        with get_db_connection() as conn:
            cursor = conn.execute('DELETE FROM notes WHERE id=?', (note_id,))
            if cursor.rowcount == 0:
                return jsonify({'error': 'Note not found'}), 404
            conn.commit()
            return jsonify({'message': 'Note deleted successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/categories', methods=['GET'])
def get_categories():
    """API endpoint to get all unique categories"""
    try:
        with get_db_connection() as conn:
            categories = conn.execute('''
                SELECT DISTINCT category 
                FROM notes 
                WHERE category IS NOT NULL AND category != ''
                ORDER BY category
            ''').fetchall()
            category_list = [cat['category'] for cat in categories]
            return jsonify(category_list)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', debug=True, port=5003)