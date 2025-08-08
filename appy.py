# app.py
from flask import Flask, render_template, request, jsonify
import sqlite3
import uuid

app = Flask(__name__)

# Initialize database
def init_db():
    conn = sqlite3.connect('messages.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS messages
                 (id TEXT PRIMARY KEY, content TEXT, timestamp DATETIME DEFAULT CURRENT_TIMESTAMP)''')
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/send', methods=['POST'])
def send_message():
    data = request.get_json()
    message = data.get('message', '').strip()
    
    if not message:
        return jsonify({'success': False, 'error': 'Message cannot be empty'})
    
    try:
        conn = sqlite3.connect('messages.db')
        c = conn.cursor()
        message_id = str(uuid.uuid4())
        c.execute("INSERT INTO messages (id, content) VALUES (?, ?)", (message_id, message))
        conn.commit()
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})
    finally:
        conn.close()

@app.route('/messages')
def get_messages():
    try:
        conn = sqlite3.connect('messages.db')
        c = conn.cursor()
        c.execute("SELECT content, timestamp FROM messages ORDER BY timestamp DESC")
        messages = [{'content': row[0], 'timestamp': row[1]} for row in c.fetchall()]
        return jsonify({'success': True, 'messages': messages})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})
    finally:
        conn.close()

if __name__ == '__main__':
    app.run(debug=True)