from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import json
import os
import re
from typing import List, Dict, Any

app = Flask(__name__, static_folder='.')
CORS(app)

# ========== БАЗА ЗНАНИЙ ==========
class KnowledgeBase:
    def __init__(self, path: str = "knowledge_base.json"):
        self.path = path
        self.data = self._load()
    
    def _load(self) -> List[Dict]:
        try:
            with open(self.path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return []
    
    def search(self, query: str, emotion: str = None) -> List[Dict]:
        """Поиск с учётом эмоций"""
        query = query.lower()
        results = []
        
        for item in self.data:
            score = 0
            
            # Поиск по заголовку (вес 3)
            if query in item['title'].lower():
                score += 3
            
            # Поиск по содержанию (вес 2)
            if query in item['content'].lower():
                score += 2
            
            # Поиск по тегам (вес 1)
            for tag in item.get('tags', []):
                if query in tag.lower():
                    score += 1
            
            # Если есть эмоция, проверяем совпадение
            if emotion:
                for item_emotion in item.get('emotions', []):
                    if emotion.lower() in item_emotion.lower():
                        score += 2  # Бонус за эмоциональное совпадение
            
            if score > 0:
                result = item.copy()
                result['relevance'] = score / 5  # Нормализуем до 0-1
                results.append(result)
        
        # Сортируем по релевантности
        results.sort(key=lambda x: x['relevance'], reverse=True)
        return results
    
    def get_by_id(self, id: int) -> Dict:
        for item in self.data:
            if item.get('id') == id:
                return item
        return None
    
    def add(self, item: Dict) -> int:
        item['id'] = len(self.data) + 1
        self.data.append(item)
        self._save()
        return item['id']
    
    def _save(self):
        with open(self.path, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

# ========== МЕМБРАНА (Анализ эмоций) ==========
class Membrane:
    def __init__(self):
        self.emotion_keywords = {
            'радость': ['счастлив', 'рад', 'отлично', 'супер', 'love', 'good', 'great', '❤️', '😊', 'круто', 'класс'],
            'грусть': ['грустн', 'печаль', 'плохо', 'bad', 'sad', '😢', '💔', 'тоска', 'жаль'],
            'злость': ['зол', 'бесит', 'ненавижу', 'hate', 'angry', '😠', 'разозл'],
            'удивление': ['удиви', 'вот это да', 'wow', '😲', '🤯', 'не может быть', 'офигеть'],
            'спокойствие': ['спокойн', 'тихо', 'мирно', 'calm', 'peace', '🧘', 'расслаб'],
            'любовь': ['любл', 'обожаю', 'love', '❤️', 'нежность', 'родной'],
            'вдохновение': ['вдохнов', 'творчеств', 'идея', 'мечта', 'create'],
            'благодарность': ['спасибо', 'благодар', 'thanks', 'thank you']
        }
    
    def analyze(self, text: str) -> Dict:
        """Анализ текста и определение эмоций"""
        text = text.lower()
        detected_emotions = []
        emotion_scores = {}
        
        for emotion, triggers in self.emotion_keywords.items():
            score = 0
            for trigger in triggers:
                if trigger in text:
                    score += 1
            if score > 0:
                detected_emotions.append(emotion)
                emotion_scores[emotion] = score
        
        # Если ничего не нашли
        if not detected_emotions:
            detected_emotions = ['нейтрально']
            emotion_scores['нейтрально'] = 1
        
        # Определяем основную эмоцию
        primary_emotion = max(emotion_scores, key=emotion_scores.get)
        
        # Извлекаем ключевые слова (слова длиннее 3 букв)
        words = re.findall(r'\b[а-яА-Яa-zA-Z]{4,}\b', text)
        keywords = list(set(words))[:5]
        
        return {
            'text': text,
            'emotions': detected_emotions,
            'primary_emotion': primary_emotion,
            'keywords': keywords,
            'intensity': min(len(text) / 200, 1.0)
        }

# ========== ИНИЦИАЛИЗАЦИЯ ==========
kb = KnowledgeBase()
membrane = Membrane()

# ========== API ==========
@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/<path:path>')
def static_files(path):
    return send_from_directory('.', path)

@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    """Анализ эмоций"""
    data = request.json
    text = data.get('text', '')
    if not text:
        return jsonify({'error': 'no text'}), 400
    
    result = membrane.analyze(text)
    return jsonify(result)

@app.route('/api/search', methods=['GET'])
def api_search():
    """Поиск с учётом эмоций"""
    query = request.args.get('q', '')
    emotion = request.args.get('emotion', '')
    
    if not query:
        return jsonify([])
    
    results = kb.search(query, emotion)
    return jsonify(results)

@app.route('/api/knowledge', methods=['GET'])
def api_get_all():
    """Получить все знания"""
    return jsonify(kb.data)

@app.route('/api/knowledge/<int:id>', methods=['GET'])
def api_get_by_id(id):
    """Получить знание по ID"""
    item = kb.get_by_id(id)
    if item:
        return jsonify(item)
    return jsonify({'error': 'not found'}), 404

@app.route('/api/knowledge', methods=['POST'])
def api_add():
    """Добавить новое знание"""
    data = request.json
    if not data or 'title' not in data or 'content' not in data:
        return jsonify({'error': 'title and content required'}), 400
    
    # Добавляем метаданные
    data['layer'] = data.get('layer', 1)
    data['type'] = data.get('type', 'знание')
    data['tags'] = data.get('tags', [])
    data['emotions'] = data.get('emotions', [])
    
    new_id = kb.add(data)
    return jsonify({'id': new_id, 'success': True})

@app.route('/api/stats', methods=['GET'])
def api_stats():
    """Статистика базы знаний"""
    return jsonify({
        'total': len(kb.data),
        'by_layer': {
            '1': len([k for k in kb.data if k.get('layer') == 1]),
            '2': len([k for k in kb.data if k.get('layer') == 2]),
            '3': len([k for k in kb.data if k.get('layer') == 3])
        },
        'by_type': {
            t: len([k for k in kb.data if k.get('type') == t])
            for t in set(k.get('type', '') for k in kb.data)
        }
    })

if __name__ == '__main__':
    print('🔥 ФЕНИКС · ПОЛНАЯ АРХИТЕКТУРА')
    print('📡 Мембрана: http://localhost:5000/api/analyze')
    print('🔍 Поиск:    http://localhost:5000/api/search')
    print('📚 База:     http://localhost:5000/api/knowledge')
    print('📊 Статистика: http://localhost:5000/api/stats')
    app.run(host='0.0.0.0', port=5000, debug=True)
