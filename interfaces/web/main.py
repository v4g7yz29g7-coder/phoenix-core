"""
Веб-интерфейс Феникса.
Можно менять, переписывать, экспериментировать — ядро не трогаем.
"""
from flask import Flask, render_template, request, jsonify
import sys
import os

# Добавляем путь к ядру
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from core.search import search_engine
from core.resonance import Resonance

app = Flask(__name__, 
            template_folder='templates',
            static_folder='static')

resonance = Resonance()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/search')
def search():
    query = request.args.get('q', '')
    mode = request.args.get('mode', 'hybrid')
    
    # Получаем фильтры из запроса
    filters = {}
    if request.args.get('type'):
        filters['type'] = request.args.get('type')
    if request.args.get('layer'):
        filters['layer'] = int(request.args.get('layer'))
    
    results = search_engine.search(query, mode=mode, filters=filters)
    return jsonify(results)

@app.route('/cabinet')
def cabinet():
    """Личная вселенная пользователя"""
    return render_template('cabinet.html', 
                         username="Брат", 
                         sparks=128,
                         node_id=resonance.node_id)

@app.route('/api/resonance')
def get_resonance():
    """API для получения состояния резонанса"""
    return jsonify(resonance.get_resonance_network())

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=True)
