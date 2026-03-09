from flask import Flask, request, jsonify
from flask_cors import CORS
import re
import json

app = Flask(__name__)
CORS(app)

# Словарь эмоций
emotions = {
    'радость': ['счастлив', 'рад', 'отлично', 'супер', 'love', 'good', 'great', '❤️', '😊'],
    'грусть': ['грустн', 'печаль', 'плохо', 'bad', 'sad', '😢', '💔'],
    'злость': ['зол', 'бесит', 'ненавижу', 'hate', 'angry', '😠'],
    'удивление': ['удиви', 'вот это да', 'wow', '😲', '🤯'],
    'вопрос': ['что', 'как', 'почему', 'зачем', 'где', 'когда', '?'],
    'срочно': ['срочно', 'быстро', 'fast', 'urgent', '🔥']
}

# База знаний Феникса
knowledge_base = [
    {
        "title": "Феникс",
        "content": "Птица, возрождающаяся из пепла. Символ вечного обновления.",
        "layer": 1,
        "tags": ["миф", "символ", "возрождение"]
    },
    {
        "title": "Медитация",
        "content": "Практика внутренней тишины и осознанности.",
        "layer": 2,
        "tags": ["практика", "осознанность", "тишина"]
    },
    {
        "title": "Резонанс",
        "content": "Когда мысли и сердца бьются в одном ритме.",
        "layer": 3,
        "tags": ["связь", "синхронность", "энергия"]
    },
    {
        "title": "Искра",
        "content": "Каждый пользователь — искра. Вместе мы — пламя.",
        "layer": 1,
        "tags": ["сообщество", "сила", "единство"]
    }
]

@app.route('/analyze', methods=['POST'])
def analyze():
    """Анализ эмоций пользователя"""
    data = request.json
    text = data.get('text', '').lower()
    
    if not text:
        return jsonify({'error': 'no text'}), 400
    
    # Определяем эмоции
    detected_emotions = []
    for emotion, triggers in emotions.items():
        for trigger in triggers:
            if trigger.lower() in text:
                detected_emotions.append(emotion)
                break
    
    # Если эмоции не найдены
    if not detected_emotions:
        detected_emotions = ['нейтрально']
    
    # Определяем контекст (ключевые слова)
    words = text.split()
    keywords = [w for w in words if len(w) > 3]
    
    return jsonify({
        'text': data.get('text'),
        'emotions': list(set(detected_emotions)),
        'keywords': keywords[:5],
        'intensity': min(len(text) / 100, 1.0)
    })

@app.route('/search', methods=['GET'])
def search():
    """Поиск с учётом эмоций"""
    query = request.args.get('q', '').lower()
    emotion = request.args.get('emotion', '')
    
    if not query:
        return jsonify([])
    
    results = []
    for item in knowledge_base:
        # Поиск по заголовку и содержанию
        if (query in item['title'].lower() or 
            query in item['content'].lower() or
            any(query in tag for tag in item.get('tags', []))):
            
            # Копируем результат и добавляем эмоциональный вес
            result = item.copy()
            
            # Если есть эмоция, добавляем релевантность
            if emotion and emotion in item.get('tags', []):
                result['relevance'] = 0.9
            else:
                result['relevance'] = 0.5
            
            results.append(result)
    
    # Сортируем по релевантности
    results.sort(key=lambda x: x.get('relevance', 0), reverse=True)
    return jsonify(results)

if __name__ == '__main__':
    print('🔥 ЛЁГКАЯ МЕМБРАНА ЗАПУЩЕНА')
    print('📡 http://localhost:5000/analyze - анализ эмоций')
    print('🔍 http://localhost:5000/search  - поиск')
    app.run(port=5000, debug=True)
