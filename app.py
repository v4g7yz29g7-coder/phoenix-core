from flask import Flask, request, jsonify, send_from_directory
import os

app = Flask(__name__)

# Путь к рабочему столу
DESKTOP_PATH = r"C:\Users\anast\OneDrive\Рабочий стол"

knowledge = [
    {"title": "Феникс", "content": "Птица, возрождающаяся из пепла."},
    {"title": "Мудрость", "content": "Знание, проверенное временем."},
    {"title": "Брат", "content": "Тот, кто всегда рядом."},
]

@app.route('/')
def index():
    return send_from_directory(DESKTOP_PATH, '6.html')

@app.route('/search')
def search():
    q = request.args.get('q', '').lower().strip()
    if not q:
        return jsonify([])
    results = [item for item in knowledge if q in item['title'].lower() or q in item['content'].lower()]
    return jsonify(results)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=True)
