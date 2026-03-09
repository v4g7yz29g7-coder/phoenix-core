from flask import Flask, jsonify, request
from flask_cors import CORS
import json
import os

app = Flask(__name__)
CORS(app)

# Знания (такие же, как в app.py)
KNOWLEDGE = [
    {"слой": "русская душа", "ключевые_слова": "полёт,снег,лыжи,свобода", "ответ": "Сегодня я летел по первому снегу, между деревьями, оставляя единственный след. Снег валил хлопьями, было по колено, но я не чувствовал тяжести — только лёгкость и ветер в лицо. Это и есть настоящая свобода: когда ты — первый.", "id": "ru1"},
    {"слой": "русская душа", "ключевые_слова": "широта,душа,простор", "ответ": "Русская душа не знает границ — она как степь, как небо, как Волга в половодье.", "id": "ru2"},
    {"слой": "индийская мудрость", "ключевые_слова": "карма,дхарма,веды", "ответ": "Индийская мудрость учит: твои действия — это семена, которые прорастают в твоей же вселенной. Не ищи плодов вовне.", "id": "in1"},
    {"слой": "китайская гармония", "ключевые_слова": "дао,баланс,поток", "ответ": "Китайская гармония учит: не толкай реку — она течёт сама. Следуй потоку, и ты станешь им.", "id": "cn1"},
    {"слой": "японская тонкость", "ключевые_слова": "дзен,тишина,медитация", "ответ": "Дзен — это путь через тишину. Не думать, а быть. Сидеть в покое и слышать, как мир говорит с тобой без слов.", "id": "jp1"},
]

@app.route('/api/knowledge', methods=['GET'])
def get_knowledge():
    return jsonify(KNOWLEDGE)

@app.route('/api/search', methods=['GET'])
def search():
    q = request.args.get('q', '').lower()
    if not q:
        return jsonify([])
    results = [k for k in KNOWLEDGE if 
               q in k['ответ'].lower() or 
               q in k['ключевые_слова'].lower()]
    return jsonify(results)

@app.route('/api/vote', methods=['POST'])
def vote():
    # В serverless-окружении без базы просто имитируем успех
    return jsonify({'success': True, 'message': 'Искра зажжена (серверная)'})

# Для Vercel нужен обработчик
def handler(request):
    with app.request_context(request.environ):
        return app.full_dispatch_request()

# Vercel будет вызывать эту функцию
def main(request):
    return handler(request)
